//! The Rust client's plan, one command a line on stdin, one answer a line on stdout: the view loop of
//! `client/native/src/window.rs` (`Viewer::run`, `Viewer::ask`, `Look::apply`) over `view::Store`, with no window,
//! decoder or wire. `docs/native/evidence/plan-parity.md` §2.
//!
//! In: `{"open":{"count":n,"frameBytes":b,"budgetFrames":k}}` first, then `{"step":by}` or `{"arrive":i}`.
//! Out: `{"want":[...]|null,"shown":i|null,"current":i}`, `want` null when unchanged, as `send_if_modified` sends it.
//!
//! With `--asking DEPTH`, the downloader's records instead (`view::Asking`, nothing on disk): in `{"want":[...]}`,
//! `{"next":true}` or `{"arrived":i}` (decoded and done at once); out `{"wire":["fill",a,b]|["ask",i]|null}`, `{}`.

use anyhow::{Context, Result};
use native_client::view::{Asking, Store, Wire};
use serde_json::{json, Value};
use std::io::{BufRead, Write};
use std::sync::atomic::AtomicBool;
use std::sync::Arc;

struct Viewer {
    store: Store,
    current: u32,
    count: u32,
    frame_bytes: usize,
    want: Vec<u32>,
}

impl Viewer {
    fn ask(&mut self) -> Option<Vec<u32>> {
        let want = self.store.want(self.current, self.count, self.frame_bytes);
        (want != self.want).then(|| {
            self.want = want.clone();
            want
        })
    }

    fn paint(&self) -> Option<u32> {
        self.store.get(self.current).map(|_| self.current)
    }

    /// `Look::apply`'s step: clamped at both ends, a paint and a new want only when the frame moved.
    fn step(&mut self, by: i64) -> (Option<Vec<u32>>, Option<u32>) {
        let next = (self.current as i64 + by).clamp(0, self.count as i64 - 1) as u32;
        if std::mem::replace(&mut self.current, next) == next {
            return (None, None);
        }
        (self.ask(), self.paint())
    }

    /// No cache: a frame is written at once, as `decoders` marks it.
    fn arrive(&mut self, index: u32) -> Option<u32> {
        self.store.put(index, vec![0; self.frame_bytes], Arc::new(AtomicBool::new(true)), self.current);
        (index == self.current).then(|| self.paint()).flatten()
    }
}

fn asking(depth: usize) -> Result<()> {
    let mut out = std::io::stdout().lock();
    let mut asking = Asking::new(depth);
    for line in std::io::stdin().lock().lines() {
        let m: Value = serde_json::from_str(&line?)?;
        let answer = if let Some(want) = m.get("want") {
            asking.want(serde_json::from_value(want.clone())?);
            json!({})
        } else if let Some(i) = m.get("arrived").and_then(Value::as_u64) {
            asking.arrived(i as u32);
            asking.done(i as u32, false);
            json!({})
        } else {
            let wire = match asking.next(|_| false) {
                Some(Wire::Fill(from, to)) => json!(["fill", from, to]),
                Some(Wire::Ask(i)) => json!(["ask", i]),
                Some(Wire::Cached(i)) => json!(["cached", i]),
                None => Value::Null,
            };
            json!({ "wire": wire })
        };
        writeln!(out, "{answer}")?;
        out.flush()?;
    }
    Ok(())
}

fn main() -> Result<()> {
    let args: Vec<String> = std::env::args().collect();
    if let [_, flag, depth] = &args[..] {
        anyhow::ensure!(flag == "--asking", "usage: plan-probe [--asking DEPTH]");
        return asking(depth.parse()?);
    }
    let stdin = std::io::stdin();
    let mut out = std::io::stdout().lock();
    let mut viewer: Option<Viewer> = None;
    for line in stdin.lock().lines() {
        let m: Value = serde_json::from_str(&line?)?;
        let (want, shown) = if let Some(o) = m.get("open") {
            let field = |k: &str| o[k].as_u64().with_context(|| format!("open.{k}"));
            let (count, frame_bytes, budget) = (field("count")? as u32, field("frameBytes")? as usize, field("budgetFrames")? as usize);
            let v = viewer.insert(Viewer { store: Store::new(budget * frame_bytes), current: 0, count, frame_bytes, want: Vec::new() });
            (v.ask(), v.paint())
        } else {
            let v = viewer.as_mut().context("open first")?;
            match (m.get("step").and_then(Value::as_i64), m.get("arrive").and_then(Value::as_u64)) {
                (Some(by), _) => v.step(by),
                (_, Some(i)) => (None, v.arrive(i as u32)),
                _ => anyhow::bail!("not a command: {m}"),
            }
        };
        let current = viewer.as_ref().map(|v| v.current);
        writeln!(out, "{}", json!({ "want": want, "shown": shown, "current": current }))?;
        out.flush()?;
    }
    Ok(())
}
