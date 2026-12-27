//! The Objective-C view's calls, declared in `modules/valdi_trial/ios/SCValdiTrialCore.h`.
use crate::{note, open, send, Command, Target};
use std::ffi::{c_char, c_void, CStr};

/// SAFETY (all below): each pointer is a NUL-terminated string or a live `CAMetalLayer`, valid for the call.
unsafe fn text<'a>(s: *const c_char) -> &'a str {
    if s.is_null() { "" } else { CStr::from_ptr(s).to_str().unwrap_or("") }
}

#[no_mangle]
pub unsafe extern "C" fn valdi_trial_open(dir: *const c_char) {
    open(text(dir));
}

#[no_mangle]
pub unsafe extern "C" fn valdi_trial_note(event: *const c_char, detail: *const c_char) {
    let detail = text(detail);
    note(text(event), serde_json::from_str(detail).unwrap_or(serde_json::Value::String(detail.into())));
}

#[no_mangle]
pub unsafe extern "C" fn valdi_trial_attach_layer(layer: *mut c_void, width: u32, height: u32) {
    send(Command::Attach { target: Target::Layer(layer), width, height });
}

#[no_mangle]
pub extern "C" fn valdi_trial_resize(width: u32, height: u32) {
    send(Command::Resize { width, height });
}

#[no_mangle]
pub extern "C" fn valdi_trial_show(slice: u32) {
    send(Command::Show(slice));
}

#[no_mangle]
pub extern "C" fn valdi_trial_detach() {
    crate::detach();
}
