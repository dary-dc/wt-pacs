//! JNI entry points for `net.wtpacs.rnapp.Core`, each the C entry point's JSON answer as a Java string.
use jni::errors::ThrowRuntimeExAndDefault;
use jni::objects::{JByteBuffer, JClass, JString};
use jni::sys::{jdouble, jint};
use jni::{Env, EnvUnowned};
use serde_json::json;
use std::time::Duration;

fn arg(env: &Env, s: &JString) -> String {
    s.try_to_string(env).unwrap_or_default()
}

fn answer<'a>(mut env: EnvUnowned<'a>, f: impl FnOnce(&mut Env<'a>) -> anyhow::Result<String>) -> JString<'a> {
    env.with_env(|env| {
        let s = f(env).unwrap_or_else(|e| json!({ "error": format!("{e:#}") }).to_string());
        JString::from_str(env, s)
    })
    .resolve::<ThrowRuntimeExAndDefault>()
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_rnapp_Core_open<'a>(
    env: EnvUnowned<'a>,
    _: JClass<'a>,
    url: JString<'a>,
    cert: JString<'a>,
    metadata: JString<'a>,
) -> JString<'a> {
    answer(env, |env| {
        crate::open(&arg(env, &url), &arg(env, &cert), &arg(env, &metadata))?;
        Ok("{}".into())
    })
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_rnapp_Core_want<'a>(env: EnvUnowned<'a>, _: JClass<'a>, order: JString<'a>) -> JString<'a> {
    answer(env, |env| {
        crate::want(&arg(env, &order))?;
        Ok("{}".into())
    })
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_rnapp_Core_networkChanged<'a>(env: EnvUnowned<'a>, _: JClass<'a>) -> JString<'a> {
    answer(env, |_| {
        crate::network_changed()?;
        Ok("{}".into())
    })
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_rnapp_Core_events<'a>(env: EnvUnowned<'a>, _: JClass<'a>, wait_ms: jint) -> JString<'a> {
    answer(env, |_| crate::events(Duration::from_millis(wait_ms.max(0) as u64)))
}

/// `rgba` is a direct buffer of at least `width * height * 4` bytes; `samples_path` empty keeps none.
#[no_mangle]
pub extern "system" fn Java_net_wtpacs_rnapp_Core_paint<'a>(
    env: EnvUnowned<'a>,
    _: JClass<'a>,
    index: jint,
    display: JString<'a>,
    width: jint,
    height: jint,
    dpr: jdouble,
    rgba: JByteBuffer<'a>,
    samples_path: JString<'a>,
) -> JString<'a> {
    answer(env, |env| {
        let (display, path) = (arg(env, &display), arg(env, &samples_path));
        let ptr = env.get_direct_buffer_address(&rgba)?;
        let len = env.get_direct_buffer_capacity(&rgba)?;
        // SAFETY: the Java side holds the direct buffer for the call and nothing else writes it meanwhile.
        let rgba = unsafe { std::slice::from_raw_parts_mut(ptr, len) };
        let mut samples = Vec::new();
        let r = crate::paint(index as u32, &display, width as u32, height as u32, dpr, rgba, (!path.is_empty()).then_some(&mut samples))?;
        crate::ffi::keep(&path, &samples)?;
        Ok(r)
    })
}
