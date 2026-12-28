//! JNI entry points for `net.wtpacs.viewershell.Native`; a ring or a session crosses as its `Arc`'s raw pointer.
use crate::{runtime, Journal, Ring, Session, ToPage};
use jni::errors::ThrowRuntimeExAndDefault;
use jni::objects::{JByteBuffer, JClass, JObject, JString};
use jni::sys::{jboolean, jint, jlong};
use jni::{Env, EnvUnowned};
use std::sync::{atomic::Ordering::SeqCst, Arc};
use std::time::Duration;

fn arg(env: &Env, s: &JString) -> String {
    s.try_to_string(env).unwrap_or_default()
}

/// What a call failed with, thrown to Java as a RuntimeException.
#[derive(Debug)]
struct Failed(String);

impl std::fmt::Display for Failed {
    fn fmt(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
        f.write_str(&self.0)
    }
}

impl std::error::Error for Failed {}

impl From<jni::errors::Error> for Failed {
    fn from(e: jni::errors::Error) -> Self {
        Self(e.to_string())
    }
}

impl From<anyhow::Error> for Failed {
    fn from(e: anyhow::Error) -> Self {
        Self(format!("{e:#}"))
    }
}

fn call<'a, T: Default>(
    mut env: EnvUnowned<'a>,
    f: impl FnOnce(&mut Env<'a>) -> Result<T, Failed>,
) -> T {
    env.with_env(f).resolve::<ThrowRuntimeExAndDefault>()
}

/// SAFETY: `ptr` came from `Arc::into_raw` in this file and has not been freed.
unsafe fn borrowed<T>(ptr: jlong) -> std::mem::ManuallyDrop<Arc<T>> {
    std::mem::ManuallyDrop::new(Arc::from_raw(ptr as *const T))
}

/// A direct buffer's address and size.
fn mapped(env: &Env, memory: &JByteBuffer) -> Result<(*mut u8, usize), Failed> {
    let base = env.get_direct_buffer_address(memory)?;
    let size = env.get_direct_buffer_capacity(memory)?;
    if base.is_null() || size == 0 {
        return Err(Failed("the shared memory is not a direct buffer".into()));
    }
    Ok((base, size))
}

/// The process's shared memory, `memory` the direct buffer androidx.webkit maps it to, and `journal` the second one or
/// null; the Java side keeps both referenced for the process's life.
#[no_mangle]
pub extern "system" fn Java_net_wtpacs_viewershell_Native_ringOpen<'a>(
    env: EnvUnowned<'a>,
    _: JClass<'a>,
    memory: JByteBuffer<'a>,
    journal: JByteBuffer<'a>,
) -> jlong {
    call(env, |env| {
        let (base, size) = mapped(env, &memory)?;
        // SAFETY: the mapping is held for the process (MainActivity.Link), the ring never freed, and only its places written.
        let mut ring = unsafe { Ring::new(base, size) };
        if !journal.is_null() {
            let (base, size) = mapped(env, &journal)?;
            // SAFETY: as the ring's; androidx.webkit maps it page-aligned, and only through atomics is it written.
            ring = ring.with_journal(unsafe { Journal::new(base, size) });
        }
        Ok(Arc::into_raw(Arc::new(ring)) as jlong)
    })
}

/// The bytes a new page life's reset dropped, or -1 while a session still holds the ring.
#[no_mangle]
pub extern "system" fn Java_net_wtpacs_viewershell_Native_ringReset<'a>(
    env: EnvUnowned<'a>,
    _: JClass<'a>,
    ring: jlong,
) -> jint {
    // SAFETY: `ring` is ringOpen's, never freed.
    call(env, |_| {
        Ok(unsafe { borrowed::<Ring>(ring) }
            .reset()
            .map_or(-1, |n| n as jint))
    })
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_viewershell_Native_giveBack<'a>(
    env: EnvUnowned<'a>,
    _: JClass<'a>,
    ring: jlong,
    at: jint,
) -> jboolean {
    // SAFETY: `ring` is ringOpen's, never freed; 0, the messages link's, holds no place to give back.
    call(env, |_| {
        Ok(ring != 0 && at >= 0 && unsafe { borrowed::<Ring>(ring) }.give_back(at as usize))
    })
}

/// `{"written": bytes told whole, "waits": takes that waited for space}`, JSON.
#[no_mangle]
pub extern "system" fn Java_net_wtpacs_viewershell_Native_ringCounts<'a>(
    env: EnvUnowned<'a>,
    _: JClass<'a>,
    ring: jlong,
) -> JString<'a> {
    call(env, |env| {
        if ring == 0 {
            return Ok(JString::from_str(env, "null")?);
        }
        // SAFETY: `ring` is ringOpen's, never freed.
        let ring = unsafe { borrowed::<Ring>(ring) };
        let (w, n) = (ring.written.load(SeqCst), ring.waits.load(SeqCst));
        Ok(JString::from_str(env, format!(r#"{{"written":{w},"waits":{n}}}"#))?)
    })
}

/// `ring` 0 is the messages link: every envelope comes back from `next` as a byte array.
#[no_mangle]
pub extern "system" fn Java_net_wtpacs_viewershell_Native_dial<'a>(
    env: EnvUnowned<'a>,
    _: JClass<'a>,
    ring: jlong,
    server: JString<'a>,
    cert: JString<'a>,
    query: JString<'a>,
    dial: jint,
) -> jlong {
    call(env, |env| {
        // SAFETY: `ring` is ringOpen's, never freed.
        let ring = (ring != 0).then(|| Arc::clone(&*unsafe { borrowed::<Ring>(ring) }));
        let _enter = runtime().enter();
        let session = Session::dial(
            arg(env, &server),
            &arg(env, &cert),
            &arg(env, &query),
            ring,
            dial as u32,
        )?;
        Ok(Arc::into_raw(Arc::new(session)) as jlong)
    })
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_viewershell_Native_send<'a>(
    env: EnvUnowned<'a>,
    _: JClass<'a>,
    session: jlong,
    text: JString<'a>,
) {
    // SAFETY: `session` is dial's and not yet freed.
    call(env, |env| {
        unsafe { borrowed::<Session>(session) }.send(arg(env, &text));
        Ok(())
    })
}

/// The next thing to post to the page: a `String`, a `byte[]`, or null when `wait_ms` passed with nothing. The last is
/// the link's `close`, after which the session is freed with `free`.
#[no_mangle]
pub extern "system" fn Java_net_wtpacs_viewershell_Native_next<'a>(
    env: EnvUnowned<'a>,
    _: JClass<'a>,
    session: jlong,
    wait_ms: jint,
) -> JObject<'a> {
    call(env, |env| {
        // SAFETY: `session` is dial's and not yet freed.
        let session = unsafe { borrowed::<Session>(session) };
        let mut events = session.events.lock().unwrap();
        let wait = Duration::from_millis(wait_ms.max(0) as u64);
        Ok(
            match runtime().block_on(async { tokio::time::timeout(wait, events.recv()).await }) {
                Ok(Some(ToPage::Text(t))) => JString::from_str(env, t)?.into(),
                Ok(Some(ToPage::Bytes(b))) => env.byte_array_from_slice(&b)?.into(),
                _ => JObject::null(),
            },
        )
    })
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_viewershell_Native_close<'a>(
    env: EnvUnowned<'a>,
    _: JClass<'a>,
    session: jlong,
) {
    // SAFETY: `session` is dial's and not yet freed.
    call(env, |_| {
        unsafe { borrowed::<Session>(session) }.close();
        Ok(())
    })
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_viewershell_Native_free<'a>(
    env: EnvUnowned<'a>,
    _: JClass<'a>,
    session: jlong,
) {
    // SAFETY: `session` is dial's; the caller uses it no more.
    call(env, |_| {
        drop(unsafe { Arc::from_raw(session as *const Session) });
        Ok(())
    })
}

#[no_mangle]
pub extern "system" fn Java_net_wtpacs_viewershell_Native_micros<'a>(
    _: EnvUnowned<'a>,
    _: JClass<'a>,
) -> jlong {
    crate::stamps::micros() as jlong
}

/// The latest stamps as JSON, `[[hop, micros, drops], …]`, drops `null` before a socket is watched.
#[no_mangle]
pub extern "system" fn Java_net_wtpacs_viewershell_Native_stamps<'a>(
    env: EnvUnowned<'a>,
    _: JClass<'a>,
) -> JString<'a> {
    let pairs: Vec<String> = crate::stamps::latest()
        .iter()
        .map(|(hop, at, drops)| match drops {
            Some(d) => format!("[{hop},{at},{d}]"),
            None => format!("[{hop},{at},null]"),
        })
        .collect();
    call(env, |env| {
        Ok(JString::from_str(env, format!("[{}]", pairs.join(",")))?)
    })
}
