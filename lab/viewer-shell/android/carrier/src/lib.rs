//! The viewer shell's native part on Android: one raw QUIC session per page dial, each frame's envelope written by
//! QUIC's read straight into the page's shared memory, the page told as its bytes land.
//! The link's messages: `docs/native/evidence/shared-memory-one-copy.md` §The link.

mod android;
pub mod stamps;

use anyhow::{bail, Context, Result};
use frame_envelope::{envelope_len, FRAME_HEAD_LEN, INDEX_LEN};
use native_client::transport::{cert_hash, Windows, ALPN};
use std::collections::VecDeque;
use std::sync::atomic::{AtomicU32, AtomicU64, Ordering::SeqCst};
use std::sync::{Arc, Mutex, OnceLock};
use tokio::sync::{mpsc, Notify};
use tokio::task::JoinSet;
use wtransport::quinn;
use wtransport::tls::client::{build_default_tls_config, ServerHashVerification};
use wtransport::tls::{rustls::RootCertStore, Sha256Digest};

/// How often a landing envelope is told of between its head and its end, in bytes.
const TOLD_EVERY: usize = 64 * 1024;

/// The shared memory's places: taken in write order, whole and contiguous, given back in any order; a place is
/// written again only once every older one is back. client/contract/fake-app.ts's `Places` is the same rule.
#[derive(Debug)]
pub struct Places {
    size: usize,
    held: VecDeque<Place>,
    used: usize,
    next: usize,
}

#[derive(Debug)]
struct Place {
    at: usize,
    n: usize,
    whole: bool,
    back: bool,
}

impl Places {
    pub fn new(size: usize) -> Self {
        Self {
            size,
            held: VecDeque::new(),
            used: 0,
            next: 0,
        }
    }

    /// Where `n` bytes go, or `None` until enough comes back; a place that would cross the end starts the next lap.
    pub fn take(&mut self, n: usize) -> Option<usize> {
        if self.used == 0 {
            self.next = 0;
        }
        let skip = if self.next + n > self.size {
            self.size - self.next
        } else {
            0
        };
        if self.used + skip + n > self.size {
            return None;
        }
        let at = if skip > 0 { 0 } else { self.next };
        self.held.push_back(Place {
            at,
            n: skip + n,
            whole: false,
            back: false,
        });
        self.used += skip + n;
        self.next = (at + n) % self.size;
        Some(at)
    }

    /// The page's: false for a place not held, given back twice, never taken, or not yet told whole, which the
    /// app may still be writing (the page's word is untrusted input).
    pub fn give_back(&mut self, at: usize) -> bool {
        self.free(at, |p| p.whole)
    }

    /// The app's, for an envelope it cut before telling it whole.
    pub fn take_back(&mut self, at: usize) -> bool {
        self.free(at, |_| true)
    }

    pub fn told_whole(&mut self, at: usize) {
        if let Some(p) = self.held.iter_mut().find(|p| p.at == at && !p.back) {
            p.whole = true;
        }
    }

    /// Space comes back oldest first, so a writer short of it waits on the page only while the page holds the oldest.
    pub fn waits_on_page(&self) -> bool {
        self.held.front().is_some_and(|p| p.whole)
    }

    fn free(&mut self, at: usize, may: impl Fn(&Place) -> bool) -> bool {
        let Some(place) = self.held.iter_mut().find(|p| p.at == at && !p.back && may(p)) else {
            return false;
        };
        place.back = true;
        while let Some(&Place { n, back: true, .. }) = self.held.front() {
            self.used -= n;
            self.held.pop_front();
        }
        true
    }
}

/// The journal's words: its header's, then a record of four (dial, at, n, unused) from `RECORDS` on; the same as
/// client/transport/ts/app-session.ts's `Journal`. docs/native/evidence/ring-fewer-notices.md §The journal
const WRITTEN: usize = 0;
const READ: usize = 1;
const ASLEEP: usize = 2;
const RECORDS: usize = 4;
const WAKE: &str = r#"{"link":"wake"}"#;
/// Told each time a writer finds the page holding the place it waits for: the page's silence, not the link's.
const FULL: &str = r#"{"link":"full"}"#;

/// The page's second shared memory: each `at` notice a record there, and a `wake` posted only when the reader has
/// said it sleeps.
pub struct Journal {
    words: *mut u32,
    slots: usize,
    writing: Mutex<()>,
}

// SAFETY: every word is reached through an `AtomicU32`, records are written under `writing`, and the Java side holds
// the mapping for the process's life (MainActivity.Link).
unsafe impl Send for Journal {}
unsafe impl Sync for Journal {}

impl Journal {
    /// # Safety
    /// `base..base + size` is 4-aligned, stays mapped, and is written by no one else in Rust for the Journal's life.
    pub unsafe fn new(base: *mut u8, size: usize) -> Self {
        Self {
            words: base.cast(),
            slots: size / 16 - 1,
            writing: Mutex::new(()),
        }
    }

    fn word(&self, i: usize) -> &AtomicU32 {
        // SAFETY: `i` is within the mapping (`new`'s contract), aligned, and every access to it is atomic.
        unsafe { AtomicU32::from_ptr(self.words.add(i)) }
    }

    /// Whether the reader must be woken, or `None` while the journal is full.
    fn try_tell(&self, dial: u32, at: u32, n: u32) -> Option<bool> {
        let _writing = self.writing.lock().unwrap();
        let written = self.word(WRITTEN).load(SeqCst);
        if written.wrapping_sub(self.word(READ).load(SeqCst)) as usize >= self.slots {
            return None;
        }
        let record = RECORDS + 4 * (written as usize % self.slots);
        for (k, v) in [dial, at, n].into_iter().enumerate() {
            self.word(record + k).store(v, SeqCst);
        }
        // Written, then asleep read: the reader says it sleeps, then reads written, so one of the two sees the other.
        self.word(WRITTEN).store(written.wrapping_add(1), SeqCst);
        Some(self.word(ASLEEP).swap(0, SeqCst) == 1)
    }

    fn reset(&self) {
        for i in [WRITTEN, READ, ASLEEP] {
            self.word(i).store(0, SeqCst);
        }
    }

    async fn tell(&self, dial: u32, at: u32, n: u32) -> bool {
        loop {
            if let Some(wake) = self.try_tell(dial, at, n) {
                return wake;
            }
            tokio::time::sleep(std::time::Duration::from_millis(1)).await;
        }
    }
}

/// The shared memory, for the process's life: each page life's sessions come and go, and its places stay until `reset`.
pub struct Ring {
    base: *mut u8,
    size: usize,
    places: Mutex<Places>,
    freed: Notify,
    journal: Option<Journal>,
    /// Bytes of envelopes told whole, and takes that waited for space: the lab's proof of what carried the frames.
    pub written: AtomicU64,
    pub waits: AtomicU64,
}

// SAFETY: `base` is written only inside places `Places` hands out, each to one envelope's reader at a time; a Ring is
// never freed, and the Java side holds its mapping for the process's life (MainActivity.Link).
unsafe impl Send for Ring {}
unsafe impl Sync for Ring {}

impl Ring {
    /// # Safety
    /// `base..base + size` stays mapped and is written by no one else in Rust for the Ring's life.
    pub unsafe fn new(base: *mut u8, size: usize) -> Self {
        Self {
            base,
            size,
            places: Mutex::new(Places::new(size)),
            freed: Notify::new(),
            journal: None,
            written: AtomicU64::new(0),
            waits: AtomicU64::new(0),
        }
    }

    pub fn with_journal(self, journal: Journal) -> Self {
        Self {
            journal: Some(journal),
            ..self
        }
    }

    /// The page told that the envelope at `at` has its first `n` bytes here: a notice, or a record and maybe a wake.
    async fn tell(
        &self,
        dial: u32,
        at: usize,
        n: usize,
        to_page: &mpsc::Sender<ToPage>,
    ) -> Result<()> {
        let notice = match &self.journal {
            None => format!(r#"{{"link":"at","at":{at},"n":{n}}}"#),
            Some(journal) if journal.tell(dial, at as u32, n as u32).await => WAKE.into(),
            Some(_) => return Ok(()),
        };
        to_page.send(ToPage::Text(notice)).await?;
        Ok(())
    }

    async fn take(&self, n: usize, to_page: &mpsc::Sender<ToPage>) -> Result<usize> {
        let mut waited = false;
        loop {
            let freed = self.freed.notified();
            let on_page = {
                let mut places = self.places.lock().unwrap();
                if let Some(at) = places.take(n) {
                    return Ok(at);
                }
                places.waits_on_page()
            };
            if !std::mem::replace(&mut waited, true) {
                self.waits.fetch_add(1, SeqCst);
            }
            if on_page {
                to_page.send(ToPage::Text(FULL.into())).await?;
            }
            freed.await;
        }
    }

    /// For a new page life: every place dropped and the journal emptied, the bytes dropped returned; `None` while a
    /// session still holds the ring, for its readers may still write. Called where no dial can clone it meanwhile.
    pub fn reset(self: &Arc<Self>) -> Option<usize> {
        if Arc::strong_count(self) > 1 {
            return None;
        }
        let dropped =
            std::mem::replace(&mut *self.places.lock().unwrap(), Places::new(self.size)).used;
        if let Some(journal) = &self.journal {
            journal.reset();
        }
        self.freed.notify_waiters();
        Some(dropped)
    }

    pub fn give_back(&self, at: usize) -> bool {
        let back = self.places.lock().unwrap().give_back(at);
        self.freed.notify_waiters();
        back
    }

    fn take_back(&self, at: usize) {
        self.places.lock().unwrap().take_back(at);
        self.freed.notify_waiters();
    }

    /// Wakes the waiters too: the place they wait for may now be the page's.
    fn told_whole(&self, at: usize, n: usize) {
        self.places.lock().unwrap().told_whole(at);
        self.written.fetch_add(n as u64, SeqCst);
        self.freed.notify_waiters();
    }

    fn start_of(&self, at: usize) -> *mut u8 {
        self.base.wrapping_add(at)
    }
}

/// What the shell posts to the page's port, in order.
#[derive(Debug, PartialEq)]
pub enum ToPage {
    /// A FoD message from the server, or the link's own (`open`, `at`, `full`, `close`).
    Text(String),
    /// Media stream bytes: every envelope on the messages link, one too large for the shared memory on the other.
    Bytes(Vec<u8>),
}

pub struct Session {
    /// The page's FoD messages; `None` closes the session.
    control: mpsc::UnboundedSender<Option<String>>,
    pub events: Mutex<mpsc::Receiver<ToPage>>,
}

pub fn runtime() -> &'static tokio::runtime::Runtime {
    static RT: OnceLock<tokio::runtime::Runtime> = OnceLock::new();
    RT.get_or_init(|| {
        tokio::runtime::Builder::new_multi_thread()
            .worker_threads(2)
            .enable_all()
            .build()
            .unwrap()
    })
}

impl Session {
    /// Dials `server` (`https://host:port/`) pinned to `cert`; `query` is the page's dial (`?ask=…`), `ring` the
    /// shared memory, absent for the messages link, `dial` the page's number for it, which its journal records carry.
    pub fn dial(
        server: String,
        cert: &str,
        query: &str,
        ring: Option<Arc<Ring>>,
        dial: u32,
    ) -> Result<Self> {
        let pin = cert_hash(cert)?;
        let opening = opening_ask(query);
        let (to_page, events) = mpsc::channel(256);
        let (control, from_page) = mpsc::unbounded_channel();
        runtime().spawn(async move {
            let ended = run(
                &server,
                pin,
                opening,
                ring,
                dial,
                from_page,
                to_page.clone(),
            )
            .await;
            let (code, reason) = match ended {
                Ok(()) => (1000, "closed".to_string()),
                Err(e) => (1006, format!("{e:#}")),
            };
            let close = format!(
                r#"{{"link":"close","code":{code},"reason":{}}}"#,
                json_string(&reason)
            );
            let _ = to_page.send(ToPage::Text(close)).await;
        });
        Ok(Self {
            control,
            events: Mutex::new(events),
        })
    }

    pub fn send(&self, text: String) {
        stamps::put(stamps::SENT);
        let _ = self.control.send(Some(text));
    }

    /// The link's `close` is the last thing `events` gives, after every reader has stopped.
    pub fn close(&self) {
        let _ = self.control.send(None);
    }
}

async fn run(
    server: &str,
    pin: [u8; 32],
    opening: Option<String>,
    ring: Option<Arc<Ring>>,
    dial: u32,
    mut from_page: mpsc::UnboundedReceiver<Option<String>>,
    to_page: mpsc::Sender<ToPage>,
) -> Result<()> {
    let authority = server.trim_start_matches("https://").trim_end_matches('/');
    let addr = tokio::net::lookup_host(authority)
        .await?
        .next()
        .context("no address for the server")?;
    let socket = native_client::transport::client_socket(addr)?;
    stamps::watch(std::os::fd::AsRawFd::as_raw_fd(&socket));
    let endpoint = native_client::transport::endpoint_on(socket)?;
    let connection = endpoint
        .connect_with(client_config(pin)?, addr, "localhost")?
        .await
        .context("QUIC handshake")?;
    let (mut control, control_rx) = connection.open_bi().await?;
    if let Some(json) = opening {
        control.write_all(&fod_framed(&json)).await?;
    }
    to_page
        .send(ToPage::Text(r#"{"link":"open"}"#.into()))
        .await?;
    let mut readers = JoinSet::new();
    readers.spawn(server_fod(control_rx, to_page.clone()));
    let ended = loop {
        tokio::select! {
            uni = connection.accept_uni() => match uni {
                Ok(mut uni) => {
                    let (ring, to_page) = (ring.clone(), to_page.clone());
                    readers.spawn(async move {
                        while read_envelope(&mut uni, ring.as_deref(), dial, &to_page).await.is_ok() {}
                        Ok(())
                    });
                }
                Err(e) => break Err(e.into()),
            },
            fod = from_page.recv() => match fod.flatten() {
                Some(json) => {
                    stamps::put(stamps::HEARD);
                    if let Err(e) = control.write_all(&fod_framed(&json)).await {
                        break Err(e.into());
                    }
                    stamps::put(stamps::WRITTEN);
                }
                None => break Ok(()),
            },
        }
    };
    connection.close(0u32.into(), b"done");
    // Every reader stopped, so nothing is told after the close: a place not told whole has gone back with its reader.
    readers.shutdown().await;
    ended
}

/// The receive windows are native-client's, which are Chromium's: the same credit as the page's own WebTransport.
fn client_config(pin: [u8; 32]) -> Result<quinn::ClientConfig> {
    let verifier = ServerHashVerification::new([Sha256Digest::new(pin)]);
    let mut tls =
        build_default_tls_config(Arc::new(RootCertStore::empty()), Some(Arc::new(verifier)));
    tls.alpn_protocols = vec![ALPN.to_vec()];
    let windows = Windows::default();
    let mut transport = quinn::TransportConfig::default();
    transport.stream_receive_window(quinn::VarInt::from_u64(windows.stream)?);
    transport.receive_window(quinn::VarInt::from_u64(windows.connection)?);
    let mut config = quinn::ClientConfig::new(Arc::new(
        quinn::crypto::rustls::QuicClientConfig::try_from(tls)?,
    ));
    config.transport_config(Arc::new(transport));
    Ok(config)
}

/// `[4B LE len][JSON]` on the control stream, one text message each.
async fn server_fod(mut rx: quinn::RecvStream, to_page: mpsc::Sender<ToPage>) -> Result<()> {
    loop {
        let mut len = [0u8; 4];
        rx.read_exact(&mut len).await?;
        let len = u32::from_le_bytes(len) as usize;
        fod::check_fod_len(len)?;
        let mut body = vec![0u8; len];
        rx.read_exact(&mut body).await?;
        to_page.send(ToPage::Text(String::from_utf8(body)?)).await?;
    }
}

/// One envelope off `uni`: into a place of the shared memory, told as it lands, or as bytes. Errs at a clean end too.
pub async fn read_envelope<R: tokio::io::AsyncRead + Unpin>(
    uni: &mut R,
    ring: Option<&Ring>,
    dial: u32,
    to_page: &mpsc::Sender<ToPage>,
) -> Result<()> {
    use tokio::io::AsyncReadExt;
    let mut head = [0u8; FRAME_HEAD_LEN];
    uni.read_exact(&mut head).await?;
    stamps::put(stamps::FIRST_BYTE);
    let whole = FRAME_HEAD_LEN + envelope_len(head[..4].try_into()?).map_err(anyhow::Error::msg)?
        - INDEX_LEN;
    let Some(ring) = ring.filter(|r| whole <= r.size) else {
        let mut envelope = head.to_vec();
        envelope.resize(whole, 0);
        uni.read_exact(&mut envelope[FRAME_HEAD_LEN..]).await?;
        stamps::put(stamps::WHOLE);
        to_page.send(ToPage::Bytes(envelope)).await?;
        return Ok(());
    };
    let mut held = Held {
        ring,
        at: ring.take(whole, to_page).await?,
        told_whole: false,
    };
    let at = held.at;
    // SAFETY: the place was just taken for this envelope alone; the page reads it only once told it whole.
    let place = unsafe { std::slice::from_raw_parts_mut(ring.start_of(at), whole) };
    place[..FRAME_HEAD_LEN].copy_from_slice(&head);
    ring.tell(dial, at, FRAME_HEAD_LEN, to_page).await?;
    let (mut have, mut told) = (FRAME_HEAD_LEN, FRAME_HEAD_LEN);
    while have < whole {
        let n = uni.read(&mut place[have..]).await?;
        if n == 0 {
            bail!("the stream ended inside an envelope");
        }
        have += n;
        if have - told >= TOLD_EVERY && have < whole {
            ring.tell(dial, at, have, to_page).await?;
            told = have;
        }
    }
    stamps::put(stamps::WHOLE);
    ring.told_whole(at, whole);
    ring.tell(dial, at, whole, to_page).await?;
    held.told_whole = true;
    Ok(())
}

/// A place taken for one envelope: the app's to give back, dropped or cut, until the page is told it whole.
struct Held<'r> {
    ring: &'r Ring,
    at: usize,
    told_whole: bool,
}

impl Drop for Held<'_> {
    fn drop(&mut self) {
        if !self.told_whole {
            self.ring.take_back(self.at);
        }
    }
}

fn fod_framed(json: &str) -> Vec<u8> {
    let mut framed = (json.len() as u32).to_le_bytes().to_vec();
    framed.extend_from_slice(json.as_bytes());
    framed
}

/// The dial's `ask=` as the FoD message raw QUIC sends in its place, as lab/loopback-relay does.
fn opening_ask(query: &str) -> Option<String> {
    let ask = query
        .trim_start_matches('?')
        .split('&')
        .find_map(|f| f.strip_prefix("ask="))?;
    match ask.split_once(':')? {
        ("frame", n) => Some(format!(
            r#"{{"op":"request_frame","frame":{}}}"#,
            n.parse::<u32>().ok()?
        )),
        ("fill", range) => {
            let (from, to) = range.split_once('-')?;
            let (from, to) = (from.parse::<u32>().ok()?, to.parse::<u32>().ok()?);
            Some(format!(
                r#"{{"op":"stream_frames","from":{from},"to":{to}}}"#
            ))
        }
        _ => None,
    }
}

fn json_string(s: &str) -> String {
    let mut out = String::from("\"");
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use frame_envelope::frame_head;

    /// Places are handed out whole and contiguous, never over a held one, and an older one held keeps the space
    /// behind it from being written again even when newer ones come back.
    #[test]
    fn a_place_is_never_written_while_an_older_one_is_held() {
        let mut p = Places::new(100);
        assert_eq!(took(&mut p, 40), Some(0));
        assert_eq!(took(&mut p, 40), Some(40));
        assert_eq!(
            took(&mut p, 30),
            None,
            "30 more would cross the end into the place at 0"
        );
        assert!(p.give_back(40));
        assert_eq!(
            took(&mut p, 30),
            None,
            "the place at 0 is still held, so nothing is free past it"
        );
        assert!(p.give_back(0));
        assert_eq!(
            took(&mut p, 30),
            Some(0),
            "all back: the next starts at the memory's start"
        );
    }

    /// A place given back twice, or never taken, is refused and frees nothing.
    #[test]
    fn a_place_given_back_twice_frees_nothing() {
        let mut p = Places::new(100);
        assert_eq!(took(&mut p, 60), Some(0));
        assert!(p.give_back(0));
        assert!(!p.give_back(0));
        assert!(!p.give_back(7));
        assert_eq!(took(&mut p, 60), Some(0));
        assert_eq!(took(&mut p, 50), None, "60 held: 50 more do not fit");
    }

    /// A lap: a place that would cross the end starts at 0, the bytes it skipped before the end counted as held.
    #[test]
    fn a_place_that_would_cross_the_end_starts_the_next_lap() {
        let mut p = Places::new(100);
        assert_eq!(took(&mut p, 30), Some(0));
        assert_eq!(took(&mut p, 50), Some(30));
        assert!(p.give_back(0));
        assert_eq!(took(&mut p, 30), Some(0), "20 left before the end: the next lap");
        assert_eq!(took(&mut p, 1), None, "the skipped 20 are held with it");
        assert!(p.give_back(30));
        assert_eq!(took(&mut p, 50), Some(30));
        assert_eq!(took(&mut p, 1), None);
        assert!(p.give_back(0) && p.give_back(30));
        assert_eq!(took(&mut p, 100), Some(0));
    }

    /// The bytes a lap skips count against the free space: a place that fits only without them waits.
    #[test]
    fn a_lap_waits_when_the_skipped_bytes_leave_too_little() {
        let mut p = Places::new(100);
        assert_eq!(took(&mut p, 10), Some(0));
        assert_eq!(took(&mut p, 70), Some(10));
        assert!(p.give_back(0));
        assert_eq!(took(&mut p, 25), None, "0..25 would cross the place held at 10");
    }

    /// A place taken and told whole, so the page may give it back.
    fn took(p: &mut Places, n: usize) -> Option<usize> {
        let at = p.take(n)?;
        p.told_whole(at);
        Some(at)
    }

    /// The page's word is untrusted: a place it gives back before it is told whole, which the app may still be
    /// writing, is refused and stays held; the app's own taking back frees it.
    #[test]
    fn a_place_not_yet_told_whole_is_not_the_pages_to_give_back() {
        let mut p = Places::new(100);
        assert_eq!(p.take(60), Some(0));
        assert!(!p.give_back(0), "refused while the app writes it");
        assert_eq!(p.take(60), None, "still held: nothing written over it");
        assert!(p.take_back(0));
        assert_eq!(took(&mut p, 60), Some(0));
        assert!(p.give_back(0));
    }

    fn ring(size: usize) -> (Vec<u8>, Ring) {
        let mut memory = vec![0u8; size];
        // SAFETY: the Vec outlives the Ring in each test and nothing else writes it.
        let ring = unsafe { Ring::new(memory.as_mut_ptr(), size) };
        (memory, ring)
    }

    fn envelope(index: u32, body: &[u8]) -> Vec<u8> {
        let mut e = frame_head(index, body.len() as u32).to_vec();
        e.extend_from_slice(body);
        e
    }

    fn told(events: &mut mpsc::Receiver<ToPage>) -> Vec<String> {
        let mut out = Vec::new();
        while let Ok(ToPage::Text(t)) = events.try_recv() {
            out.push(t);
        }
        out
    }

    /// An envelope lands whole in its place, told at its head and at its end; the bytes are the envelope's own.
    #[tokio::test]
    async fn an_envelope_lands_whole_in_its_place_told_at_head_and_end() {
        let (memory, ring) = ring(1 << 20);
        let (tx, mut rx) = mpsc::channel(64);
        let body: Vec<u8> = (0..1000u32).map(|i| (i * 7) as u8).collect();
        let wire = envelope(9, &body);
        read_envelope(&mut &wire[..], Some(&ring), 0, &tx)
            .await
            .unwrap();
        assert_eq!(
            told(&mut rx),
            [
                r#"{"link":"at","at":0,"n":8}"#,
                r#"{"link":"at","at":0,"n":1008}"#
            ]
        );
        assert_eq!(&memory[..1008], &wire[..]);
    }

    /// An envelope larger than the memory comes as bytes, whole, and takes no place.
    #[tokio::test]
    async fn an_envelope_larger_than_the_memory_comes_as_bytes() {
        let (_memory, ring) = ring(100);
        let (tx, mut rx) = mpsc::channel(64);
        let wire = envelope(3, &[5u8; 200]);
        read_envelope(&mut &wire[..], Some(&ring), 0, &tx)
            .await
            .unwrap();
        assert_eq!(rx.try_recv().unwrap(), ToPage::Bytes(wire));
        assert_eq!(ring.places.lock().unwrap().used, 0);
    }

    /// An envelope its stream cuts short is taken back by the app: its place is free again.
    #[tokio::test]
    async fn an_envelope_cut_short_is_taken_back_by_the_app() {
        let (_memory, ring) = ring(100);
        let (tx, _rx) = mpsc::channel(64);
        let wire = envelope(3, &[5u8; 50]);
        assert!(read_envelope(&mut &wire[..30], Some(&ring), 0, &tx)
            .await
            .is_err());
        assert_eq!(ring.places.lock().unwrap().used, 0);
    }

    /// A reader waits for space rather than write over a held place, tells the page it waits, and goes on once it is given back.
    #[tokio::test]
    async fn a_reader_waits_for_a_held_place_to_come_back() {
        let (memory, ring) = ring(100);
        let ring = Arc::new(ring);
        let (tx, mut rx) = mpsc::channel(64);
        let first = envelope(1, &[1u8; 52]);
        read_envelope(&mut &first[..], Some(&ring), 0, &tx)
            .await
            .unwrap();
        told(&mut rx);
        let second = envelope(2, &[2u8; 52]);
        let (r, t) = (ring.clone(), tx.clone());
        let late =
            tokio::spawn(async move { read_envelope(&mut &second[..], Some(&r), 0, &t).await });
        tokio::time::sleep(std::time::Duration::from_millis(50)).await;
        assert!(
            !late.is_finished(),
            "the second envelope was written while the first was held"
        );
        assert_eq!(&memory[..60], &first[..]);
        assert_eq!(
            told(&mut rx),
            [FULL],
            "the page is told the writer waits on it"
        );
        assert!(ring.give_back(0));
        late.await.unwrap().unwrap();
        assert_eq!(
            told(&mut rx).last().unwrap(),
            r#"{"link":"at","at":0,"n":60}"#
        );
        assert_eq!(&memory[..60], &envelope(2, &[2u8; 52])[..]);
    }

    /// A writer short of space behind the app's own unfinished envelope tells the page nothing: the page holds none
    /// of it. Once that envelope is told whole the page holds the place, and the waiting writer says so.
    #[tokio::test]
    async fn a_writer_tells_full_only_when_the_page_holds_the_place_it_waits_for() {
        let (_memory, ring) = ring(100);
        let ring = Arc::new(ring);
        let (tx, mut rx) = mpsc::channel(64);
        let unfinished = envelope(1, &[1u8; 52]);
        let (mut server, mut client) = tokio::io::duplex(1024);
        tokio::io::AsyncWriteExt::write_all(&mut server, &unfinished[..20])
            .await
            .unwrap();
        let (r, t) = (ring.clone(), tx.clone());
        let first = tokio::spawn(async move { read_envelope(&mut client, Some(&r), 0, &t).await });
        tokio::time::sleep(std::time::Duration::from_millis(20)).await;
        let second = envelope(2, &[2u8; 52]);
        let (r, t) = (ring.clone(), tx.clone());
        let late =
            tokio::spawn(async move { read_envelope(&mut &second[..], Some(&r), 0, &t).await });
        tokio::time::sleep(std::time::Duration::from_millis(50)).await;
        assert!(
            !told(&mut rx).contains(&FULL.to_string()),
            "the page was told it holds a place the app is still writing"
        );
        tokio::io::AsyncWriteExt::write_all(&mut server, &unfinished[20..])
            .await
            .unwrap();
        first.await.unwrap().unwrap();
        tokio::time::sleep(std::time::Duration::from_millis(50)).await;
        assert!(!late.is_finished());
        assert_eq!(
            told(&mut rx),
            [r#"{"link":"at","at":0,"n":60}"#, FULL],
            "the page, now holding the place, is told the writer waits on it"
        );
        assert!(ring.give_back(0));
        late.await.unwrap().unwrap();
    }

    /// A reset ring takes its whole size again: the places a dead page held unread are not held for the next life.
    #[tokio::test]
    async fn a_reset_ring_takes_its_whole_size_again() {
        let (memory, ring) = ring(100);
        let ring = Arc::new(ring);
        let (tx, mut rx) = mpsc::channel(64);
        read_envelope(&mut &envelope(1, &[1u8; 52])[..], Some(&ring), 0, &tx)
            .await
            .unwrap();
        told(&mut rx);
        assert_eq!(ring.reset(), Some(60));
        let whole = envelope(2, &[2u8; 92]);
        let wait = std::time::Duration::from_secs(1);
        tokio::time::timeout(wait, read_envelope(&mut &whole[..], Some(&ring), 0, &tx))
            .await
            .expect("the dead life's place was still held")
            .unwrap();
        assert_eq!(&memory[..], &whole[..]);
    }

    /// After a page's death the writer's `full` counts only the new life's holds: a place the dead page held, dropped by
    /// the reset, no longer makes the writer tell the next page it holds the memory full.
    #[tokio::test]
    async fn a_reset_ring_tells_full_only_for_the_new_lifes_places() {
        let (_memory, ring) = ring(100);
        let ring = Arc::new(ring);
        let (tx, mut rx) = mpsc::channel(64);
        read_envelope(&mut &envelope(1, &[1u8; 52])[..], Some(&ring), 0, &tx)
            .await
            .unwrap();
        let (r, t) = (ring.clone(), tx.clone());
        let behind_the_dead = tokio::spawn(async move {
            read_envelope(&mut &envelope(2, &[2u8; 52])[..], Some(&r), 0, &t).await
        });
        tokio::time::sleep(std::time::Duration::from_millis(20)).await;
        assert_eq!(told(&mut rx).last().map(String::as_str), Some(FULL));
        behind_the_dead.abort();
        let _ = behind_the_dead.await;
        assert_eq!(ring.reset(), Some(60));

        let unfinished = envelope(3, &[3u8; 52]);
        let (mut server, mut client) = tokio::io::duplex(1024);
        tokio::io::AsyncWriteExt::write_all(&mut server, &unfinished[..20])
            .await
            .unwrap();
        let (r, t) = (ring.clone(), tx.clone());
        let first = tokio::spawn(async move { read_envelope(&mut client, Some(&r), 0, &t).await });
        tokio::time::sleep(std::time::Duration::from_millis(20)).await;
        let (r, t) = (ring.clone(), tx.clone());
        let late = tokio::spawn(async move {
            read_envelope(&mut &envelope(4, &[4u8; 52])[..], Some(&r), 0, &t).await
        });
        tokio::time::sleep(std::time::Duration::from_millis(50)).await;
        assert!(
            !told(&mut rx).contains(&FULL.to_string()),
            "the new page was told it holds the dead page's place"
        );
        tokio::io::AsyncWriteExt::write_all(&mut server, &unfinished[20..])
            .await
            .unwrap();
        first.await.unwrap().unwrap();
        tokio::time::sleep(std::time::Duration::from_millis(50)).await;
        assert!(
            told(&mut rx).contains(&FULL.to_string()),
            "the new page, holding its own place, is told the writer waits on it"
        );
        assert!(ring.give_back(0));
        late.await.unwrap().unwrap();
    }

    /// A ring a session still holds is not reset: its readers may still write the places it would hand out.
    #[test]
    fn a_ring_a_session_holds_is_not_reset() {
        let (_memory, ring) = ring(100);
        let ring = Arc::new(ring);
        assert_eq!(ring.places.lock().unwrap().take(10), Some(0));
        let session = ring.clone();
        assert_eq!(ring.reset(), None);
        drop(session);
        assert_eq!(ring.reset(), Some(10));
    }

    /// A reset empties the journal's header, so the next page, which starts reading at 0, reads from its first record.
    #[tokio::test]
    async fn a_reset_empties_the_journal() {
        let (_memory, ring) = ring(100);
        let (_words, j) = journal(8);
        let ring = Arc::new(ring.with_journal(j));
        let journal = ring.journal.as_ref().unwrap();
        journal.word(ASLEEP).store(1, SeqCst);
        assert!(journal.tell(1, 0, 8).await);
        journal.word(READ).store(1, SeqCst);
        journal.word(ASLEEP).store(1, SeqCst);
        ring.reset().unwrap();
        for i in [WRITTEN, READ, ASLEEP] {
            assert_eq!(journal.word(i).load(SeqCst), 0, "word {i}");
        }
    }

    /// A reader stopped inside an envelope, as a session's close stops it, gives its place back.
    #[tokio::test]
    async fn a_reader_stopped_inside_an_envelope_gives_its_place_back() {
        let (_memory, ring) = ring(100);
        let ring = Arc::new(ring);
        let (tx, _rx) = mpsc::channel(64);
        let (mut server, mut client) = tokio::io::duplex(1024);
        tokio::io::AsyncWriteExt::write_all(&mut server, &envelope(4, &[4u8; 50])[..20])
            .await
            .unwrap();
        let r = ring.clone();
        let reader =
            tokio::spawn(async move { read_envelope(&mut client, Some(&r), 0, &tx).await });
        tokio::time::sleep(std::time::Duration::from_millis(50)).await;
        assert_eq!(
            ring.places.lock().unwrap().used,
            58,
            "the envelope holds its place while it lands"
        );
        reader.abort();
        let _ = reader.await;
        assert_eq!(ring.places.lock().unwrap().used, 0);
        drop(server);
    }

    /// A reader stopped while the page cannot yet be told its envelope is whole gives the place back: the page
    /// never learns of it, so the page could not.
    #[tokio::test]
    async fn a_reader_stopped_before_telling_the_envelope_whole_gives_its_place_back() {
        let (_memory, ring) = ring(100);
        let ring = Arc::new(ring);
        let (tx, _rx) = mpsc::channel(1);
        let wire = envelope(4, &[4u8; 50]);
        let r = ring.clone();
        let reader =
            tokio::spawn(async move { read_envelope(&mut &wire[..], Some(&r), 0, &tx).await });
        tokio::time::sleep(std::time::Duration::from_millis(50)).await;
        assert!(
            !reader.is_finished(),
            "the page's channel is full after the head: the reader waits to tell the envelope whole"
        );
        reader.abort();
        let _ = reader.await;
        assert_eq!(ring.places.lock().unwrap().used, 0);
    }

    fn journal(slots: usize) -> (Vec<u32>, Journal) {
        let mut words = vec![0u32; 4 * (slots + 1)];
        // SAFETY: the Vec outlives the Journal in each test and is read only after the writes.
        let journal = unsafe { Journal::new(words.as_mut_ptr().cast(), words.len() * 4) };
        (words, journal)
    }

    /// A record to a reader awake posts no wake; one to a reader asleep posts one and marks it awake, so the records
    /// after it, until the reader sleeps again, post none.
    #[test]
    fn only_a_reader_asleep_is_woken_and_once() {
        let (_words, j) = journal(8);
        assert_eq!(j.try_tell(1, 0, 8), Some(false), "awake: no wake");
        j.word(ASLEEP).store(1, SeqCst);
        assert_eq!(j.try_tell(1, 0, 100), Some(true), "asleep: a wake");
        assert_eq!(j.word(ASLEEP).load(SeqCst), 0);
        assert_eq!(j.try_tell(1, 100, 8), Some(false), "already woken");
        let record = |k: usize| [0, 1, 2].map(|i| j.word(RECORDS + 4 * k + i).load(SeqCst));
        assert_eq!(
            [record(0), record(1), record(2)],
            [[1, 0, 8], [1, 0, 100], [1, 100, 8]]
        );
        assert_eq!(j.word(WRITTEN).load(SeqCst), 3);
    }

    /// A full journal writes over nothing unread: the writer waits until the reader has read one.
    #[tokio::test]
    async fn a_full_journal_waits_for_the_reader() {
        let (_words, j) = journal(2);
        let j = Arc::new(j);
        assert_eq!(j.try_tell(1, 0, 8), Some(false));
        assert_eq!(j.try_tell(1, 8, 8), Some(false));
        assert_eq!(j.try_tell(1, 16, 8), None, "two unread in two slots");
        let w = j.clone();
        let writer = tokio::spawn(async move { w.tell(1, 16, 8).await });
        tokio::time::sleep(std::time::Duration::from_millis(20)).await;
        assert!(!writer.is_finished());
        j.word(READ).store(1, SeqCst);
        writer.await.unwrap();
        assert_eq!(
            j.word(RECORDS).load(SeqCst),
            1,
            "the third record went in the first slot"
        );
        assert_eq!(j.word(RECORDS + 1).load(SeqCst), 16);
    }

    /// With a journal an envelope's notices are records under its dial, and a reader asleep gets one wake for them.
    #[tokio::test]
    async fn an_envelope_on_the_journal_is_records_and_one_wake() {
        let (_memory, ring) = ring(1 << 20);
        let (_words, j) = journal(8);
        let ring = ring.with_journal(j);
        let journal = ring.journal.as_ref().unwrap();
        journal.word(ASLEEP).store(1, SeqCst);
        let (tx, mut rx) = mpsc::channel(64);
        let wire = envelope(9, &[3u8; 1000]);
        read_envelope(&mut &wire[..], Some(&ring), 7, &tx)
            .await
            .unwrap();
        assert_eq!(told(&mut rx), [WAKE]);
        let record = |k: usize| [0, 1, 2].map(|i| journal.word(RECORDS + 4 * k + i).load(SeqCst));
        assert_eq!([record(0), record(1)], [[7, 0, 8], [7, 0, 1008]]);
    }

    /// A reader stopped after its record finds the page asleep leaves the record written and no wake posted: the
    /// page's read at the dial's `close`, which comes after every reader stopped, is what reads it.
    #[tokio::test]
    async fn a_reader_stopped_before_its_wake_leaves_its_record_for_the_page() {
        let (_memory, ring) = ring(1 << 20);
        let (_words, j) = journal(8);
        let ring = Arc::new(ring.with_journal(j));
        let journal = ring.journal.as_ref().unwrap();
        journal.word(ASLEEP).store(1, SeqCst);
        let (tx, mut rx) = mpsc::channel(1);
        tx.send(ToPage::Text("queued".into())).await.unwrap();
        let wire = envelope(4, &[4u8; 50]);
        let r = ring.clone();
        let reader =
            tokio::spawn(async move { read_envelope(&mut &wire[..], Some(&r), 0, &tx).await });
        tokio::time::sleep(std::time::Duration::from_millis(50)).await;
        reader.abort();
        let _ = reader.await;
        assert_eq!(told(&mut rx), ["queued"], "no wake reached the page");
        assert_eq!(
            journal.word(WRITTEN).load(SeqCst),
            1,
            "the head's record is written"
        );
        assert_eq!(
            journal.word(ASLEEP).load(SeqCst),
            0,
            "the page is taken as woken"
        );
    }

    /// A server that refuses the control stream ends the link with every reader stopped first: the page's channel
    /// has no sender left when `run` returns, and the server is closed with "done", not dropped.
    #[tokio::test]
    async fn a_failed_control_write_stops_every_reader_before_the_link_ends() {
        let _ = wtransport::tls::rustls::crypto::ring::default_provider().install_default();
        let identity = wtransport::Identity::self_signed(["localhost"]).unwrap();
        let pin = *identity.certificate_chain().as_slice()[0].hash().as_ref();
        let mut tls = wtransport::tls::server::build_default_tls_config(identity);
        tls.alpn_protocols = vec![ALPN.to_vec()];
        let crypto = quinn::crypto::rustls::QuicServerConfig::try_from(tls).unwrap();
        let config = quinn::ServerConfig::with_crypto(Arc::new(crypto));
        let endpoint = quinn::Endpoint::server(config, "127.0.0.1:0".parse().unwrap()).unwrap();
        let server = format!("https://{}/", endpoint.local_addr().unwrap());
        let refuser = tokio::spawn(async move {
            let connection = endpoint.accept().await.unwrap().await.unwrap();
            let (_control, mut from_client) = connection.accept_bi().await.unwrap();
            from_client.stop(0u32.into()).unwrap();
            connection.closed().await
        });

        let (from_page, from_page_rx) = mpsc::unbounded_channel();
        let (to_page, mut events) = mpsc::channel(64);
        let opening = Some(r#"{"op":"request_frame","frame":0}"#.to_string());
        let run = run(&server, pin, opening, None, 0, from_page_rx, to_page);
        tokio::pin!(run);
        let ended = loop {
            tokio::select! {
                ended = &mut run => break ended,
                _ = tokio::time::sleep(std::time::Duration::from_millis(10)) => {
                    let _ = from_page.send(Some(r#"{"op":"request_frame","frame":1}"#.into()));
                }
            }
        };

        let left = loop {
            match events.try_recv() {
                Ok(_) => continue,
                Err(e) => break e,
            }
        };
        assert_eq!(
            left,
            mpsc::error::TryRecvError::Disconnected,
            "a reader outlived the link"
        );
        assert!(format!("{:#}", ended.unwrap_err()).contains("stopped"));
        let closed = tokio::time::timeout(std::time::Duration::from_secs(5), refuser)
            .await
            .unwrap()
            .unwrap();
        assert!(
            matches!(&closed, quinn::ConnectionError::ApplicationClosed(c) if &c.reason[..] == b"done"),
            "{closed:?}"
        );
    }

    /// The dial's opening ask becomes the FoD message raw QUIC sends behind its handshake.
    #[test]
    fn the_opening_ask_is_a_fod_message() {
        assert_eq!(
            opening_ask("?ask=fill:0-9").as_deref(),
            Some(r#"{"op":"stream_frames","from":0,"to":9}"#)
        );
        assert_eq!(
            opening_ask("?x=1&ask=frame:4").as_deref(),
            Some(r#"{"op":"request_frame","frame":4}"#)
        );
        assert_eq!(opening_ask(""), None);
    }
}
