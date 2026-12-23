//! JNI entry points for `net.wtpacs.rnapp.Core`, each the C entry point's JSON answer as a Java string.
use jni::objects::{JByteBuffer, JClass, JString};
use jni::sys::{jdouble, jint, jstring};
use jni::JNIEnv;
use serde_json::json;
use std::time::Duration;

fn arg(env: &mut JNIEnv, s: &JString) -> String {
    env.get_string(s).map(Into::into).unwrap_or_default()
}

fn answer(env: &mut JNIEnv, r: anyhow::Result<String>) -> jstring {
    let s = r.unwrap_or_else(|e| json!({ "error": format!("{e:#}") }).to_string());
    env.new_string(s).map(|s| s.into_raw()).unwrap_or(std::ptr::null_mut())
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_rnapp_Core_open(mut env: JNIEnv, _: JClass, url: JString, cert: JString, metadata: JString) -> jstring {
    let (url, cert, metadata) = (arg(&mut env, &url), arg(&mut env, &cert), arg(&mut env, &metadata));
    let r = crate::open(&url, &cert, &metadata).map(|()| "{}".into());
    answer(&mut env, r)
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_rnapp_Core_want(mut env: JNIEnv, _: JClass, order: JString) -> jstring {
    let order = arg(&mut env, &order);
    let r = crate::want(&order).map(|()| "{}".into());
    answer(&mut env, r)
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_rnapp_Core_networkChanged(mut env: JNIEnv, _: JClass) -> jstring {
    let r = crate::network_changed().map(|()| "{}".into());
    answer(&mut env, r)
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_rnapp_Core_events(mut env: JNIEnv, _: JClass, wait_ms: jint) -> jstring {
    let r = crate::events(Duration::from_millis(wait_ms.max(0) as u64));
    answer(&mut env, r)
}

/// `rgba` is a direct buffer of at least `width * height * 4` bytes; `samples_path` empty keeps none.
#[no_mangle]
pub extern "system" fn Java_net_wtpacs_rnapp_Core_paint(
    mut env: JNIEnv,
    _: JClass,
    index: jint,
    display: JString,
    width: jint,
    height: jint,
    dpr: jdouble,
    rgba: JByteBuffer,
    samples_path: JString,
) -> jstring {
    let (display, path) = (arg(&mut env, &display), arg(&mut env, &samples_path));
    let r = (|| {
        let ptr = env.get_direct_buffer_address(&rgba)?;
        let len = env.get_direct_buffer_capacity(&rgba)?;
        // SAFETY: the Java side holds the direct buffer for the call and nothing else writes it meanwhile.
        let rgba = unsafe { std::slice::from_raw_parts_mut(ptr, len) };
        let mut samples = Vec::new();
        let r = crate::paint(index as u32, &display, width as u32, height as u32, dpr, rgba, (!path.is_empty()).then_some(&mut samples))?;
        crate::ffi::keep(&path, &samples)?;
        Ok(r)
    })();
    answer(&mut env, r)
}
