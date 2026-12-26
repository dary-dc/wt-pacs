//! The Compose app's core behind the plain C calls of `wtpacs.h`: each returns true on success and leaves its answer,
//! or the failure's reason, in `*text`. docs/native/evidence/swift-app.md §The app, as built

use compose_app_core as core;
use std::ffi::{c_char, CStr, CString};

/// SAFETY: `text` is null or points to a writable `char *`.
unsafe fn give(result: Result<String, core::CoreError>, text: *mut *mut c_char) -> bool {
    let (ok, s) = match result {
        Ok(s) => (true, s),
        Err(e) => (false, e.to_string()),
    };
    if !text.is_null() {
        *text = CString::new(s).unwrap_or_default().into_raw();
    }
    ok
}

/// SAFETY: `p` is a NUL-terminated string that lives for the call.
unsafe fn string(p: *const c_char) -> String {
    CStr::from_ptr(p).to_string_lossy().into_owned()
}

/// # Safety
/// Each pointer is a NUL-terminated string; `text` as in `give`.
#[no_mangle]
pub unsafe extern "C" fn wtpacs_open(url: *const c_char, cert_sha256: *const c_char, metadata: *const c_char, files: *const c_char, text: *mut *mut c_char) -> bool {
    give(core::open(string(url), string(cert_sha256), string(metadata), string(files)).map(|()| String::new()), text)
}

/// # Safety
/// `text` as in `give`.
#[no_mangle]
pub unsafe extern "C" fn wtpacs_show(index: u32, reach: u32, text: *mut *mut c_char) -> bool {
    give(core::show(index, reach).map(|()| String::new()), text)
}

/// # Safety
/// `text` as in `give`.
#[no_mangle]
pub unsafe extern "C" fn wtpacs_state(text: *mut *mut c_char) -> bool {
    give(core::state(), text)
}

/// # Safety
/// `text` as in `give`.
#[no_mangle]
pub unsafe extern "C" fn wtpacs_events(wait_ms: u32, text: *mut *mut c_char) -> bool {
    give(core::events(wait_ms), text)
}

/// # Safety
/// `keep` is a NUL-terminated string; `text` as in `give`.
#[no_mangle]
pub unsafe extern "C" fn wtpacs_paint(index: u32, keep: *const c_char, text: *mut *mut c_char) -> bool {
    give(core::paint(index, string(keep)), text)
}

/// # Safety
/// `layer` is a `CAMetalLayer` that outlives the surface; `text` as in `give`.
#[cfg(target_vendor = "apple")]
#[no_mangle]
pub unsafe extern "C" fn wtpacs_attach_layer(layer: *mut std::ffi::c_void, width: u32, height: u32, text: *mut *mut c_char) -> bool {
    give(core::attach_layer(layer as usize as u64, width, height).map(|()| String::new()), text)
}

#[no_mangle]
pub extern "C" fn wtpacs_since_open() -> f64 {
    core::since_open()
}

/// # Safety
/// `text` is null or a string one of these calls left in `*text`, freed once.
#[no_mangle]
pub unsafe extern "C" fn wtpacs_free(text: *mut c_char) {
    if !text.is_null() {
        drop(CString::from_raw(text));
    }
}
