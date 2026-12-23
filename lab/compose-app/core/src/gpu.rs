//! The painter on the platform's own view: an `ANativeWindow` (Android) or a `CAMetalLayer` (iOS) as a wgpu surface.

#[cfg(target_vendor = "apple")]
use crate::Answer;
use anyhow::{Context, Result};
use native_client::paint::{Display, Frame, Painter};
use std::sync::Mutex;

struct Gpu {
    surface: wgpu::Surface<'static>,
    config: wgpu::SurfaceConfiguration,
    painter: Painter,
    /// Released after the surface is dropped: the `ANativeWindow` the surface was made on.
    #[cfg(target_os = "android")]
    _window: crate::android::Window,
}

// SAFETY: wgpu's surface and device are Send + Sync on Vulkan and Metal; the raw window is touched only under GPU's lock.
unsafe impl Send for Gpu {}

static GPU: Mutex<Option<Gpu>> = Mutex::new(None);

pub struct Drawn {
    pub renderer: String,
    pub format: String,
    /// Where `rgba` came from: the presented texture itself, or the same paint offscreen when it cannot be read.
    pub kept: &'static str,
    pub rgba: Option<Vec<u8>>,
}

#[cfg_attr(not(any(target_os = "android", target_vendor = "apple")), allow(dead_code))]
/// The surface replaced by one on `target`, `width` × `height` device pixels.
fn attach(target: wgpu::SurfaceTargetUnsafe, width: u32, height: u32, #[cfg(target_os = "android")] window: crate::android::Window) -> Result<()> {
    *GPU.lock().unwrap() = None;
    let instance = wgpu::Instance::new(wgpu::InstanceDescriptor::new_without_display_handle_from_env());
    // SAFETY: the caller's view outlives the surface: detach drops it before the view goes.
    let surface = unsafe { instance.create_surface_unsafe(target) }?;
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
    *GPU.lock().unwrap() = Some(Gpu {
        surface,
        config,
        painter,
        #[cfg(target_os = "android")]
        _window: window,
    });
    Ok(())
}

#[cfg(target_os = "android")]
pub fn attach_android(window: crate::android::Window, width: u32, height: u32) -> Result<()> {
    use raw_window_handle::{AndroidDisplayHandle, AndroidNdkWindowHandle, RawDisplayHandle, RawWindowHandle};
    let handle = AndroidNdkWindowHandle::new(window.pointer());
    let target = wgpu::SurfaceTargetUnsafe::RawHandle {
        raw_display_handle: Some(RawDisplayHandle::Android(AndroidDisplayHandle::new())),
        raw_window_handle: RawWindowHandle::AndroidNdk(handle),
    };
    attach(target, width, height, window)
}

/// The view's `CAMetalLayer`, its address as Swift's `Unmanaged.passUnretained(layer).toOpaque()` gives it.
#[cfg(target_vendor = "apple")]
#[uniffi::export]
pub fn attach_layer(layer: u64, width: u32, height: u32) -> Answer<()> {
    let target = wgpu::SurfaceTargetUnsafe::CoreAnimationLayer(layer as usize as *mut std::ffi::c_void);
    Ok(attach(target, width, height)?)
}

/// The surface dropped, before the view that holds it goes.
#[uniffi::export]
pub fn detach() {
    *GPU.lock().unwrap() = None;
}

/// One paint, presented; with `keep`, its RGBA read back (top-down rows, RGBA order).
pub fn draw(frame: &Frame, display: &Display, keep: bool) -> Result<Drawn> {
    let gpu = GPU.lock().unwrap();
    let gpu = gpu.as_ref().context("no view attached")?;
    let texture = match gpu.surface.get_current_texture() {
        wgpu::CurrentSurfaceTexture::Success(t) | wgpu::CurrentSurfaceTexture::Suboptimal(t) => t,
        _ => {
            gpu.surface.configure(&gpu.painter.device, &gpu.config);
            anyhow::bail!("the surface was not ready: configured again");
        }
    };
    gpu.painter.draw(&texture.texture, frame, display, 1.0)?;
    let (kept, rgba) = match keep {
        false => ("", None),
        true if gpu.config.usage.contains(wgpu::TextureUsages::COPY_SRC) => ("surface", Some(gpu.painter.read(&texture.texture)?)),
        true => ("offscreen", Some(offscreen(gpu, frame, display)?)),
    };
    gpu.painter.queue.present(texture);
    let rgba = rgba.map(|mut rgba| {
        if gpu.config.format == wgpu::TextureFormat::Bgra8Unorm {
            rgba.chunks_exact_mut(4).for_each(|p| p.swap(0, 2));
        }
        rgba
    });
    let format = format!("{:?}", gpu.config.format);
    Ok(Drawn { renderer: gpu.painter.renderer.clone(), format, kept, rgba })
}

fn offscreen(gpu: &Gpu, frame: &Frame, display: &Display) -> Result<Vec<u8>> {
    let target = gpu.painter.device.create_texture(&wgpu::TextureDescriptor {
        label: None,
        size: wgpu::Extent3d { width: gpu.config.width, height: gpu.config.height, depth_or_array_layers: 1 },
        mip_level_count: 1,
        sample_count: 1,
        dimension: wgpu::TextureDimension::D2,
        format: gpu.config.format,
        usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::COPY_SRC,
        view_formats: &[],
    });
    gpu.painter.draw(&target, frame, display, 1.0)?;
    gpu.painter.read(&target)
}
