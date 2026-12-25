//! `client/native`'s session, decoders, check and plan, held for the window: the Compose trial's core
//! (`lab/compose-app/core/src/lib.rs`) without its bindings.

use anyhow::{Context, Result};
use native_client::count::Sent;
use native_client::transport::cert_hash;
use native_client::verify::{digests, Exact};
use native_client::view::{decoders, sessions, Decoded, Store, DEPTH};
use serde_json::{json, Value};
use std::collections::HashMap;
use std::sync::{mpsc as std_mpsc, Arc, Mutex};
use std::time::Instant;
use tokio::sync::{mpsc, watch};

#[derive(Clone)]
pub struct Shape {
    pub width: u32,
    pub height: u32,
    pub bits: u32,
    pub components: u32,
    pub signed: bool,
    pub count: u32,
}

pub struct Plan {
    pub store: Store,
    pub current: u32,
    frame_bytes: usize,
    count: u32,
    /// Each held frame's decoded range, for the display when the metadata names no window.
    pub ranges: HashMap<u32, (i64, i64)>,
    pub exact: u32,
    pub inexact: u32,
}

impl Plan {
    fn want(&self) -> Vec<u32> {
        self.store.want(self.current, self.count, self.frame_bytes)
    }
}

pub struct Viewer {
    _runtime: tokio::runtime::Runtime,
    want: watch::Sender<Vec<u32>>,
    network: mpsc::UnboundedSender<()>,
    pub events: std_mpsc::Receiver<Value>,
    pub plan: Arc<Mutex<Plan>>,
    pub meta: Value,
    pub shape: Shape,
    pub started: Instant,
}

impl Viewer {
    pub fn open(url: &str, cert_sha256: &str, metadata: &str) -> Result<Self> {
        let hash = cert_hash(cert_sha256)?;
        let meta: Value = serde_json::from_str(metadata).context("metadata JSON")?;
        let n = |k: &str| meta[k].as_u64().map(|v| v as u32).with_context(|| format!("metadata.{k}"));
        let shape = Shape {
            width: n("width")?,
            height: n("height")?,
            bits: n("bitsStored")?,
            components: n("channels").unwrap_or(1),
            signed: meta["signed"].as_bool() == Some(true),
            count: n("frameCount")?,
        };
        let frame_bytes = (shape.width * shape.height * shape.components) as usize * if shape.bits > 8 { 2 } else { 1 };
        let plan = Plan {
            store: Store::new(frame_bytes * shape.count as usize),
            current: 0,
            frame_bytes,
            count: shape.count,
            ranges: HashMap::new(),
            exact: 0,
            inexact: 0,
        };
        let runtime = tokio::runtime::Builder::new_multi_thread().worker_threads(2).enable_all().thread_name("net").build()?;
        let (want, want_rx) = watch::channel(Vec::new());
        let (network, network_rx) = mpsc::unbounded_channel();
        let (events_tx, events) = std_mpsc::channel();
        let (jobs_tx, jobs_rx) = mpsc::channel(DEPTH);
        let (decoded_tx, decoded_rx) = mpsc::channel(2);
        let (done_tx, done_rx) = mpsc::unbounded_channel();
        decoders(1, metadata, digests(metadata)?, None, jobs_rx, decoded_tx, done_tx)?;
        let plan = Arc::new(Mutex::new(plan));
        let started = Instant::now();
        runtime.spawn(collect(decoded_rx, plan.clone(), want.clone(), events_tx.clone(), shape.bits > 8, shape.signed));
        runtime.spawn(sessions(url.to_owned(), hash, want_rx, jobs_tx, done_rx, network_rx, events_tx, started));
        let viewer = Self { _runtime: runtime, want, network, events, plan, meta, shape, started };
        viewer.show(0);
        Ok(viewer)
    }

    /// The reader's frame: the want becomes the frames around it the store does not hold.
    pub fn show(&self, index: u32) {
        let mut plan = self.plan.lock().unwrap();
        plan.current = index;
        self.want.send_replace(plan.want());
    }

    /// The system's word that the default network changed: a new session first, then the old one dropped.
    pub fn network_changed(&self) {
        self.network.send(()).ok();
    }

    pub fn ms(&self) -> f64 {
        self.started.elapsed().as_secs_f64() * 1e3
    }
}

/// Each decoded frame into the store and the want renewed; an event per frame for the rows.
async fn collect(
    mut decoded: mpsc::Receiver<Sent<Decoded>>,
    plan: Arc<Mutex<Plan>>,
    want: watch::Sender<Vec<u32>>,
    events: std_mpsc::Sender<Value>,
    wide: bool,
    signed: bool,
) {
    while let Some(d) = decoded.recv().await {
        let Decoded { index, samples, exact, written } = d.received("decoded");
        written.store(true, std::sync::atomic::Ordering::Release);
        let exact = match exact {
            Exact::True => json!(true),
            Exact::False => json!(false),
            Exact::Unchecked => Value::Null,
        };
        let event = match samples {
            Ok(samples) => {
                let (min, max) = range(&samples, wide, signed);
                let mut p = plan.lock().unwrap();
                let near = p.current;
                if p.store.put(index, samples, written, near) {
                    p.ranges.insert(index, (min, max));
                    if exact == json!(true) { p.exact += 1 } else { p.inexact += 1 }
                }
                want.send_if_modified(|old| {
                    let new = p.want();
                    *old != new && { *old = new; true }
                });
                json!({ "frame": index, "exact": exact })
            }
            Err(reason) => json!({ "frame": index, "exact": false, "reason": reason }),
        };
        if events.send(event).is_err() {
            return;
        }
    }
}

fn range(samples: &[u8], wide: bool, signed: bool) -> (i64, i64) {
    let it: Box<dyn Iterator<Item = i64>> = match (wide, signed) {
        (true, false) => Box::new(samples.chunks_exact(2).map(|c| u16::from_le_bytes([c[0], c[1]]) as i64)),
        (true, true) => Box::new(samples.chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]]) as i64)),
        (false, false) => Box::new(samples.iter().map(|&b| b as i64)),
        (false, true) => Box::new(samples.iter().map(|&b| b as i8 as i64)),
    };
    it.fold((i64::MAX, i64::MIN), |(lo, hi), s| (lo.min(s), hi.max(s)))
}
