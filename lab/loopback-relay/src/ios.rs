//! C entry points for the iOS shell (`lab/page-whole/ios/relay.h`): one relay a process.
use crate::Relay;
use std::ffi::{c_char, CStr};
use std::sync::Mutex;

static RELAY: Mutex<Option<Relay>> = Mutex::new(None);

/// The port the relay listens on, on 127.0.0.1; -1 if it could not start, its reason on stderr.
///
/// # Safety
/// Each argument is a NUL-terminated string valid for the call.
#[no_mangle]
pub unsafe extern "C" fn relay_start(
    server: *const c_char,
    cert_sha256: *const c_char,
    key: *const c_char,
    network: u64,
) -> i32 {
    // SAFETY: the caller's contract above.
    let text = |s: *const c_char| unsafe { CStr::from_ptr(s) }.to_string_lossy().into_owned();
    let (server, cert, key) = (text(server), text(cert_sha256), text(key));
    let started = native_client::transport::cert_hash(&cert)
        .and_then(|pin| Relay::start(&server, Some(pin), "127.0.0.1:0", key, network));
    match started {
        Ok(relay) => {
            let port = relay.port() as i32;
            *RELAY.lock().unwrap() = Some(relay);
            port
        }
        Err(err) => {
            eprintln!("the relay did not start: {err:#}");
            -1
        }
    }
}

#[no_mangle]
pub extern "C" fn relay_network_changed(network: u64) {
    if let Some(relay) = RELAY.lock().unwrap().as_ref() {
        relay.network_changed(network);
    }
}

#[no_mangle]
pub extern "C" fn relay_stop() {
    if let Some(relay) = RELAY.lock().unwrap().take() {
        relay.stop();
    }
}
