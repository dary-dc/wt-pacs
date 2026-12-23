//! The app's one viewer: `client/native`'s downloader, decoders, check, store and painter behind calls the Dart makes
//! with indices only. The frame's bytes never leave Rust. docs/native/evidence/flutter-app.md §The app, as built

mod display;
mod ffi;

use anyhow::{Context, Result};
use native_client::count::Sent;
use native_client::paint::{Frame, Painter};
use native_client::transport::{cert_hash, dial, Windows};
use native_client::verify::{digests, Exact};
use native_client::view::{decoders, download, Decoded, Done, Job, Store};
use serde_json::{json, Value};
use std::collections::HashMap;
use std::sync::atomic::{AtomicBool, AtomicU32, Ordering};
use std::sync::{mpsc as std_mpsc, Arc, Mutex};
use std::time::{Duration, Instant};
use tokio::sync::{mpsc, watch};

/// Asks on the wire at once, as the product's downloader keeps them.
const DEPTH: usize = 8;
const RETRY: Duration = Duration::from_millis(500);
/// The browser's default memory window: the series' whole decoded frames that fit (`client/view/controller.js`).
const BUDGET: usize = 256 << 20;

/// The planner: `client/native`'s store and its want around the frame shown.
struct Plan {
    store: Mutex<Store>,
    ranges: Mutex<HashMap<u32, (i64, i64)>>,
    near: AtomicU32,
    alone: AtomicBool,
    count: u32,
    frame_bytes: usize,
    want: watch::Sender<Vec<u32>>,
}

impl Plan {
    /// The want replaced: the frame shown alone, or the frames the budget holds around it, less those held.
    fn ask(&self) {
        let near = self.near.load(Ordering::Acquire);
        let store = self.store.lock().unwrap();
        let want = if self.alone.load(Ordering::Acquire) {
            store.get(near).map_or_else(|| vec![near], |_| Vec::new())
        } else {
            store.want(near, self.count, self.frame_bytes)
        };
        self.want.send_if_modified(|old| {
            *old != want && {
                *old = want;
                true
            }
        });
    }
}

struct Viewer {
    _runtime: tokio::runtime::Runtime,
    plan: Arc<Plan>,
    network: mpsc::UnboundedSender<()>,
    events: Mutex<std_mpsc::Receiver<Value>>,
    meta: Value,
    shape: (u32, u32, u32, u32, bool),
    painter: Mutex<Option<Result<Painter, String>>>,
}

static VIEWER: Mutex<Option<Arc<Viewer>>> = Mutex::new(None);

fn viewer() -> Result<Arc<Viewer>> {
    VIEWER.lock().unwrap().clone().context("not open")
}

/// One viewer at a time: an open replaces the last.
pub fn open(url: &str, cert_sha256: &str, metadata: &str) -> Result<()> {
    let hash = cert_hash(cert_sha256)?;
    let meta: Value = serde_json::from_str(metadata).context("metadata JSON")?;
    let n = |k: &str| {
        meta[k]
            .as_u64()
            .map(|v| v as u32)
            .with_context(|| format!("metadata.{k}"))
    };
    let (width, height, bits, count) = (
        n("width")?,
        n("height")?,
        n("bitsStored")?,
        n("frameCount")?,
    );
    let components = n("channels").unwrap_or(1);
    let signed = meta["signed"].as_bool() == Some(true);
    let frame_bytes =
        (width * height * components) as usize * if bits > 8 && components == 1 { 2 } else { 1 };
    let runtime = tokio::runtime::Builder::new_multi_thread()
        .worker_threads(2)
        .enable_all()
        .thread_name("net")
        .build()?;
    let (want, want_rx) = watch::channel(Vec::new());
    let (network, network_rx) = mpsc::unbounded_channel();
    let (events_tx, events) = std_mpsc::channel();
    let (jobs_tx, jobs_rx) = mpsc::channel(DEPTH);
    let (decoded_tx, decoded_rx) = mpsc::channel(2);
    let (done_tx, done_rx) = mpsc::unbounded_channel();
    decoders(
        1,
        metadata,
        digests(metadata)?,
        None,
        jobs_rx,
        decoded_tx,
        done_tx,
    )?;
    let plan = Arc::new(Plan {
        store: Mutex::new(Store::new(BUDGET)),
        ranges: Mutex::new(HashMap::new()),
        near: AtomicU32::new(0),
        alone: AtomicBool::new(true),
        count,
        frame_bytes,
        want,
    });
    runtime.spawn(collect(
        decoded_rx,
        plan.clone(),
        events_tx.clone(),
        bits > 8 && components == 1,
        signed,
    ));
    runtime.spawn(sessions(
        url.to_owned(),
        hash,
        want_rx,
        jobs_tx,
        done_rx,
        network_rx,
        events_tx,
        Instant::now(),
    ));
    let painter = Mutex::new(None);
    let viewer = Viewer {
        _runtime: runtime,
        plan,
        network,
        events: Mutex::new(events),
        meta,
        shape: (width, height, bits, components, signed),
        painter,
    };
    if let Some(old) = VIEWER.lock().unwrap().replace(Arc::new(viewer)) {
        drop(old);
    }
    Ok(())
}

/// Frame `index` is the one shown: wanted alone, or with the frames around it.
pub fn show(index: u32, alone: bool) -> Result<()> {
    let v = viewer()?;
    v.plan.near.store(index, Ordering::Release);
    v.plan.alone.store(alone, Ordering::Release);
    v.plan.ask();
    Ok(())
}

/// The system's word that the default network changed.
pub fn network_changed() -> Result<()> {
    let v = viewer()?;
    let _ = v.network.send(());
    Ok(())
}

/// Every event since the last call, waiting up to `wait` for the first.
pub fn events(wait: Duration) -> Result<String> {
    let v = viewer()?;
    let rx = v.events.lock().unwrap();
    let mut out: Vec<Value> = rx.recv_timeout(wait).into_iter().collect();
    out.extend(rx.try_iter());
    Ok(Value::Array(out).to_string())
}

/// Frame `index` painted by `client/native`'s painter at `width` × `height` device pixels into `rgba`'s first
/// `width * height * 4` bytes, under the display `client/view/controller.js` would give it; `samples`, when given,
/// gets the frame's samples, for the runner's reference.
pub fn paint(
    index: u32,
    width: u32,
    height: u32,
    dpr: f64,
    rgba: &mut [u8],
    samples: Option<&mut Vec<u8>>,
) -> Result<String> {
    let v = viewer()?;
    let (w, h, bits, components, signed) = v.shape;
    let (min, max) = *v
        .plan
        .ranges
        .lock()
        .unwrap()
        .get(&index)
        .with_context(|| format!("frame {index} not held"))?;
    let shown = display::for_frame(&v.meta, index as usize, min, max, components);
    let at = Instant::now();
    let mut painter = v.painter.lock().unwrap();
    let painter = painter.get_or_insert_with(|| Painter::new().map_err(|e| format!("{e:#}")));
    let painter = painter
        .as_ref()
        .map_err(|e| anyhow::anyhow!("painter: {e}"))?;
    let store = v.plan.store.lock().unwrap();
    let pixels = store
        .get(index)
        .with_context(|| format!("frame {index} not held"))?;
    let frame = Frame {
        pixels,
        width: w,
        height: h,
        bits,
        components,
        signed,
    };
    let painted = painter.paint(&frame, &display::parse(&shown)?, width, height, dpr)?;
    anyhow::ensure!(
        rgba.len() >= painted.len(),
        "{} bytes to paint into, {} painted",
        rgba.len(),
        painted.len()
    );
    rgba[..painted.len()].copy_from_slice(&painted);
    if let Some(out) = samples {
        out.extend_from_slice(pixels);
    }
    let ms = at.elapsed().as_secs_f64() * 1e3;
    Ok(json!({ "ms": ms, "renderer": painter.renderer, "thread": thread_name(), "main": on_main(), "display": shown }).to_string())
}

fn thread_name() -> String {
    std::thread::current()
        .name()
        .unwrap_or("unnamed")
        .to_owned()
}

#[cfg(target_vendor = "apple")]
fn on_main() -> bool {
    extern "C" {
        fn pthread_main_np() -> i32;
    }
    // SAFETY: takes nothing, reads the calling thread's state.
    unsafe { pthread_main_np() == 1 }
}

/// The process's first thread, the one Android starts the app on.
#[cfg(not(target_vendor = "apple"))]
fn on_main() -> bool {
    let me = std::fs::read_link("/proc/thread-self")
        .map(|p| p.to_string_lossy().into_owned())
        .unwrap_or_default();
    me.split_once("/task/").is_some_and(|(pid, tid)| pid == tid)
}

fn ms(started: Instant) -> f64 {
    started.elapsed().as_secs_f64() * 1e3
}

/// Each decoded frame put in the store, its range kept for its display, the want renewed; samples never cross.
async fn collect(
    mut decoded: mpsc::Receiver<Sent<Decoded>>,
    plan: Arc<Plan>,
    events: std_mpsc::Sender<Value>,
    wide: bool,
    signed: bool,
) {
    while let Some(d) = decoded.recv().await {
        let Decoded {
            index,
            samples,
            exact,
            written,
        } = d.received("decoded");
        written.store(true, Ordering::Release);
        let event = match (samples, exact) {
            (Ok(_), Exact::False) => {
                json!({ "frame": index, "exact": false, "reason": "exact=false" })
            }
            (Ok(samples), exact) => {
                let (min, max) = range(&samples, wide, signed);
                plan.ranges.lock().unwrap().insert(index, (min, max));
                plan.store.lock().unwrap().put(
                    index,
                    samples,
                    written,
                    plan.near.load(Ordering::Acquire),
                );
                plan.ask();
                json!({ "frame": index, "exact": matches!(exact, Exact::True), "min": min, "max": max, "thread": thread_name() })
            }
            (Err(reason), _) => json!({ "frame": index, "exact": false, "reason": reason }),
        };
        if events.send(event).is_err() {
            return;
        }
    }
}

fn range(samples: &[u8], wide: bool, signed: bool) -> (i64, i64) {
    let it: Box<dyn Iterator<Item = i64>> = match (wide, signed) {
        (true, false) => Box::new(
            samples
                .chunks_exact(2)
                .map(|c| u16::from_le_bytes([c[0], c[1]]) as i64),
        ),
        (true, true) => Box::new(
            samples
                .chunks_exact(2)
                .map(|c| i16::from_le_bytes([c[0], c[1]]) as i64),
        ),
        (false, false) => Box::new(samples.iter().map(|&b| b as i64)),
        (false, true) => Box::new(samples.iter().map(|&b| b as i8 as i64)),
    };
    it.fold((i64::MAX, i64::MIN), |(lo, hi), s| (lo.min(s), hi.max(s)))
}

/// The downloader on one session at a time. On the system's word a new session is dialled first and the old one's
/// downloader then dropped (make-before-break); a session that ends is dialled again. Frames owed are asked again on
/// the new session from the store's current want.
#[allow(clippy::too_many_arguments)]
async fn sessions(
    url: String,
    hash: [u8; 32],
    want: watch::Receiver<Vec<u32>>,
    jobs: mpsc::Sender<Sent<Job>>,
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
        let mut task = tokio::spawn(download(
            session,
            want.clone(),
            jobs.clone(),
            rx,
            None,
            DEPTH,
        ));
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
