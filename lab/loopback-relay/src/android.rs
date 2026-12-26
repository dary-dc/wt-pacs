//! JNI entry points for `net.wtpacs.pagewhole.Relay`: one relay a process.
use crate::Relay;
use jni::errors::ThrowRuntimeExAndDefault;
use jni::objects::{JClass, JString};
use jni::sys::{jint, jlong};
use jni::EnvUnowned;
use std::sync::Mutex;

static RELAY: Mutex<Option<Relay>> = Mutex::new(None);

/// The port the relay listens on, on 127.0.0.1; -1 if it could not start, its reason on stderr.
#[no_mangle]
pub extern "system" fn Java_net_wtpacs_pagewhole_Relay_start<'a>(
    mut env: EnvUnowned<'a>,
    _: JClass<'a>,
    server: JString<'a>,
    cert_sha256: JString<'a>,
    key: JString<'a>,
    network: jlong,
) -> jint {
    env.with_env(|env| -> jni::errors::Result<jint> {
        let (server, cert, key) = (
            server.try_to_string(env)?,
            cert_sha256.try_to_string(env)?,
            key.try_to_string(env)?,
        );
        let started = native_client::transport::cert_hash(&cert)
            .and_then(|pin| Relay::start(&server, Some(pin), "127.0.0.1:0", key, network as u64));
        Ok(match started {
            Ok(relay) => {
                let port = relay.port() as jint;
                *RELAY.lock().unwrap() = Some(relay);
                port
            }
            Err(err) => {
                eprintln!("the relay did not start: {err:#}");
                -1
            }
        })
    })
    .resolve::<ThrowRuntimeExAndDefault>()
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_pagewhole_Relay_networkChanged(
    _: EnvUnowned,
    _: JClass,
    network: jlong,
) {
    if let Some(relay) = RELAY.lock().unwrap().as_ref() {
        relay.network_changed(network as u64);
    }
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_pagewhole_Relay_stop(_: EnvUnowned, _: JClass) {
    if let Some(relay) = RELAY.lock().unwrap().take() {
        relay.stop();
    }
}
