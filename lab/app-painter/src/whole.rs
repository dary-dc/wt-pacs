//! The page's view held by the app: the viewer's messages in, its view's events out, the frames fetched, decoded and
//! painted here. docs/native/evidence/under-page-whole.md §The way
use crate::{display, frame, App};
use anyhow::{Context, Result};
use native_client::decode::Decoder;
use native_client::paint::{Function, View, Voi};
use native_client::transport::{cert_hash, dial_bounded, Event, Session, Windows};
use native_client::verify::{digests, exact, Exact};
use serde_json::{json, Value};
use std::collections::HashSet;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};
use tokio::sync::mpsc;
use tokio::task::JoinHandle;

/// Frames read from the wire and not yet decoded: past it the stream's reader waits, so a fill lasts its decodes.
const HELD_UNREAD: usize = 8;
/// The wait before dialling again after a session that landed no frame, a failed dial included.
const REDIAL_WAIT: Duration = Duration::from_secs(1);

enum Ask {
    View(u32),
    Exact(u32),
    ExactSeries(Spec),
    /// The system's default network is another: the sessions on the old one are ended and dialled again.
    NetworkChanged,
    /// The app came on screen (true) or left it: noted with the view session's datagrams.
    Shown(bool),
}

/// A series' URL, its server's certificate hash and its metadata.
type Spec = (String, [u8; 32], String);

#[derive(Default)]
struct Held {
    view: Vec<Option<Vec<u8>>>,
    exact: Vec<Option<Vec<u8>>>,
    wire_bytes: Vec<u64>,
    seen: [u32; 3],
    failed: Vec<String>,
    /// Each failure once to the page: those before it were sent.
    told: usize,
    fill_ms: Option<f64>,
    ended: Option<String>,
    landed: Vec<(f64, u32)>,
    /// Each session dialled or ended, ms from the connect.
    sessions: Vec<(f64, String)>,
}

pub struct Whole {
    n: usize,
    metadata: Value,
    paired: bool,
    /// The link's on-demand preset: each slice asked when shown, none filled.
    on_demand: bool,
    held: Arc<Mutex<Held>>,
    asks: Option<mpsc::UnboundedSender<Ask>>,
    /// The exact series of an optimal-quality view, but its digests: `exactOnView` brings them.
    exact_series: Option<(String, [u8; 32], Value)>,
    asked: HashSet<(bool, usize)>,
    exact_asked: HashSet<usize>,
    current: usize,
    voi: Option<Voi>,
    invert: bool,
    pose: View,
    /// The progress last sent, so a poll sends it only once it changes.
    progress: Value,
    /// The frame and the series it was painted from, so a poll repaints only for a better one.
    painted: Option<(usize, bool)>,
    started: Instant,
    started_epoch_ms: u128,
    pub active: bool,
}

impl Whole {
    pub fn new() -> Self {
        Self { n: 0, metadata: Value::Null, paired: false, on_demand: false, held: Default::default(), asks: None, exact_series: None, asked: HashSet::new(), exact_asked: HashSet::new(),
               current: 0, voi: None, invert: false, pose: fit(), progress: Value::Null, painted: None, started: Instant::now(), started_epoch_ms: 0, active: true }
    }
}

fn fit() -> View {
    View { fit: true, zoom: 1.0, pan_x: 0.0, pan_y: 0.0, rotate: 0, flip_h: false, flip_v: false }
}

impl App {
    /// One message of `lab/viewer-shell/whole/view.js`; what goes back to the page, replies and events, in order.
    pub fn message(&mut self, m: &Value) -> Vec<Value> {
        let reply = |v: Result<Value>| match v {
            Ok(value) => json!({ "reply": m["id"], "value": value }),
            Err(e) => json!({ "reply": m["id"], "error": format!("{e:#}") }),
        };
        match m["kind"].as_str().unwrap_or("") {
            "connect" => {
                let connected = reply(self.connect(m));
                [vec![connected], self.paint_current()].concat()
            }
            "exactOnView" => vec![reply(self.exact_on_view(&m["digests"]))],
            "show" => {
                self.whole.current = m["i"].as_u64().unwrap_or(0) as usize;
                self.paint_current()
            }
            "exact" => {
                let i = self.whole.current;
                if self.whole.exact_asked.insert(i) {
                    self.ask(Ask::Exact(i as u32), true, i);
                }
                self.paint_current()
            }
            "display" => {
                self.set_display(&m["display"]);
                self.paint_current()
            }
            "size" => vec![],
            "network" => {
                if let Some(tx) = &self.whole.asks {
                    let _ = tx.send(Ask::NetworkChanged);
                }
                vec![]
            }
            "telemetry" => vec![reply(Err(anyhow::anyhow!("the app's view keeps no telemetry")))],
            "close" => {
                self.whole.asks = None;
                vec![]
            }
            kind => vec![json!({ "event": "failed", "scope": "worker", "reason": format!("the app has no message {kind:?}") })],
        }
    }

    fn connect(&mut self, m: &Value) -> Result<Value> {
        let meta = &m["meta"];
        let w = &mut self.whole;
        w.n = meta["frameCount"].as_u64().context("frameCount")? as usize;
        w.paired = meta.get("lossy").is_some();
        w.metadata = meta.clone();
        self.metadata = meta.clone();
        let on_demand = m["decode"].as_u64() == Some(1);
        w.on_demand = on_demand;
        let url = m["url"].as_str().context("url")?;
        // The native client's raw QUIC has one series a session: the pair's exact series is on its own server.
        let view = (url.split('?').next().unwrap_or(url).to_owned(), cert_hash(m["cert"].as_str().context("cert")?)?, meta.to_string());
        w.exact_series = w.paired.then(|| {
            let mut e = meta.clone();
            let o = e.as_object_mut().unwrap();
            for k in ["lossy", "codec", "exactSeries", "digests"] {
                o.remove(k);
            }
            (m["exactUrl"].as_str().unwrap_or_default().to_owned(), view.1, e)
        });
        {
            let mut h = w.held.lock().unwrap();
            *h = Held { view: vec![None; w.n], exact: vec![None; w.n], wire_bytes: vec![0; w.n], ..Default::default() };
        }
        let (tx, rx) = mpsc::unbounded_channel();
        w.asks = Some(tx);
        w.started = Instant::now();
        w.started_epoch_ms = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map_or(0, |d| d.as_millis());
        let held = w.held.clone();
        let n = w.n;
        std::thread::spawn(move || {
            let ended = tokio::runtime::Builder::new_current_thread().enable_all().build().map_err(Into::into)
                .and_then(|rt| rt.block_on(serve(view, n, on_demand, rx, &held)));
            let mut h = held.lock().unwrap();
            if let Err(e) = &ended {
                h.failed.push(format!("{e:#}"));
            }
            h.ended = Some(ended.map_or_else(|e| format!("{e:#}"), |_| "closed".into()));
        });
        Ok(json!({ "connected": true }))
    }

    fn exact_on_view(&mut self, digests: &Value) -> Result<Value> {
        let (url, cert, mut meta) = self.whole.exact_series.clone().context("not an optimal-quality view")?;
        meta["digests"] = json!({ "algorithm": "xxh3-64", "frames": digests });
        self.whole.asks.as_ref().context("not connected")?.send(Ask::ExactSeries((url, cert, meta.to_string())))
            .map_err(|_| anyhow::anyhow!("the view's session has ended"))?;
        Ok(Value::Null)
    }

    fn ask(&mut self, ask: Ask, exact: bool, i: usize) {
        if self.whole.asked.insert((exact, i)) {
            if let Some(tx) = &self.whole.asks {
                let _ = tx.send(ask);
            }
        }
    }

    fn set_display(&mut self, d: &Value) {
        let w = &mut self.whole;
        w.voi = d["window"].as_object().and_then(|v| {
            Some(Voi { center: v.get("center")?.as_f64()?, width: v.get("width")?.as_f64()?.max(1.0), function: Function::Linear })
        });
        w.invert = d["invert"].as_bool().unwrap_or(false);
        let p = &d["pose"];
        w.pose = if p.is_object() {
            View { fit: p["fit"].as_bool().unwrap_or(true), zoom: p["zoom"].as_f64().unwrap_or(1.0), pan_x: p["panX"].as_f64().unwrap_or(0.0),
                   pan_y: p["panY"].as_f64().unwrap_or(0.0), rotate: p["rotate"].as_i64().unwrap_or(0) as i32,
                   flip_h: p["flipH"].as_bool().unwrap_or(false), flip_v: p["flipV"].as_bool().unwrap_or(false) }
        } else {
            fit()
        };
    }

    /// The current slice painted from the best series held, its `shown` event; nothing while it is not held, which is asked.
    pub fn paint_current(&mut self) -> Vec<Value> {
        let i = self.whole.current;
        if i >= self.whole.n {
            return vec![];
        }
        let (samples, from_exact, wire) = {
            let h = self.whole.held.lock().unwrap();
            match (&h.exact[i], &h.view[i]) {
                (Some(s), _) => (s.clone(), true, h.wire_bytes[i]),
                (None, Some(s)) => (s.clone(), false, h.wire_bytes[i]),
                (None, None) => (Vec::new(), false, 0),
            }
        };
        if samples.is_empty() {
            if self.whole.on_demand {
                self.ask(Ask::View(i as u32), false, i);
            }
            return vec![];
        }
        if !self.whole.active {
            return vec![json!({ "event": "away", "i": i })];
        }
        match self.paint(i, &samples, from_exact) {
            Ok(mut shown) => {
                self.whole.painted = Some((i, from_exact));
                let w = &self.whole;
                let quality = if !w.paired { Value::Null } else if from_exact { "lossless".into() } else if w.exact_asked.contains(&i) { "asking".into() } else { "optimal".into() };
                let o = shown.as_object_mut().unwrap();
                o.insert("event".into(), "shown".into());
                o.insert("i".into(), i.into());
                o.insert("quality".into(), quality);
                o.insert("about".into(), json!({ "route": "app", "wireBytes": wire }));
                vec![shown]
            }
            Err(e) => vec![json!({ "event": "failed", "scope": "worker", "reason": format!("paint: {e:#}") })],
        }
    }

    fn paint(&mut self, i: usize, samples: &[u8], from_exact: bool) -> Result<Value> {
        let f = frame(&self.whole.metadata, samples)?;
        let mut d = display(&self.whole.metadata, &f)?;
        if let Some(v) = &self.whole.voi {
            d.voi = Some(Voi { center: v.center, width: v.width, function: v.function });
        }
        d.invert = self.whole.invert;
        d.view = View { ..self.whole.pose };
        let window = d.voi.as_ref().map(|v| json!({ "center": v.center, "width": v.width }));
        let mut r = self.draw(&f, &d)?;
        let o = r.as_object_mut().unwrap();
        o.insert("window".into(), window.into());
        o.insert("exact".into(), if from_exact { true.into() } else { self.view_exact(i) });
        Ok(r)
    }

    fn view_exact(&self, i: usize) -> Value {
        match self.whole.metadata["digests"]["frames"][i].as_str() {
            Some(_) => true.into(),
            None => Value::Null,
        }
    }

    /// Progress once it changes, a failure once, and the current slice painted once a better series of it has landed.
    pub fn poll(&mut self) -> Vec<Value> {
        let mut out = Vec::new();
        if self.whole.asks.is_none() {
            return out;
        }
        let (progress, new_failures, better) = {
            let mut h = self.whole.held.lock().unwrap();
            let have = h.view.iter().filter(|f| f.is_some()).count();
            let p = json!({ "have": have, "total": self.whole.n,
                "seen": { "exact": h.seen[0], "inexact": h.seen[1], "unchecked": h.seen[2], "routes": { "app": h.seen.iter().sum::<u32>() } },
                "fillMs": h.fill_ms, "ended": h.ended });
            let failures: Vec<String> = h.failed[h.told..].to_vec();
            h.told = h.failed.len();
            let i = self.whole.current;
            let better = i < self.whole.n && match self.whole.painted {
                Some((p, from_exact)) if p == i => !from_exact && h.exact[i].is_some(),
                _ => h.view[i].is_some() || h.exact[i].is_some(),
            };
            (p, failures, better)
        };
        if progress != self.whole.progress {
            self.whole.progress = progress.clone();
            out.push(json!({ "event": "progress", "progress": progress }));
        }
        out.extend(new_failures.into_iter().map(|reason| json!({ "event": "failed", "scope": "series", "reason": reason })));
        if better && self.whole.active {
            out.extend(self.paint_current());
        }
        out
    }

    pub fn whole_state(&self) -> Value {
        let h = self.whole.held.lock().unwrap();
        json!({ "count": self.whole.n, "held": h.view.iter().filter(|f| f.is_some()).count(), "exactHeld": h.exact.iter().filter(|f| f.is_some()).count(),
                "seen": h.seen, "failed": h.failed, "fillMs": h.fill_ms, "ended": h.ended, "painted": self.painted, "landed": h.landed, "sessions": h.sessions, "connectedEpochMs": self.whole.started_epoch_ms as u64,
                "renderer": self.painter.renderer, "surface": self.surface.is_some(), "current": self.whole.current })
    }
}

/// The view's session, filled or asked frame by frame, and the exact series' once its first frame is asked. A session that
/// ends, fails an ask, or whose network is gone, is dialled again while it owes frames and the app is shown: an idle one is
/// closed by its timeout.
async fn serve(view: Spec, n: usize, on_demand: bool, mut asks: mpsc::UnboundedReceiver<Ask>, held: &Mutex<Held>) -> Result<()> {
    let start = Instant::now();
    let ms = || start.elapsed().as_secs_f64() * 1000.0;
    let mut decoder = Decoder::new(&view.2)?;
    let meta: Value = serde_json::from_str(&view.2)?;
    let shift = meta["lossy"]["bitsStored"].as_u64().zip(meta["lossy"]["depth"].as_u64()).map_or(0, |(b, d)| b - d) as u32;
    let view_digests = digests(&view.2)?;
    let owed = || !on_demand && held.lock().unwrap().view.iter().any(|f| f.is_none());
    let note = |what: String| held.lock().unwrap().sessions.push((ms(), what));
    let mut vs: Option<Session> = None;
    let mut exact_series: Option<(Spec, Decoder, Option<Vec<u64>>)> = None;
    let mut es: Option<Session> = None;
    // Asked and not landed: asked again on a new session.
    let mut pending: HashSet<u32> = HashSet::new();
    let mut exact_pending: HashSet<u32> = HashSet::new();
    let mut view_dial: Option<JoinHandle<Result<Session>>> = None;
    let mut exact_dial: Option<JoinHandle<Result<Session>>> = None;
    // Zero again only once a frame lands or the network changes: a server that accepts and closes is not dialled in a spin.
    let (mut view_wait, mut exact_wait) = (Duration::ZERO, Duration::ZERO);
    let mut shown = true;
    loop {
        if shown && vs.is_none() && view_dial.is_none() && (owed() || !pending.is_empty()) {
            note(format!("view dial after {} ms", view_wait.as_millis()));
            view_dial = Some(dial_aside(&view.0, view.1, view_wait));
        }
        if let (true, None, None, Some(((url, cert, _), ..)), false) = (shown, &es, &exact_dial, &exact_series, exact_pending.is_empty()) {
            exact_dial = Some(dial_aside(url, *cert, exact_wait));
        }
        tokio::select! {
            dialled = async { view_dial.as_mut().unwrap().await }, if view_dial.is_some() => {
                view_dial = None;
                let opened = async {
                    let mut s = dialled??;
                    note("view dialled".into());
                    let missing: Vec<u32> = held.lock().unwrap().view.iter().enumerate().filter(|(_, f)| f.is_none()).map(|(i, _)| i as u32).collect();
                    match (on_demand, missing.len() == n) {
                        (false, true) => s.fill(0, n as u32 - 1).await,
                        (false, false) => ask_all(&mut s, missing).await,
                        (true, _) => ask_all(&mut s, pending.iter().copied()).await,
                    }?;
                    anyhow::Ok(s)
                }.await;
                view_wait = REDIAL_WAIT;
                vs = match opened {
                    Ok(s) => Some(s),
                    Err(e) => {
                        note(format!("view dial failed: {e:#}"));
                        None
                    }
                };
            }
            dialled = async { exact_dial.as_mut().unwrap().await }, if exact_dial.is_some() => {
                exact_dial = None;
                let opened = async {
                    let mut s = dialled??;
                    note("exact dialled".into());
                    ask_all(&mut s, exact_pending.iter().copied()).await?;
                    anyhow::Ok(s)
                }.await;
                exact_wait = REDIAL_WAIT;
                match opened {
                    Ok(s) => es = Some(s),
                    Err(e) => {
                        note(format!("exact dial failed: {e:#}"));
                        let mut h = held.lock().unwrap();
                        for k in exact_pending.drain() {
                            h.failed.push(format!("frame {k}: lossless: {e:#}"));
                        }
                    }
                }
            }
            ask = asks.recv() => match ask {
                None => break,
                Some(Ask::View(i)) => {
                    pending.insert(i);
                    if let Some(s) = vs.as_mut() {
                        if let Err(e) = s.ask(i).await {
                            (vs = None, note(format!("view ended: {e:#}"))).1
                        }
                    }
                }
                Some(Ask::ExactSeries(spec)) => {
                    let (d, dig) = (Decoder::new(&spec.2)?, digests(&spec.2)?);
                    exact_series = Some((spec, d, dig));
                }
                Some(Ask::Exact(i)) => {
                    exact_pending.insert(i);
                    if let Some(s) = es.as_mut() {
                        if let Err(e) = s.ask(i).await {
                            (es = None, note(format!("exact ended: {e:#}"))).1
                        }
                    }
                }
                Some(Ask::Shown(now)) => {
                    shown = now;
                    note(format!("{}: {}", if shown { "shown" } else { "hidden" }, datagrams(vs.as_ref())));
                    if !shown {
                        if view_dial.is_some() {
                            note("view dial aborted: hidden".into());
                        }
                        abort_dials(&mut view_dial, &mut exact_dial);
                    }
                    (view_wait, exact_wait) = (Duration::ZERO, Duration::ZERO);
                }
                Some(Ask::NetworkChanged) => {
                    abort_dials(&mut view_dial, &mut exact_dial);
                    (view_wait, exact_wait) = (Duration::ZERO, Duration::ZERO);
                    if let Some(s) = vs.take() {
                        s.close();
                        note("view ended: the network changed".into());
                    }
                    if let Some(s) = es.take() {
                        s.close();
                        note("exact ended: the network changed".into());
                    }
                }
            },
            ev = async { vs.as_mut().unwrap().next().await }, if vs.is_some() => match ev {
                Some(Ok(Event::Frame { index, body, .. })) => {
                    let decoded = decoder.decode(&body).map(|s| if shift > 0 { widened(&s, shift) } else { s });
                    let at = ms();
                    let mut h = held.lock().unwrap();
                    let i = index as usize;
                    pending.remove(&index);
                    view_wait = Duration::ZERO;
                    h.wire_bytes[i] = body.len() as u64;
                    h.landed.push((at, index));
                    match decoded {
                        Ok(samples) => match exact(&samples, view_digests.as_ref().and_then(|d| d.get(i).copied())) {
                            Exact::False => { h.seen[1] += 1; h.failed.push(format!("frame {i}: not exact")) }
                            e => {
                                h.seen[if e == Exact::True { 0 } else { 2 }] += 1;
                                h.view[i] = Some(samples);
                            }
                        },
                        Err(e) => h.failed.push(format!("frame {i}: {e:#}")),
                    }
                    if !on_demand && h.fill_ms.is_none() && h.view.iter().all(|f| f.is_some()) {
                        h.fill_ms = Some(at);
                    }
                }
                Some(Ok(Event::Refused { frame, reason })) => {
                    pending.remove(&frame);
                    held.lock().unwrap().failed.push(format!("frame {frame}: refused: {reason}"))
                }
                Some(Err(e)) => (note(datagrams(vs.take().as_ref())), note(format!("view ended: {e:#}"))).1,
                None => (note(datagrams(vs.take().as_ref())), note("view ended".into())).1,
            },
            ev = async { es.as_mut().unwrap().next().await }, if es.is_some() => match ev {
                Some(Ok(Event::Frame { index, body, .. })) => {
                    let (_, d, dig) = exact_series.as_mut().unwrap();
                    let i = index as usize;
                    exact_pending.remove(&index);
                    exact_wait = Duration::ZERO;
                    let decoded = d.decode(&body);
                    let mut h = held.lock().unwrap();
                    match decoded.map(|s| (exact(&s, dig.as_ref().and_then(|d| d.get(i).copied())), s)) {
                        Ok((Exact::True, s)) => h.exact[i] = Some(s),
                        Ok((e, _)) => h.failed.push(format!("frame {i}: lossless: {}", if e == Exact::False { "not exact" } else { "no digest" })),
                        Err(e) => h.failed.push(format!("frame {i}: lossless: {e:#}")),
                    }
                }
                Some(Ok(Event::Refused { frame, reason })) => {
                    exact_pending.remove(&frame);
                    held.lock().unwrap().failed.push(format!("frame {frame}: lossless: refused: {reason}"))
                }
                Some(Err(e)) => (es = None, note(format!("exact ended: {e:#}"))).1,
                None => (es = None, note("exact ended".into())).1,
            }
        }
    }
    if let Some(s) = vs {
        s.close();
    }
    Ok(())
}

/// A dial run beside the loop after `wait`, so a server that does not answer holds no other session's frames.
fn dial_aside(url: &str, cert: [u8; 32], wait: Duration) -> JoinHandle<Result<Session>> {
    let url = url.to_owned();
    tokio::spawn(async move {
        tokio::time::sleep(wait).await;
        dial_bounded(&url, cert, &Windows::default(), HELD_UNREAD).await
    })
}

fn abort_dials(view: &mut Option<JoinHandle<Result<Session>>>, exact: &mut Option<JoinHandle<Result<Session>>>) {
    for d in [view.take(), exact.take()].into_iter().flatten() {
        d.abort();
    }
}

fn datagrams(s: Option<&Session>) -> String {
    s.map_or("no view session".into(), |s| {
        let (sent, read) = s.datagrams();
        format!("view datagrams: sent {sent}, read {read}")
    })
}

async fn ask_all(s: &mut Session, frames: impl IntoIterator<Item = u32>) -> Result<()> {
    for i in frames {
        s.ask(i).await?;
    }
    Ok(())
}

/// A depth cut's 10-bit codes at the series' depth, each windowed at c · 2^shift: docs/av1/payload-format.md §Depth cut.
fn widened(samples: &[u8], shift: u32) -> Vec<u8> {
    samples.chunks_exact(2).flat_map(|b| (u16::from_le_bytes([b[0], b[1]]) << shift).to_le_bytes()).collect()
}

/// What goes back to the page for one of its messages, a JSON array; a message that is not JSON is answered as failed.
pub fn answer(app: &mut App, message: &str) -> Value {
    match serde_json::from_str::<Value>(message) {
        Ok(m) => app.message(&m).into(),
        Err(e) => json!([{ "event": "failed", "scope": "worker", "reason": format!("a message the app could not read: {e}") }]),
    }
}

/// Called on the app's return or its leaving: away, nothing is painted; back, the current slice is painted again.
pub fn set_active(app: &mut App, active: bool) -> Value {
    app.whole.active = active;
    if let Some(tx) = &app.whole.asks {
        let _ = tx.send(Ask::Shown(active));
    }
    if active { app.paint_current().into() } else { json!([]) }
}
