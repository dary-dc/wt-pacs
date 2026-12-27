//! The trial's native part: `client/native`'s session and decoders, each decoded frame held here and lent to the
//! JavaScript by address. docs/app/evidence/react-native-runs-the-page.md §10
use anyhow::{Context, Result};
use native_client::count::Sent;
use native_client::transport::cert_hash;
use native_client::verify::{digests, Exact};
use native_client::view::{decoders, sessions, Decoded, DEPTH};
use serde_json::{json, Value};
use std::collections::HashMap;
use std::ffi::{c_char, CStr, CString};
use std::sync::{mpsc as std_mpsc, Arc, Mutex};
use std::time::{Duration, Instant};
use tokio::sync::{mpsc, watch};

type Frames = Arc<Mutex<HashMap<u32, Arc<Vec<u8>>>>>;

struct Viewer {
    _runtime: tokio::runtime::Runtime,
    want: Arc<watch::Sender<Vec<u32>>>,
    _network: mpsc::UnboundedSender<()>,
    events: Mutex<std_mpsc::Receiver<Value>>,
    frames: Frames,
}

static VIEWER: Mutex<Option<Arc<Viewer>>> = Mutex::new(None);

fn viewer() -> Result<Arc<Viewer>> {
    VIEWER.lock().unwrap().clone().context("not open")
}

/// One viewer at a time: an open replaces the last. `mutant` "flip" changes one byte of each frame after its check.
pub fn open(url: &str, cert_sha256: &str, metadata: &str, mutant: &str) -> Result<()> {
    let hash = cert_hash(cert_sha256)?;
    VIEWER.lock().unwrap().take();
    let runtime = tokio::runtime::Builder::new_multi_thread().worker_threads(2).enable_all().thread_name("net").build()?;
    let (want, want_rx) = watch::channel(Vec::new());
    let want = Arc::new(want);
    let (network, network_rx) = mpsc::unbounded_channel();
    let (events_tx, events) = std_mpsc::channel();
    let (jobs_tx, jobs_rx) = mpsc::channel(DEPTH);
    let (decoded_tx, decoded_rx) = mpsc::channel(2);
    let (done_tx, done_rx) = mpsc::unbounded_channel();
    decoders(1, metadata, digests(metadata)?, None, jobs_rx, decoded_tx, done_tx)?;
    let meta: Value = serde_json::from_str(metadata).context("metadata JSON")?;
    let shape = Shape { wide: meta["bitsStored"].as_u64().context("metadata.bitsStored")? > 8, signed: meta["signed"].as_bool() == Some(true) };
    let frames = Frames::default();
    runtime.spawn(collect(decoded_rx, frames.clone(), want.clone(), events_tx.clone(), shape, mutant == "flip"));
    runtime.spawn(sessions(url.to_owned(), hash, want_rx, jobs_tx, done_rx, network_rx, events_tx, Instant::now()));
    *VIEWER.lock().unwrap() = Some(Arc::new(Viewer { _runtime: runtime, want, _network: network, events: Mutex::new(events), frames }));
    Ok(())
}

/// The store's misses, less the frames held here: a redial asks only what is still owed, as the page's downloader does.
pub fn want(order: &str) -> Result<()> {
    let mut order: Vec<u32> = serde_json::from_str(order).context("want: a JSON array of indices")?;
    let v = viewer()?;
    let held = v.frames.lock().unwrap();
    order.retain(|i| !held.contains_key(i));
    v.want.send_replace(order);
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

#[derive(Clone, Copy)]
struct Shape {
    wide: bool,
    signed: bool,
}

async fn collect(
    mut decoded: mpsc::Receiver<Sent<Decoded>>,
    frames: Frames,
    want: Arc<watch::Sender<Vec<u32>>>,
    events: std_mpsc::Sender<Value>,
    shape: Shape,
    flip: bool,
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
            Ok(mut samples) => {
                if flip {
                    let mid = samples.len() / 2;
                    samples[mid] ^= 1;
                }
                let (min, max) = range(&samples, shape);
                let bytes = samples.len();
                frames.lock().unwrap().insert(index, Arc::new(samples));
                // Changed in place, telling no receiver: the running session asks on; a redial reads the want without it.
                want.send_if_modified(|w| {
                    w.retain(|&i| i != index);
                    false
                });
                json!({ "frame": index, "exact": exact, "bytes": bytes, "min": min, "max": max })
            }
            Err(reason) => json!({ "frame": index, "exact": false, "reason": reason }),
        };
        if events.send(event).is_err() {
            return;
        }
    }
}

/// The samples' least and greatest value, for the controller's window where the metadata gives none.
fn range(samples: &[u8], s: Shape) -> (i64, i64) {
    let it: Box<dyn Iterator<Item = i64>> = match (s.wide, s.signed) {
        (true, false) => Box::new(samples.chunks_exact(2).map(|c| u16::from_le_bytes([c[0], c[1]]) as i64)),
        (true, true) => Box::new(samples.chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]]) as i64)),
        (false, false) => Box::new(samples.iter().map(|&b| b as i64)),
        (false, true) => Box::new(samples.iter().map(|&b| b as i8 as i64)),
    };
    it.fold((i64::MAX, i64::MIN), |(lo, hi), v| (lo.min(v), hi.max(v)))
}

fn text<'a>(p: *const c_char) -> &'a str {
    if p.is_null() {
        return "";
    }
    // SAFETY: the caller passes a NUL-terminated string that outlives the call.
    unsafe { CStr::from_ptr(p) }.to_str().unwrap_or("")
}

fn answer(r: Result<String>) -> *mut c_char {
    let s = r.unwrap_or_else(|e| json!({ "error": format!("{e:#}") }).to_string());
    CString::new(s).expect("no NUL in JSON").into_raw()
}

#[no_mangle]
pub extern "C" fn rp_open(url: *const c_char, cert: *const c_char, metadata: *const c_char, mutant: *const c_char) -> *mut c_char {
    answer(open(text(url), text(cert), text(metadata), text(mutant)).map(|()| "{}".into()))
}

#[no_mangle]
pub extern "C" fn rp_want(order: *const c_char) -> *mut c_char {
    answer(want(text(order)).map(|()| "{}".into()))
}

#[no_mangle]
pub extern "C" fn rp_events(wait_ms: u32) -> *mut c_char {
    answer(events(Duration::from_millis(wait_ms.into())))
}

/// Frame `index`'s samples, lent: `*data` and `*len` set, and a handle that `rp_frame_free` gives back; null when not held.
#[no_mangle]
pub extern "C" fn rp_frame(index: u32, data: *mut *const u8, len: *mut usize) -> *const Vec<u8> {
    let Some(frame) = viewer().ok().and_then(|v| v.frames.lock().unwrap().get(&index).cloned()) else {
        return std::ptr::null();
    };
    // SAFETY: the caller passes two writable out-pointers.
    unsafe {
        *data = frame.as_ptr();
        *len = frame.len();
    }
    Arc::into_raw(frame)
}

#[no_mangle]
pub extern "C" fn rp_frame_free(handle: *const Vec<u8>) {
    if !handle.is_null() {
        // SAFETY: `handle` came from `rp_frame` and is given back once.
        drop(unsafe { Arc::from_raw(handle) });
    }
}

#[no_mangle]
pub extern "C" fn rp_xxh3(data: *const u8, len: usize) -> u64 {
    // SAFETY: the caller owns `len` readable bytes at `data` for the call.
    xxhash_rust::xxh3::xxh3_64(unsafe { std::slice::from_raw_parts(data, len) })
}

/// `text` written to the app's own files as `name`: Android's files directory, iOS's Documents.
#[no_mangle]
pub extern "C" fn rp_write(name: *const c_char, text_: *const c_char) -> *mut c_char {
    answer(write(text(name), text(text_)).map(|()| "{}".into()))
}

#[cfg(target_os = "android")]
fn files() -> Result<std::path::PathBuf> {
    Ok("/data/data/net.wtpacs.rnpage/files".into())
}

#[cfg(not(target_os = "android"))]
fn files() -> Result<std::path::PathBuf> {
    Ok(std::path::PathBuf::from(std::env::var("HOME").context("HOME")?).join("Documents"))
}

fn write(name: &str, text: &str) -> Result<()> {
    let dir = files()?;
    std::fs::create_dir_all(&dir)?;
    std::fs::write(dir.join(name), text).with_context(|| format!("write {name}"))
}

#[no_mangle]
pub extern "C" fn rp_free(s: *mut c_char) {
    if !s.is_null() {
        // SAFETY: `s` came from `CString::into_raw` in this module and is freed once.
        drop(unsafe { CString::from_raw(s) });
    }
}
