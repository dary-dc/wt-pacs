//! The one call UniFFI cannot carry, a Java `Surface`, turned into the `ANativeWindow` wgpu draws on.

use crate::Answer;
use std::ffi::c_void;
use std::ptr::NonNull;

#[link(name = "android")]
extern "C" {
    fn ANativeWindow_fromSurface(env: *mut c_void, surface: *mut c_void) -> *mut c_void;
    fn ANativeWindow_release(window: *mut c_void);
}

/// An `ANativeWindow` reference, released when dropped.
pub struct Window(NonNull<c_void>);

impl Window {
    pub fn pointer(&self) -> NonNull<c_void> {
        self.0
    }
}

impl Drop for Window {
    fn drop(&mut self) {
        // SAFETY: the reference ANativeWindow_fromSurface acquired, released once.
        unsafe { ANativeWindow_release(self.0.as_ptr()) }
    }
}

/// `Surfaces.window(surface)` in Kotlin: the window's address, 0 when the surface has none.
#[no_mangle]
pub extern "system" fn Java_net_wtpacs_composeapp_Surfaces_window(env: *mut c_void, _class: *mut c_void, surface: *mut c_void) -> i64 {
    // SAFETY: env and surface are the JNI call's own, valid for its duration; the result is a new reference.
    unsafe { ANativeWindow_fromSurface(env, surface) as i64 }
}

/// The view's window, from `Surfaces.window`, as the painter's surface; the core owns the reference from here.
#[uniffi::export]
pub fn attach_window(window: u64, width: u32, height: u32) -> Answer<()> {
    let window = NonNull::new(window as usize as *mut c_void).map(Window).ok_or(anyhow::anyhow!("the surface has no window"))?;
    Ok(crate::gpu::attach_android(window, width, height)?)
}
