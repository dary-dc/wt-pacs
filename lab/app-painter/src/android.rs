//! The JNI calls of `net.wtpacs.viewershell.Painter` (lab/viewer-shell/android): the app's `Surface` held as an
//! `ANativeWindow` for as long as the painter's surface is made from it.
use crate::App;
use jni_sys::{jboolean, jclass, jdouble, jint, jlong, jobject, jobjectArray, jstring, JNIEnv};
use ndk_sys::{ANativeWindow, ANativeWindow_fromSurface, ANativeWindow_release};
use serde_json::{json, Value};
use std::ffi::{CStr, CString};
use std::ptr::{null_mut, NonNull};
use wgpu::rwh::{AndroidDisplayHandle, AndroidNdkWindowHandle, RawDisplayHandle, RawWindowHandle};

pub struct Android {
    app: App,
    window: Option<NonNull<ANativeWindow>>,
}

impl Android {
    fn release(&mut self) {
        self.app.surface = None;
        if let Some(w) = self.window.take() {
            // SAFETY: the reference `window` took, released once, after the surface made from it is dropped.
            unsafe { ANativeWindow_release(w.as_ptr()) }
        }
    }
}

impl Drop for Android {
    fn drop(&mut self) {
        self.release()
    }
}

/// # Safety
/// `surface` is a live `android.view.Surface`; the window returned holds a reference, released by `ANativeWindow_release`.
unsafe fn window(env: *mut JNIEnv, surface: jobject) -> anyhow::Result<(NonNull<ANativeWindow>, wgpu::SurfaceTargetUnsafe)> {
    // SAFETY: the caller's contract.
    let window = NonNull::new(unsafe { ANativeWindow_fromSurface(env, surface) }).ok_or_else(|| anyhow::anyhow!("the Surface has no window"))?;
    let target = wgpu::SurfaceTargetUnsafe::RawHandle {
        raw_display_handle: Some(RawDisplayHandle::Android(AndroidDisplayHandle::new())),
        raw_window_handle: RawWindowHandle::AndroidNdk(AndroidNdkWindowHandle::new(window.cast())),
    };
    Ok((window, target))
}

/// # Safety
/// `s` is a live Java string.
unsafe fn text(env: *mut JNIEnv, s: jstring) -> String {
    // SAFETY: the caller's contract; the chars are released once, after they are copied.
    unsafe {
        let chars = ((**env).GetStringUTFChars.unwrap())(env, s, null_mut());
        let t = CStr::from_ptr(chars).to_string_lossy().into_owned();
        ((**env).ReleaseStringUTFChars.unwrap())(env, s, chars);
        t
    }
}

/// # Safety
/// `env` is the calling thread's.
unsafe fn string(env: *mut JNIEnv, v: Value) -> jstring {
    let c = CString::new(v.to_string()).unwrap();
    // SAFETY: the caller's contract.
    unsafe { ((**env).NewStringUTF.unwrap())(env, c.as_ptr()) }
}

/// The painter's handle, or 0 with the reason in `error[0]`.
///
/// # Safety
/// Called by the JVM with live arguments; `error` holds at least one element.
#[no_mangle]
pub unsafe extern "C" fn Java_net_wtpacs_viewershell_Painter_open(
    env: *mut JNIEnv, _: jclass, surface: jobject, width: jint, height: jint, scale: jdouble,
    url: jstring, cert: jstring, metadata: jstring, error: jobjectArray,
) -> jlong {
    // SAFETY: the JVM's arguments are live for the call; the window outlives the surface (`Android::release`).
    let opened = unsafe {
        window(env, surface).and_then(|(w, target)| {
            let app = App::open(target, width as u32, height as u32, scale, &text(env, url), &text(env, cert), &text(env, metadata));
            app.map(|app| Android { app, window: Some(w) }).inspect_err(|_| ANativeWindow_release(w.as_ptr()))
        })
    };
    match opened {
        Ok(a) => Box::into_raw(Box::new(a)) as jlong,
        Err(e) => {
            // SAFETY: as above; `error` has an element 0.
            unsafe { ((**env).SetObjectArrayElement.unwrap())(env, error, 0, string(env, json!(format!("{e:#}")))) };
            0
        }
    }
}

/// A new `Surface` for the painter: null, or why it could not be painted on.
///
/// # Safety
/// `app` is from `open`, not yet closed.
#[no_mangle]
pub unsafe extern "C" fn Java_net_wtpacs_viewershell_Painter_attach(
    env: *mut JNIEnv, _: jclass, app: jlong, surface: jobject, width: jint, height: jint,
) -> jstring {
    // SAFETY: the caller's contract.
    let a = unsafe { &mut *(app as *mut Android) };
    a.release();
    // SAFETY: as `open`'s.
    let attached = unsafe {
        window(env, surface).and_then(|(w, target)| {
            a.window = Some(w);
            a.app.attach(target, width as u32, height as u32)
        })
    };
    match attached {
        Ok(()) => null_mut(),
        // SAFETY: `env` is this thread's.
        Err(e) => unsafe { string(env, json!(format!("{e:#}"))) },
    }
}

/// The surface given up, as `surfaceDestroyed` asks before it returns.
///
/// # Safety
/// `app` is from `open`, not yet closed.
#[no_mangle]
pub unsafe extern "C" fn Java_net_wtpacs_viewershell_Painter_detach(_: *mut JNIEnv, _: jclass, app: jlong) {
    // SAFETY: the caller's contract.
    unsafe { &mut *(app as *mut Android) }.release()
}

/// # Safety
/// `app` is from `open`, not yet closed.
#[no_mangle]
pub unsafe extern "C" fn Java_net_wtpacs_viewershell_Painter_show(env: *mut JNIEnv, _: jclass, app: jlong, index: jint) -> jstring {
    // SAFETY: the caller's contract.
    let a = unsafe { &mut *(app as *mut Android) };
    let r = a.app.show(index as usize).unwrap_or_else(|e| json!({ "frame": index, "painted": false, "reason": format!("{e:#}") }));
    // SAFETY: `env` is this thread's.
    unsafe { string(env, r) }
}

/// # Safety
/// `app` is from `open`, not yet closed.
#[no_mangle]
pub unsafe extern "C" fn Java_net_wtpacs_viewershell_Painter_state(env: *mut JNIEnv, _: jclass, app: jlong) -> jstring {
    // SAFETY: the caller's contract.
    unsafe { string(env, (*(app as *mut Android)).app.state()) }
}

/// The last frame painted, as read back from the surface: RGBA rows top-down, written to `path`.
///
/// # Safety
/// `app` is from `open`, not yet closed.
#[no_mangle]
pub unsafe extern "C" fn Java_net_wtpacs_viewershell_Painter_save(env: *mut JNIEnv, _: jclass, app: jlong, path: jstring) -> jboolean {
    // SAFETY: the caller's contract.
    let (a, path) = unsafe { (&*(app as *mut Android), text(env, path)) };
    std::fs::write(path, &a.app.last).is_ok() as jboolean
}

/// The page's message, JSON; what goes back to it, a JSON array (`whole.rs`).
///
/// # Safety
/// `app` is from `open`, not yet closed.
#[no_mangle]
pub unsafe extern "C" fn Java_net_wtpacs_viewershell_Painter_message(env: *mut JNIEnv, _: jclass, app: jlong, message: jstring) -> jstring {
    // SAFETY: the caller's contract.
    let (a, m) = unsafe { (&mut *(app as *mut Android), text(env, message)) };
    // SAFETY: `env` is this thread's.
    unsafe { string(env, crate::whole::answer(&mut a.app, &m)) }
}

/// # Safety
/// `app` is from `open`, not yet closed.
#[no_mangle]
pub unsafe extern "C" fn Java_net_wtpacs_viewershell_Painter_poll(env: *mut JNIEnv, _: jclass, app: jlong) -> jstring {
    // SAFETY: the caller's contract.
    let a = unsafe { &mut *(app as *mut Android) };
    // SAFETY: `env` is this thread's.
    unsafe { string(env, a.app.poll().into()) }
}

/// # Safety
/// `app` is from `open`, not yet closed.
#[no_mangle]
pub unsafe extern "C" fn Java_net_wtpacs_viewershell_Painter_active(env: *mut JNIEnv, _: jclass, app: jlong, active: jboolean) -> jstring {
    // SAFETY: the caller's contract.
    let a = unsafe { &mut *(app as *mut Android) };
    // SAFETY: `env` is this thread's.
    unsafe { string(env, crate::whole::set_active(&mut a.app, active != 0)) }
}

/// # Safety
/// `app` is from `open`, not yet closed.
#[no_mangle]
pub unsafe extern "C" fn Java_net_wtpacs_viewershell_Painter_wholeState(env: *mut JNIEnv, _: jclass, app: jlong) -> jstring {
    // SAFETY: the caller's contract.
    unsafe { string(env, (*(app as *mut Android)).app.whole_state()) }
}
