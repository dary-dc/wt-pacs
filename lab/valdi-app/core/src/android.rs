//! The Kotlin view's calls: `com.wtpacs.valditrial.Core`'s external functions.
use crate::{note, open, send, Command, Target};
use jni::objects::{JClass, JObject, JString};
use jni::sys::jint;
use jni::JNIEnv;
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
    pub fn surface_target(&self) -> wgpu::SurfaceTargetUnsafe {
        use raw_window_handle::{AndroidDisplayHandle, AndroidNdkWindowHandle, RawDisplayHandle, RawWindowHandle};
        wgpu::SurfaceTargetUnsafe::RawHandle {
            raw_display_handle: Some(RawDisplayHandle::Android(AndroidDisplayHandle::new())),
            raw_window_handle: RawWindowHandle::AndroidNdk(AndroidNdkWindowHandle::new(self.0)),
        }
    }
}

impl Drop for Window {
    fn drop(&mut self) {
        // SAFETY: the reference ANativeWindow_fromSurface acquired, released once.
        unsafe { ANativeWindow_release(self.0.as_ptr()) }
    }
}

fn text(env: &mut JNIEnv, s: &JString) -> String {
    env.get_string(s).map(String::from).unwrap_or_default()
}

#[no_mangle]
pub extern "system" fn Java_com_wtpacs_valditrial_Core_open(mut env: JNIEnv, _: JClass, dir: JString) {
    let dir = text(&mut env, &dir);
    open(&dir);
}

#[no_mangle]
pub extern "system" fn Java_com_wtpacs_valditrial_Core_note(mut env: JNIEnv, _: JClass, event: JString, detail: JString) {
    let (event, detail) = (text(&mut env, &event), text(&mut env, &detail));
    note(&event, serde_json::from_str(&detail).unwrap_or(serde_json::Value::String(detail)));
}

#[no_mangle]
pub extern "system" fn Java_com_wtpacs_valditrial_Core_attach(env: JNIEnv, _: JClass, surface: JObject, width: jint, height: jint) {
    // SAFETY: env and surface are this call's own; the result is a new reference the Window releases.
    let window = unsafe { ANativeWindow_fromSurface(env.get_raw().cast(), surface.as_raw().cast()) };
    match NonNull::new(window) {
        Some(w) => send(Command::Attach { target: Target::Window(Window(w)), width: width as u32, height: height as u32 }),
        None => note("attach failed", "the surface has no window".into()),
    }
}

#[no_mangle]
pub extern "system" fn Java_com_wtpacs_valditrial_Core_resize(_: JNIEnv, _: JClass, width: jint, height: jint) {
    send(Command::Resize { width: width as u32, height: height as u32 });
}

#[no_mangle]
pub extern "system" fn Java_com_wtpacs_valditrial_Core_show(_: JNIEnv, _: JClass, slice: jint) {
    send(Command::Show(slice.max(0) as u32));
}

#[no_mangle]
pub extern "system" fn Java_com_wtpacs_valditrial_Core_detach(_: JNIEnv, _: JClass) {
    crate::detach();
}
