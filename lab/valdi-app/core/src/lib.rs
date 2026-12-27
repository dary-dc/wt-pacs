//! The painter behind the Valdi custom view: one thread owns the surface; the views send it commands and notes.
#![cfg_attr(not(any(target_os = "android", target_vendor = "apple")), allow(unreachable_code, unused_variables, dead_code))]

#[cfg(target_os = "android")]
mod android;
#[cfg(target_vendor = "apple")]
mod ios;
mod series;

use anyhow::{Context, Result};
use native_client::paint::Painter;
use serde_json::{json, Value};
use std::io::Write;
use std::path::PathBuf;
use std::sync::mpsc::{channel, Sender};
use std::sync::{Mutex, OnceLock};
use std::time::Instant;

/// The paints read back and written beside the rows, at most, on each surface.
const KEPT: u32 = 12;

pub enum Command {
    Attach { target: Target, width: u32, height: u32 },
    Resize { width: u32, height: u32 },
    Show(u32),
    /// Answered once the surface is dropped.
    Detach(Sender<()>),
}

/// What the surface is made on; the view outlives it, since `Detach` is sent before the view goes.
pub enum Target {
    #[cfg(target_os = "android")]
    Window(android::Window),
    #[cfg(target_vendor = "apple")]
    Layer(*mut std::ffi::c_void),
    /// None on a computer: the crate builds there for its checks.
    #[cfg(not(any(target_os = "android", target_vendor = "apple")))]
    None(std::convert::Infallible),
}

// SAFETY: the target is touched only on the painter's thread, which is the only one that receives it.
unsafe impl Send for Target {}

struct Log {
    dir: PathBuf,
    start: Instant,
}

static LOG: OnceLock<Log> = OnceLock::new();
static PAINTER: Mutex<Option<Sender<Command>>> = Mutex::new(None);

/// Where the rows and kept paints go: the app's own files, set once before any command.
pub fn open(dir: &str) {
    let _ = std::fs::create_dir_all(dir);
    let _ = LOG.set(Log { dir: PathBuf::from(dir), start: Instant::now() });
}

/// One row in `rows.jsonl`, stamped with the calling thread and the time since `open` (order only, not a phone's time).
pub fn note(event: &str, detail: Value) {
    let Some(log) = LOG.get() else { return };
    let thread = std::thread::current();
    let row = json!({
        "ms": log.start.elapsed().as_secs_f64() * 1e3,
        "thread": thread.name().map(str::to_owned).unwrap_or_else(|| format!("{:?}", thread.id())),
        "event": event,
        "detail": detail,
    });
    if let Ok(mut f) = std::fs::OpenOptions::new().create(true).append(true).open(log.dir.join("rows.jsonl")) {
        let _ = writeln!(f, "{row}");
    }
}

pub fn send(command: Command) {
    let mut painter = PAINTER.lock().unwrap();
    let tx = painter.get_or_insert_with(|| {
        let (tx, rx) = channel();
        std::thread::Builder::new().name("painter".into()).spawn(move || run(rx)).expect("the painter's thread");
        tx
    });
    let _ = tx.send(command);
}

/// The surface dropped before this returns, so the view may go; a second at most.
pub fn detach() {
    let (tx, rx) = channel();
    send(Command::Detach(tx));
    let _ = rx.recv_timeout(std::time::Duration::from_secs(1));
}

struct Gpu {
    surface: wgpu::Surface<'static>,
    config: wgpu::SurfaceConfiguration,
    painter: Painter,
    _target: Target,
}

fn run(rx: std::sync::mpsc::Receiver<Command>) {
    let (mut gpu, mut slice, mut attaches, mut kept) = (None::<Gpu>, 0u32, 0u32, 0u32);
    let mut seen = std::collections::HashSet::new();
    for command in rx {
        let paint = match command {
            Command::Attach { target, width, height } => {
                gpu = None;
                attaches += 1;
                kept = 0;
                seen.clear();
                match attach(target, width, height) {
                    Ok(g) => {
                        note("attached", json!({ "width": width, "height": height, "format": format!("{:?}", g.config.format), "renderer": g.painter.renderer }));
                        gpu = Some(g);
                        true
                    }
                    Err(e) => {
                        note("attach failed", json!(format!("{e:#}")));
                        false
                    }
                }
            }
            Command::Resize { width, height } => match gpu.as_mut() {
                Some(g) => {
                    g.config.width = width.max(1);
                    g.config.height = height.max(1);
                    g.surface.configure(&g.painter.device, &g.config);
                    note("resized", json!({ "width": width, "height": height }));
                    true
                }
                None => false,
            },
            Command::Show(i) => {
                slice = i.min(series::SLICES - 1);
                gpu.is_some()
            }
            Command::Detach(done) => {
                note("detached", json!({ "had_surface": gpu.is_some() }));
                gpu = None;
                let _ = done.send(());
                false
            }
        };
        let Some(g) = gpu.as_ref().filter(|_| paint) else { continue };
        let keep = kept < KEPT && seen.insert(slice);
        match draw(g, slice, keep.then(|| format!("paint-{attaches}-{slice}.rgba"))) {
            Ok(row) => {
                kept += keep as u32;
                note("painted", row);
            }
            Err(e) => note("paint failed", json!(format!("{e:#}"))),
        }
    }
}

fn attach(target: Target, width: u32, height: u32) -> Result<Gpu> {
    let instance = wgpu::Instance::new(wgpu::InstanceDescriptor::new_without_display_handle_from_env());
    let unsafe_target = match &target {
        #[cfg(target_os = "android")]
        Target::Window(w) => w.surface_target(),
        #[cfg(target_vendor = "apple")]
        Target::Layer(layer) => wgpu::SurfaceTargetUnsafe::CoreAnimationLayer(*layer),
        #[cfg(not(any(target_os = "android", target_vendor = "apple")))]
        Target::None(never) => match *never {},
    };
    // SAFETY: the view outlives the surface: Detach drops it before the view goes.
    let surface = unsafe { instance.create_surface_unsafe(unsafe_target) }?;
    let options = wgpu::RequestAdapterOptions { compatible_surface: Some(&surface), ..Default::default() };
    let adapter = pollster::block_on(instance.request_adapter(&options)).context("no wgpu adapter for the view")?;
    let caps = surface.get_capabilities(&adapter);
    let unorm = [wgpu::TextureFormat::Rgba8Unorm, wgpu::TextureFormat::Bgra8Unorm];
    let format = *caps.formats.iter().find(|f| unorm.contains(f)).with_context(|| format!("no 8-bit unorm format in {:?}", caps.formats))?;
    let mut config = surface.get_default_config(&adapter, width.max(1), height.max(1)).context("the surface fits no adapter")?;
    config.format = format;
    config.usage |= caps.usages & wgpu::TextureUsages::COPY_SRC;
    let painter = Painter::on(&adapter, format)?;
    surface.configure(&painter.device, &config);
    Ok(Gpu { surface, config, painter, _target: target })
}

/// One paint of `slice`, presented; with `keep`, the presented texture (or the same paint offscreen) read back as RGBA.
fn draw(g: &Gpu, slice: u32, keep: Option<String>) -> Result<Value> {
    let texture = match g.surface.get_current_texture() {
        wgpu::CurrentSurfaceTexture::Success(t) | wgpu::CurrentSurfaceTexture::Suboptimal(t) => t,
        _ => {
            g.surface.configure(&g.painter.device, &g.config);
            anyhow::bail!("the surface was not ready: configured again");
        }
    };
    let samples = series::slice(slice);
    let frame = series::frame(&samples);
    let display = series::display();
    g.painter.draw(&texture.texture, &frame, &display, 1.0)?;
    let mut row = json!({ "slice": slice, "width": g.config.width, "height": g.config.height });
    if let Some(name) = keep {
        let from_surface = g.config.usage.contains(wgpu::TextureUsages::COPY_SRC);
        let mut rgba = if from_surface { g.painter.read(&texture.texture)? } else { g.painter.paint(&frame, &display, g.config.width, g.config.height, 1.0)? };
        if from_surface && g.config.format == wgpu::TextureFormat::Bgra8Unorm {
            rgba.chunks_exact_mut(4).for_each(|p| p.swap(0, 2));
        }
        std::fs::write(LOG.get().context("no log")?.dir.join(&name), rgba)?;
        row["kept"] = json!({ "file": name, "from": if from_surface { "surface" } else { "offscreen" } });
    }
    g.painter.queue.present(texture);
    Ok(row)
}
