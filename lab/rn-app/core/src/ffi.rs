//! C entry points, for the iOS module. Every call answers a JSON string the caller frees with `rn_free`:
//! `{"error": …}` on failure.
use serde_json::json;
use std::ffi::{c_char, CStr, CString};
use std::time::Duration;

fn text<'a>(p: *const c_char) -> &'a str {
    if p.is_null() {
        return "";
    }
    // SAFETY: the caller passes a NUL-terminated string that outlives the call.
    unsafe { CStr::from_ptr(p) }.to_str().unwrap_or("")
}

fn answer(r: anyhow::Result<String>) -> *mut c_char {
    let s = r.unwrap_or_else(|e| json!({ "error": format!("{e:#}") }).to_string());
    CString::new(s).expect("no NUL in JSON").into_raw()
}

/// Writes `samples` to `path` when one is given.
pub fn keep(path: &str, samples: &[u8]) -> anyhow::Result<()> {
    if !path.is_empty() {
        std::fs::write(path, samples)?;
    }
    Ok(())
}

#[no_mangle]
pub extern "C" fn rn_open(url: *const c_char, cert_sha256: *const c_char, metadata: *const c_char) -> *mut c_char {
    answer(crate::open(text(url), text(cert_sha256), text(metadata)).map(|()| "{}".into()))
}

#[no_mangle]
pub extern "C" fn rn_want(order: *const c_char) -> *mut c_char {
    answer(crate::want(text(order)).map(|()| "{}".into()))
}

#[no_mangle]
pub extern "C" fn rn_network_changed() -> *mut c_char {
    answer(crate::network_changed().map(|()| "{}".into()))
}

#[no_mangle]
pub extern "C" fn rn_events(wait_ms: u32) -> *mut c_char {
    answer(crate::events(Duration::from_millis(wait_ms.into())))
}

/// `rgba` holds `len` bytes; `samples_path`, empty or null, keeps none.
#[no_mangle]
pub extern "C" fn rn_paint(
    index: u32,
    display: *const c_char,
    width: u32,
    height: u32,
    dpr: f64,
    rgba: *mut u8,
    len: usize,
    samples_path: *const c_char,
) -> *mut c_char {
    // SAFETY: the caller owns `len` writable bytes at `rgba` for the call.
    let rgba = unsafe { std::slice::from_raw_parts_mut(rgba, len) };
    let path = text(samples_path);
    let mut samples = Vec::new();
    answer(crate::paint(index, text(display), width, height, dpr, rgba, (!path.is_empty()).then_some(&mut samples)).and_then(|r| {
        keep(path, &samples)?;
        Ok(r)
    }))
}

#[no_mangle]
pub extern "C" fn rn_free(s: *mut c_char) {
    if !s.is_null() {
        // SAFETY: `s` came from `CString::into_raw` in this module and is freed once.
        drop(unsafe { CString::from_raw(s) });
    }
}
