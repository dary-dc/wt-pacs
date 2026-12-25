//! The native client's downloader, decode and painter behind C calls (iOS) and JNI ones (Android), for an app that paints
//! its frames under a transparent page: docs/native/evidence/paint-under-page.md. Every call but the loader's runs on the
//! app's main thread.
use anyhow::{bail, Context, Result};
use native_client::decode::Decoder;
use native_client::paint::{Display, Frame, Function, Painter, Photometric, View, Voi};
use native_client::transport::{cert_hash, dial, Event, Windows};
use native_client::verify::{digests, exact, Exact};
use serde_json::{json, Value};
use std::ffi::{c_char, CStr, CString};
use std::sync::{Arc, Mutex};

#[cfg(target_os = "android")]
mod android;
mod whole;

#[derive(Default)]
struct Loaded {
    frames: Vec<Option<Vec<u8>>>,
    exact: u32,
    unchecked: u32,
    not_exact: u32,
    failed: Vec<String>,
    ended: Option<String>,
}

pub struct App {
    /// None while the app's window has no surface (Android's between `surfaceDestroyed` and `surfaceCreated`).
    surface: Option<(wgpu::Surface<'static>, wgpu::SurfaceConfiguration)>,
    instance: wgpu::Instance,
    adapter: wgpu::Adapter,
    format: wgpu::TextureFormat,
    painter: Painter,
    /// The same painter on RGBA textures, which paints the frame off screen to compare with the layer's.
    reference: Painter,
    metadata: Value,
    loaded: Arc<Mutex<Loaded>>,
    scale: f64,
    last: Vec<u8>,
    painted: u32,
    whole: whole::Whole,
}

impl App {
    /// # Safety
    /// `target`'s layer or window outlives the surface made from it: until `detach`, a later `attach`, or the drop.
    unsafe fn open(target: wgpu::SurfaceTargetUnsafe, width: u32, height: u32, scale: f64, url: &str, cert: &str, metadata: &str) -> Result<Self> {
        let instance = wgpu::Instance::new(wgpu::InstanceDescriptor::new_without_display_handle_from_env());
        // SAFETY: the caller's contract.
        let surface = unsafe { instance.create_surface_unsafe(target) }?;
        let options = wgpu::RequestAdapterOptions { compatible_surface: Some(&surface), ..Default::default() };
        let adapter = pollster::block_on(instance.request_adapter(&options)).context("no wgpu adapter for the layer")?;
        let unorm = [wgpu::TextureFormat::Rgba8Unorm, wgpu::TextureFormat::Bgra8Unorm];
        let caps = surface.get_capabilities(&adapter);
        let format = *caps.formats.iter().find(|f| unorm.contains(f)).context("the layer offers no 8-bit unorm format")?;
        let painter = Painter::on(&adapter, format)?;
        let reference = Painter::on(&adapter, wgpu::TextureFormat::Rgba8Unorm)?;
        let mut app = Self { surface: None, instance, adapter, format, painter, reference, metadata: serde_json::from_str(metadata)?, loaded: Default::default(), scale, last: Vec::new(), painted: 0, whole: whole::Whole::new() };
        app.configure(surface, width, height)?;
        // No URL: the page's view connects it (whole.rs).
        if url.is_empty() {
            return Ok(app);
        }
        let (url, cert, metadata, loaded) = (url.to_owned(), cert_hash(cert)?, metadata.to_owned(), app.loaded.clone());
        std::thread::spawn(move || {
            let ended = tokio::runtime::Builder::new_current_thread().enable_all().build().map_err(Into::into)
                .and_then(|rt| rt.block_on(load(&url, cert, &metadata, &loaded)));
            loaded.lock().unwrap().ended = Some(ended.map_or_else(|e| format!("{e:#}"), |_| "filled".into()));
        });
        Ok(app)
    }

    /// A new layer or window for the painter, which keeps its format.
    ///
    /// # Safety
    /// As `open`'s.
    unsafe fn attach(&mut self, target: wgpu::SurfaceTargetUnsafe, width: u32, height: u32) -> Result<()> {
        self.surface = None;
        // SAFETY: the caller's contract.
        let surface = unsafe { self.instance.create_surface_unsafe(target) }?;
        self.configure(surface, width, height)
    }

    fn configure(&mut self, surface: wgpu::Surface<'static>, width: u32, height: u32) -> Result<()> {
        let caps = surface.get_capabilities(&self.adapter);
        if !caps.formats.contains(&self.format) {
            bail!("the layer no longer offers {:?}", self.format);
        }
        if !caps.usages.contains(wgpu::TextureUsages::COPY_SRC) {
            bail!("this layer's drawables cannot be read back");
        }
        let mut config = surface.get_default_config(&self.adapter, width.max(1), height.max(1)).context("the layer fits no adapter")?;
        config.format = self.format;
        config.usage |= wgpu::TextureUsages::COPY_SRC;
        surface.configure(&self.painter.device, &config);
        self.surface = Some((surface, config));
        Ok(())
    }

    /// Paints frame `index` on the layer, read back and compared with the same frame painted off screen.
    fn show(&mut self, index: usize) -> Result<Value> {
        let held = self.loaded.clone();
        let loaded = held.lock().unwrap();
        let Some(Some(samples)) = loaded.frames.get(index) else {
            return Ok(json!({ "frame": index, "painted": false, "reason": "not loaded" }));
        };
        let frame = frame(&self.metadata, samples)?;
        let display = display(&self.metadata, &frame)?;
        let mut r = self.draw(&frame, &display)?;
        r["frame"] = index.into();
        Ok(r)
    }

    /// Paints `frame` on the layer, read back and compared with the same frame painted off screen.
    fn draw(&mut self, frame: &Frame, display: &Display) -> Result<Value> {
        let Some((surface, config)) = &self.surface else {
            return Ok(json!({ "painted": false, "reason": "no surface" }));
        };
        let (wgpu::CurrentSurfaceTexture::Success(texture) | wgpu::CurrentSurfaceTexture::Suboptimal(texture)) = surface.get_current_texture() else {
            surface.configure(&self.painter.device, config);
            return Ok(json!({ "painted": false, "reason": "no drawable" }));
        };
        self.painter.draw(&texture.texture, frame, display, self.scale)?;
        let mut seen = self.painter.read(&texture.texture)?;
        if config.format == wgpu::TextureFormat::Bgra8Unorm {
            seen.chunks_exact_mut(4).for_each(|p| p.swap(0, 2));
        }
        let (width, height) = (config.width, config.height);
        let reference = self.reference.paint(frame, display, width, height, self.scale)?;
        let differing = seen.iter().zip(&reference).filter(|(a, b)| a != b).count();
        self.painter.queue.present(texture);
        self.last = seen;
        self.painted += 1;
        Ok(json!({ "painted": true, "differing": differing, "bytes": reference.len(), "width": width, "height": height }))
    }

    fn state(&self) -> Value {
        let l = self.loaded.lock().unwrap();
        let held = l.frames.iter().filter(|f| f.is_some()).count();
        let count = self.metadata["frameCount"].as_u64().unwrap_or(0);
        json!({ "count": count, "held": held, "exact": l.exact, "unchecked": l.unchecked, "notExact": l.not_exact,
                "failed": l.failed, "ended": l.ended, "painted": self.painted, "renderer": self.painter.renderer, "backend": format!("{:?}", self.adapter.get_info().backend),
                "format": format!("{:?}", self.format), "surface": self.surface.is_some() })
    }
}

/// Fills the series over `wt-pacs/1`; a frame is held only once its samples match the metadata's digest.
async fn load(url: &str, cert: [u8; 32], metadata: &str, loaded: &Mutex<Loaded>) -> Result<()> {
    let digests = digests(metadata)?;
    let mut decoder = Decoder::new(metadata)?;
    let count = serde_json::from_str::<Value>(metadata)?["frameCount"].as_u64().context("frameCount")? as usize;
    loaded.lock().unwrap().frames = vec![None; count];
    let mut session = dial(url, cert, &Windows::default()).await?;
    session.fill(0, count as u32 - 1).await?;
    for _ in 0..count {
        match session.next().await.context("the session ended with frames owed")?? {
            Event::Frame { index, body, .. } => {
                let decoded = decoder.decode(&body);
                let mut l = loaded.lock().unwrap();
                match decoded {
                    Ok(samples) => match exact(&samples, digests.as_ref().and_then(|d| d.get(index as usize).copied())) {
                        Exact::False => l.not_exact += 1,
                        e => {
                            if e == Exact::True { l.exact += 1 } else { l.unchecked += 1 }
                            l.frames[index as usize] = Some(samples);
                        }
                    },
                    Err(e) => l.failed.push(format!("frame {index}: {e:#}")),
                }
            }
            Event::Refused { frame, reason } => loaded.lock().unwrap().failed.push(format!("frame {frame} refused: {reason}")),
        }
    }
    session.close();
    Ok(())
}

fn frame<'a>(m: &Value, pixels: &'a [u8]) -> Result<Frame<'a>> {
    let int = |k: &str| m[k].as_u64().map(|v| v as u32).with_context(|| format!("metadata {k}"));
    Ok(Frame {
        pixels,
        width: int("width")?,
        height: int("height")?,
        bits: int("bitsStored")?,
        components: m["channels"].as_u64().unwrap_or(1) as u32,
        signed: m["signed"].as_bool().unwrap_or(false),
    })
}

/// As `native-window` opens a series, fitted: the metadata's first window, else the frame's range.
fn display(m: &Value, frame: &Frame) -> Result<Display> {
    let photometric = match m["photometric"].as_str().unwrap_or(if frame.components == 3 { "RGB" } else { "MONOCHROME2" }) {
        "MONOCHROME1" => Photometric::Monochrome1,
        "RGB" => Photometric::Rgb,
        _ => Photometric::Monochrome2,
    };
    let w = &m["window"];
    let function = match w["function"].as_str().unwrap_or("LINEAR") {
        "LINEAR_EXACT" => Function::LinearExact,
        "SIGMOID" => Function::Sigmoid,
        _ => Function::Linear,
    };
    let (center, width) = match (w["center"][0].as_f64(), w["width"][0].as_f64()) {
        (Some(c), Some(w)) => (c, w),
        _ => {
            let (lo, hi) = range(frame);
            ((lo + hi) / 2.0, (hi - lo).abs() + 1.0)
        }
    };
    Ok(Display {
        photometric,
        invert: false,
        slope: m["rescale"]["slope"].as_f64().unwrap_or(1.0),
        intercept: m["rescale"]["intercept"].as_f64().unwrap_or(0.0),
        voi: Some(Voi { center, width: width.max(1.0), function }),
        view: View { fit: true, zoom: 1.0, pan_x: 0.0, pan_y: 0.0, rotate: 0, flip_h: false, flip_v: false },
    })
}

fn range(f: &Frame) -> (f64, f64) {
    let samples: Box<dyn Iterator<Item = f64>> = match (f.bits > 8, f.signed) {
        (true, true) => Box::new(f.pixels.chunks_exact(2).map(|b| i16::from_le_bytes([b[0], b[1]]) as f64)),
        (true, false) => Box::new(f.pixels.chunks_exact(2).map(|b| u16::from_le_bytes([b[0], b[1]]) as f64)),
        (false, true) => Box::new(f.pixels.iter().map(|&b| b as i8 as f64)),
        (false, false) => Box::new(f.pixels.iter().map(|&b| b as f64)),
    };
    samples.fold((f64::INFINITY, f64::NEG_INFINITY), |(lo, hi), v| (lo.min(v), hi.max(v)))
}

fn text(s: *const c_char) -> String {
    // SAFETY: the app passes NUL-terminated UTF-8 it keeps alive for the call.
    unsafe { CStr::from_ptr(s) }.to_string_lossy().into_owned()
}

fn out(v: Value) -> *mut c_char {
    CString::new(v.to_string()).unwrap().into_raw()
}

/// Null on failure, with the reason in `*error` (freed by `app_painter_free`).
///
/// # Safety
/// `layer` is a `CAMetalLayer` alive as long as the app; the strings are NUL-terminated.
#[cfg(target_vendor = "apple")]
#[no_mangle]
pub unsafe extern "C" fn app_painter_open(
    layer: *mut std::ffi::c_void, width: u32, height: u32, scale: f64,
    url: *const c_char, cert: *const c_char, metadata: *const c_char, error: *mut *mut c_char,
) -> *mut App {
    // SAFETY: the caller's contract.
    let layer = wgpu::SurfaceTargetUnsafe::CoreAnimationLayer(layer);
    // SAFETY: the caller's contract.
    match unsafe { App::open(layer, width, height, scale, &text(url), &text(cert), &text(metadata)) } {
        Ok(app) => Box::into_raw(Box::new(app)),
        Err(e) => {
            // SAFETY: `error` is a valid out pointer.
            unsafe { *error = out(json!(format!("{e:#}"))) };
            std::ptr::null_mut()
        }
    }
}

/// A JSON object: the frame painted and how many bytes of it differ from the off-screen paint, or why not.
///
/// # Safety
/// `app` is from `app_painter_open`.
#[no_mangle]
pub unsafe extern "C" fn app_painter_show(app: *mut App, index: u32) -> *mut c_char {
    // SAFETY: the caller's contract.
    let app = unsafe { &mut *app };
    out(app.show(index as usize).unwrap_or_else(|e| json!({ "frame": index, "painted": false, "reason": format!("{e:#}") })))
}

/// # Safety
/// `app` is from `app_painter_open`.
#[no_mangle]
pub unsafe extern "C" fn app_painter_state(app: *mut App) -> *mut c_char {
    // SAFETY: the caller's contract.
    out(unsafe { &*app }.state())
}

/// The last frame painted, as read back from the layer: RGBA rows top-down, written to `path`.
///
/// # Safety
/// `app` is from `app_painter_open`; `path` NUL-terminated.
#[no_mangle]
pub unsafe extern "C" fn app_painter_save(app: *mut App, path: *const c_char) -> bool {
    // SAFETY: the caller's contract.
    std::fs::write(text(path), &unsafe { &*app }.last).is_ok()
}

/// # Safety
/// `s` is a string this library returned, freed once.
#[no_mangle]
pub unsafe extern "C" fn app_painter_free(s: *mut c_char) {
    // SAFETY: the caller's contract.
    drop(unsafe { CString::from_raw(s) })
}

/// The page's message, JSON; what goes back to it, a JSON array (`whole.rs`).
///
/// # Safety
/// `app` is from `app_painter_open`; `message` NUL-terminated.
#[no_mangle]
pub unsafe extern "C" fn app_painter_message(app: *mut App, message: *const c_char) -> *mut c_char {
    // SAFETY: the caller's contract.
    out(whole::answer(unsafe { &mut *app }, &text(message)))
}

/// # Safety
/// `app` is from `app_painter_open`.
#[no_mangle]
pub unsafe extern "C" fn app_painter_poll(app: *mut App) -> *mut c_char {
    // SAFETY: the caller's contract.
    out(unsafe { &mut *app }.poll().into())
}

/// # Safety
/// `app` is from `app_painter_open`.
#[no_mangle]
pub unsafe extern "C" fn app_painter_active(app: *mut App, active: bool) -> *mut c_char {
    // SAFETY: the caller's contract.
    out(whole::set_active(unsafe { &mut *app }, active))
}

/// # Safety
/// `app` is from `app_painter_open`.
#[no_mangle]
pub unsafe extern "C" fn app_painter_whole_state(app: *mut App) -> *mut c_char {
    // SAFETY: the caller's contract.
    out(unsafe { &*app }.whole_state())
}

/// The layer again at a new size, once the view has moved to the page's picture: null, or why it cannot be painted on.
///
/// # Safety
/// `app` is from `app_painter_open`; `layer` as `app_painter_open`'s.
#[cfg(target_vendor = "apple")]
#[no_mangle]
pub unsafe extern "C" fn app_painter_attach(app: *mut App, layer: *mut std::ffi::c_void, width: u32, height: u32) -> *mut c_char {
    // SAFETY: the caller's contract.
    match unsafe { (*app).attach(wgpu::SurfaceTargetUnsafe::CoreAnimationLayer(layer), width, height) } {
        Ok(()) => std::ptr::null_mut(),
        Err(e) => out(json!(format!("{e:#}"))),
    }
}
