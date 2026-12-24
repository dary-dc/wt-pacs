//! The Compose app's core: `client/native`'s session, decoders, check, plan and painter behind UniFFI calls that carry
//! indices only; the painter draws into the platform's own view. docs/native/evidence/compose-app.md §The app, as built

#[cfg(target_os = "android")]
mod android;
mod display;
mod gpu;

use anyhow::{Context, Result};
use native_client::count::Sent;
use native_client::paint::Frame;
use native_client::transport::{cert_hash, dial, Windows};
use native_client::verify::{digests, Exact};
use native_client::view::{decoders, download, Decoded, Done, Store};
use serde_json::{json, Value};
use std::collections::HashMap;
use std::path::PathBuf;
use std::sync::{mpsc as std_mpsc, Arc, Mutex};
use std::time::{Duration, Instant};
use tokio::sync::{mpsc, watch};

uniffi::setup_scaffolding!();

/// Asks on the wire at once, as the product's downloader keeps them.
const DEPTH: usize = 8;
const RETRY: Duration = Duration::from_millis(500);
/// Bytes of decoded frames held, as the page's `VIEW_MEMORY` (client/view/controller.js).
const VIEW_MEMORY: usize = 256 << 20;

#[derive(Debug, uniffi::Error)]
pub enum CoreError {
    Failed { reason: String },
}

impl std::fmt::Display for CoreError {
    fn fmt(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
        let CoreError::Failed { reason } = self;
        f.write_str(reason)
    }
}

impl std::error::Error for CoreError {}

impl From<anyhow::Error> for CoreError {
    fn from(e: anyhow::Error) -> Self {
        CoreError::Failed { reason: format!("{e:#}") }
    }
}

type Answer<T> = std::result::Result<T, CoreError>;

/// The frame shown and what the store holds: `client/native`'s plan, as `window.rs` keeps it.
struct Plan {
    store: Store,
    current: u32,
    /// Frames asked only this close to the one shown; 0 for as many as the store's budget holds.
    reach: u32,
    count: u32,
    frame_bytes: usize,
    /// Each held frame's decoded range, for the display when the metadata names no window.
    ranges: HashMap<u32, (i64, i64)>,
    exact: u32,
    inexact: u32,
}

impl Plan {
    fn want(&self) -> Vec<u32> {
        let want = self.store.want(self.current, self.count, self.frame_bytes);
        want.into_iter().filter(|i| self.reach == 0 || i.abs_diff(self.current) < self.reach).collect()
    }
}

struct Shape {
    width: u32,
    height: u32,
    bits: u32,
    components: u32,
    signed: bool,
}

struct Viewer {
    _runtime: tokio::runtime::Runtime,
    want: watch::Sender<Vec<u32>>,
    network: mpsc::UnboundedSender<()>,
    events: Mutex<std_mpsc::Receiver<Value>>,
    plan: Arc<Mutex<Plan>>,
    meta: Value,
    shape: Shape,
    files: PathBuf,
    started: Instant,
}

static VIEWER: Mutex<Option<Arc<Viewer>>> = Mutex::new(None);

fn viewer() -> Result<Arc<Viewer>> {
    VIEWER.lock().unwrap().clone().context("not open")
}

/// One viewer at a time: an open replaces the last. `files` is where `paint` keeps what the runner reads.
#[uniffi::export]
pub fn open(url: String, cert_sha256: String, metadata: String, files: String) -> Answer<()> {
    let hash = cert_hash(&cert_sha256)?;
    let meta: Value = serde_json::from_str(&metadata).context("metadata JSON")?;
    let n = |k: &str| meta[k].as_u64().map(|v| v as u32).with_context(|| format!("metadata.{k}"));
    let shape = Shape {
        width: n("width")?,
        height: n("height")?,
        bits: n("bitsStored")?,
        components: n("channels").unwrap_or(1),
        signed: meta["signed"].as_bool() == Some(true),
    };
    let count = n("frameCount")?;
    let frame_bytes = (shape.width * shape.height * shape.components) as usize * if shape.bits > 8 { 2 } else { 1 };
    let plan = Plan {
        store: Store::new(VIEW_MEMORY),
        current: 0,
        reach: 0,
        count,
        frame_bytes,
        ranges: HashMap::new(),
        exact: 0,
        inexact: 0,
    };
    let runtime = tokio::runtime::Builder::new_multi_thread().worker_threads(2).enable_all().thread_name("net").build().map_err(anyhow::Error::from)?;
    let (want, want_rx) = watch::channel(Vec::new());
    let (network, network_rx) = mpsc::unbounded_channel();
    let (events_tx, events) = std_mpsc::channel();
    let (jobs_tx, jobs_rx) = mpsc::channel(DEPTH);
    let (decoded_tx, decoded_rx) = mpsc::channel(2);
    let (done_tx, done_rx) = mpsc::unbounded_channel();
    decoders(1, &metadata, digests(&metadata)?, None, jobs_rx, decoded_tx, done_tx)?;
    let plan = Arc::new(Mutex::new(plan));
    let started = Instant::now();
    runtime.spawn(collect(decoded_rx, plan.clone(), want.clone(), events_tx.clone(), shape.bits > 8, shape.signed));
    runtime.spawn(sessions(url, hash, want_rx, jobs_tx, done_rx, network_rx, events_tx, started));
    let viewer = Viewer { _runtime: runtime, want, network, events: Mutex::new(events), plan, meta, shape, files: files.into(), started };
    if let Some(old) = VIEWER.lock().unwrap().replace(Arc::new(viewer)) {
        drop(old);
    }
    Ok(())
}

/// The reader's frame: the want becomes the frames around it the store does not hold, within `reach` when not 0.
#[uniffi::export]
pub fn show(index: u32, reach: u32) -> Answer<()> {
    let v = viewer()?;
    let mut plan = v.plan.lock().unwrap();
    (plan.current, plan.reach) = (index, reach);
    v.want.send_replace(plan.want());
    Ok(())
}

/// What the store holds: `{ "current", "exact", "inexact", "count", "held" }` (`held`: the frame shown is held).
#[uniffi::export]
pub fn state() -> Answer<String> {
    let v = viewer()?;
    let plan = v.plan.lock().unwrap();
    let held = plan.store.get(plan.current).is_some();
    Ok(json!({ "current": plan.current, "exact": plan.exact, "inexact": plan.inexact, "count": plan.count, "held": held, "bytes": plan.store.bytes() }).to_string())
}

/// The system's word that the default network changed.
#[uniffi::export]
pub fn network_changed() -> Answer<()> {
    viewer()?.network.send(()).ok();
    Ok(())
}

/// Every event since the last call, waiting up to `wait_ms` for the first: a JSON array.
#[uniffi::export]
pub fn events(wait_ms: u32) -> Answer<String> {
    let v = viewer()?;
    let rx = v.events.lock().unwrap();
    let mut out: Vec<Value> = rx.recv_timeout(Duration::from_millis(wait_ms.into())).into_iter().collect();
    out.extend(rx.try_iter());
    Ok(Value::Array(out).to_string())
}

/// Frame `index` drawn into the attached view at 1:1 device pixels; `keep`, when not empty, names the
/// `<keep>.rgba` and `<keep>.samples` written for the runner.
#[uniffi::export]
pub fn paint(index: u32, keep: String) -> Answer<String> {
    let v = viewer()?;
    let plan = v.plan.lock().unwrap();
    let pixels = plan.store.get(index).with_context(|| format!("frame {index} not held"))?;
    let display_json = display_of(&v.meta, &v.shape, plan.ranges.get(&index).copied());
    let display = display::parse(&display_json)?;
    let s = &v.shape;
    let frame = Frame { pixels, width: s.width, height: s.height, bits: s.bits, components: s.components, signed: s.signed };
    let at = Instant::now();
    let drawn = gpu::draw(&frame, &display, !keep.is_empty())?;
    let ms = at.elapsed().as_secs_f64() * 1e3;
    if let Some(rgba) = &drawn.rgba {
        std::fs::write(v.files.join(format!("{keep}.rgba")), rgba).context("keep the paint")?;
        std::fs::write(v.files.join(format!("{keep}.samples")), pixels).context("keep the samples")?;
    }
    Ok(json!({ "ms": ms, "renderer": drawn.renderer, "format": drawn.format, "kept": drawn.kept, "thread": thread_name(), "display": display_json }).to_string())
}

/// Wall time since the open, in ms, for the rows.
#[uniffi::export]
pub fn since_open() -> f64 {
    viewer().map(|v| ms(v.started)).unwrap_or(0.0)
}

/// `client/view/controller.js`'s `display` at full depth: the metadata's window, else the frame's decoded range.
fn display_of(meta: &Value, shape: &Shape, range: Option<(i64, i64)>) -> Value {
    let rescale = meta.get("rescale").cloned().unwrap_or(json!({ "slope": 1, "intercept": 0 }));
    let (slope, intercept) = (rescale["slope"].as_f64().unwrap_or(1.0), rescale["intercept"].as_f64().unwrap_or(0.0));
    let voi = match meta.get("window") {
        Some(w) => json!({ "center": w["center"][0], "width": w["width"][0], "function": w.get("function").cloned().unwrap_or(json!("LINEAR")) }),
        None => {
            let (lo, hi) = range.unwrap_or((0, 0));
            let (lo, hi) = (lo as f64 * slope + intercept, hi as f64 * slope + intercept);
            json!({ "center": (lo + hi) / 2.0, "width": (hi - lo).abs().max(0.0) + 1.0, "function": "LINEAR" })
        }
    };
    let photometric = meta.get("photometric").cloned().unwrap_or(json!(if shape.components == 3 { "RGB" } else { "MONOCHROME2" }));
    let view = json!({ "fit": false, "zoom": 1, "panX": 0, "panY": 0, "rotate": 0, "flipH": false, "flipV": false });
    json!({ "photometric": photometric, "rescale": rescale, "voi": voi, "invert": false, "view": view })
}

fn thread_name() -> String {
    std::thread::current().name().unwrap_or("unnamed").to_owned()
}

fn ms(started: Instant) -> f64 {
    started.elapsed().as_secs_f64() * 1e3
}

/// Each decoded frame into the store, the want renewed, and its shape told to the Kotlin; samples never cross.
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
                json!({ "frame": index, "exact": exact, "min": min, "max": max, "thread": thread_name() })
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

/// The downloader on one session at a time. On the system's word a new session is dialled first and the old one's
/// downloader then dropped (make-before-break); a session that ends is dialled again. Frames owed are asked again on
/// the new session from the plan's current want. As `lab/rn-app/core`'s, on `claude/app-trial-react-native`.
#[allow(clippy::too_many_arguments)]
async fn sessions(
    url: String,
    hash: [u8; 32],
    want: watch::Receiver<Vec<u32>>,
    jobs: mpsc::Sender<Sent<native_client::view::Job>>,
    mut done: mpsc::UnboundedReceiver<Sent<Done>>,
    mut network: mpsc::UnboundedReceiver<()>,
    events: std_mpsc::Sender<Value>,
    started: Instant,
) {
    let current: Arc<Mutex<Option<mpsc::UnboundedSender<Sent<Done>>>>> = Arc::new(Mutex::new(None));
    let relay = current.clone();
    tokio::spawn(async move {
        while let Some(d) = done.recv().await {
            if let Some(tx) = relay.lock().unwrap().as_ref() {
                let _ = tx.send(d);
            }
        }
    });
    let mut dials = 0u32;
    let mut cause = "open";
    loop {
        let session = loop {
            match dial(&url, hash, &Windows::default()).await {
                Ok(s) => break s,
                Err(e) => {
                    let _ = events.send(json!({ "dial": dials, "cause": cause, "error": format!("{e:#}"), "at": ms(started) }));
                    tokio::time::sleep(RETRY).await;
                }
            }
        };
        let _ = events.send(json!({ "dial": dials, "cause": cause, "ok": true, "at": ms(started), "thread": thread_name() }));
        dials += 1;
        let (tx, rx) = mpsc::unbounded_channel();
        *current.lock().unwrap() = Some(tx);
        let mut task = tokio::spawn(download(session, want.clone(), jobs.clone(), rx, None, DEPTH));
        tokio::select! {
            ended = &mut task => {
                let why = match ended { Ok(Ok(())) => "closed".to_owned(), Ok(Err(e)) => format!("{e:#}"), Err(e) => e.to_string() };
                let _ = events.send(json!({ "ended": dials - 1, "reason": why, "at": ms(started) }));
                cause = "ended";
                tokio::time::sleep(RETRY).await;
            }
            Some(()) = network.recv() => {
                let _ = events.send(json!({ "network": "changed", "session": dials - 1, "at": ms(started) }));
                cause = "network";
                let old = task;
                // The old downloader runs until the new session is up, then stops: its asks go to the new one.
                tokio::spawn(async move {
                    tokio::time::sleep(Duration::from_secs(2)).await;
                    old.abort();
                });
            }
        }
    }
}
