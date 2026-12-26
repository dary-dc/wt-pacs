//! The plain reconnect across a network change: on the system's word, a silence while an ask is owed, a failed send or
//! the session's end, the connection is closed, the one endpoint rebound to a socket bound to the new network, and a new
//! connection dialled there off the caller's loop; every ask still owed is asked again on it.
//! `docs/native/design.md` §First version, `docs/native/evidence/first-version.md` §3.

use crate::path::{bind, route, NetId, Path, SocketEvent};
use crate::transport::{Dialer, Event, OnRead, Read, Session, Windows, ALPN};
use anyhow::{Context, Result};
use fod::FodMsg;
use std::collections::VecDeque;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};
use tokio::sync::mpsc::{unbounded_channel, UnboundedReceiver, UnboundedSender};
use tokio::task::JoinHandle;
use wtransport::quinn;

/// The browser's deadlines, `stallMs`, `redialMs` and `dialMs`: `docs/ARCHITECTURE.md` §Re-dial and re-issue.
pub const SILENCE: Duration = Duration::from_secs(3);
const REDIAL_EVERY: Duration = Duration::from_secs(1);
const DIAL_DEADLINE: Duration = Duration::from_secs(5);
const MAX_DIAL_DEADLINE: Duration = Duration::from_secs(120);
/// The server's idle timeout, quinn's default: `docs/WIRE.md` §How many sessions a server admits.
pub const IDLE: Duration = Duration::from_secs(30);

pub enum Outcome {
    Dial { conn: u32, path: Path, why: &'static str },
    Up { conn: u32 },
    Event(Event),
    DialFailed { conn: u32, error: String },
}

pub struct Redial {
    dialer: Arc<Dialer>,
    endpoint: quinn::Endpoint,
    path: Path,
    sockets: u32,
    socket_events: UnboundedSender<SocketEvent>,
    socket_seen: UnboundedReceiver<SocketEvent>,
    dials: u32,
    session: Option<Session>,
    dialing: Option<JoinHandle<Result<Session>>>,
    retry_at: Option<Instant>,
    dialled_at: Instant,
    /// A dial began with asks owed since a frame last arrived: the next re-dial starts `REDIAL_EVERY` after it.
    spaced: bool,
    deadline: Duration,
    /// Each frame asked and not yet whole or refused, in ask order, with when it was last written.
    owed: Vec<(u32, Instant)>,
    fill: Option<(u32, u32)>,
    /// Messages for the current session: one leaves the queue only once written whole.
    unsent: VecDeque<FodMsg>,
    heard: Arc<Mutex<Instant>>,
    silence: Duration,
    pending: VecDeque<Outcome>,
}

enum Woke {
    Dialled(Result<Session>),
    Session(Option<Result<Event>>),
    Socket(SocketEvent),
    Retry,
    Quiet,
}

impl Redial {
    /// The first dial begins at once, on `network` or else the default one; its steps come from `next`.
    pub async fn new(url: &str, cert_sha256: [u8; 32], windows: &Windows, network: Option<NetId>, on_read: Option<OnRead>) -> Result<Self> {
        let heard = Arc::new(Mutex::new(Instant::now()));
        let heard_by = heard.clone();
        let hook: OnRead = Arc::new(move |read: Read| {
            *heard_by.lock().expect("heard") = read.at;
            on_read.iter().for_each(|f| f(read));
        });
        let dialer = Dialer::new(url, cert_sha256, windows, ALPN, tokio::sync::Semaphore::MAX_PERMITS).await?.on_read(hook);
        let path = route(dialer.server, network).context("no route to the server")?;
        let (socket_events, socket_seen) = unbounded_channel();
        let runtime = quinn::default_runtime().context("no async runtime")?;
        let socket = bind(path, 0, socket_events.clone())?;
        let endpoint = quinn::Endpoint::new_with_abstract_socket(quinn::EndpointConfig::default(), None, socket, runtime)?;
        let mut redial = Self {
            dialer: Arc::new(dialer),
            endpoint,
            path,
            sockets: 0,
            socket_events,
            socket_seen,
            dials: 0,
            session: None,
            dialing: None,
            retry_at: None,
            dialled_at: Instant::now(),
            spaced: false,
            deadline: DIAL_DEADLINE,
            owed: Vec::new(),
            fill: None,
            unsent: VecDeque::new(),
            heard,
            silence: SILENCE,
            pending: VecDeque::new(),
        };
        redial.dial(path, "first");
        Ok(redial)
    }

    pub fn silence(mut self, silence: Duration) -> Self {
        self.silence = silence;
        self
    }

    pub fn server(&self) -> std::net::SocketAddr {
        self.dialer.server
    }

    pub fn path(&self) -> Path {
        self.path
    }

    /// Every ask owed is written by `next`, so a caller's `select!` may drop it at any await.
    pub fn ask(&mut self, frame: u32) {
        self.owed.push((frame, Instant::now()));
        self.send(FodMsg::RequestFrame { frame });
    }

    pub fn fill(&mut self, from: u32, to: u32) {
        self.owed.extend((from..=to).map(|f| (f, Instant::now())));
        self.fill = Some((from, to));
        self.send(FodMsg::StreamFrames { from: Some(from), to: Some(to) });
    }

    pub fn owed(&self) -> bool {
        !self.owed.is_empty()
    }

    /// The system's word that the route to the server now leaves from `next`.
    pub fn moved(&mut self, next: Path) {
        if next != self.path {
            self.dial(next, "os");
        }
    }

    /// A new connection on the default network's route; nothing while there is none, until `moved`.
    pub fn redial(&mut self, why: &'static str) {
        let due = self.dialled_at + REDIAL_EVERY;
        if self.spaced && !self.owed.is_empty() && Instant::now() < due {
            self.hang_up();
            self.retry_at = Some(due);
        } else if let Ok(path) = route(self.dialer.server, None) {
            self.dial(path, why);
        }
    }

    /// Back in the foreground after `away` on the boot clock, which counts sleep as quinn's timers do not.
    pub fn returned(&mut self, away: Duration) {
        if stale(away) {
            self.redial("returned");
        }
    }

    pub async fn next(&mut self) -> Outcome {
        loop {
            if let Some(outcome) = self.pending.pop_front() {
                return outcome;
            }
            if let (Some(session), Some(msg)) = (self.session.as_mut(), self.unsent.front()) {
                match session.send(msg).await {
                    Ok(()) => drop(self.unsent.pop_front()),
                    Err(_) => self.redial("write_error"),
                }
                continue;
            }
            let quiet = self.quiet_since().filter(|_| self.session.is_some()).map(|q| q + self.silence);
            let Self { dialing, session, socket_seen, retry_at, .. } = self;
            let woke = tokio::select! {
                dialled = async { dialing.as_mut().expect("guarded").await }, if dialing.is_some() => {
                    Woke::Dialled(dialled.unwrap_or_else(|e| Err(e.into())))
                }
                event = async { session.as_mut().expect("guarded").next().await }, if session.is_some() => Woke::Session(event),
                Some(event) = socket_seen.recv() => Woke::Socket(event),
                _ = sleep_until(*retry_at), if retry_at.is_some() => Woke::Retry,
                _ = sleep_until(quiet), if quiet.is_some() => Woke::Quiet,
            };
            if let Some(outcome) = self.on(woke) {
                return outcome;
            }
        }
    }

    fn on(&mut self, woke: Woke) -> Option<Outcome> {
        match woke {
            Woke::Dialled(Ok(session)) => {
                self.dialing = None;
                self.deadline = DIAL_DEADLINE;
                self.session = Some(session);
                *self.heard.lock().expect("heard") = Instant::now();
                self.unsent = re_asks(&self.owed, self.fill).into();
                let now = Instant::now();
                self.owed.iter_mut().for_each(|(_, at)| *at = now);
                Some(Outcome::Up { conn: self.dials - 1 })
            }
            Woke::Dialled(Err(err)) => {
                self.dialing = None;
                if err.downcast_ref::<tokio::time::error::Elapsed>().is_some() {
                    self.deadline = (2 * self.deadline).min(MAX_DIAL_DEADLINE);
                }
                self.retry_at = Some(self.dialled_at + REDIAL_EVERY);
                Some(Outcome::DialFailed { conn: self.dials - 1, error: format!("{err:#}") })
            }
            Woke::Session(Some(Ok(event))) => {
                match &event {
                    Event::Frame { index, .. } => {
                        self.owed.retain(|(f, _)| f != index);
                        self.spaced = false;
                    }
                    Event::Refused { frame, .. } => {
                        let to = self.fill.filter(|(from, to)| (*from..=*to).contains(frame)).map_or(*frame, |(_, to)| to);
                        self.owed.retain(|(f, _)| !(*frame..=to).contains(f));
                    }
                }
                Some(Outcome::Event(event))
            }
            Woke::Session(Some(Err(_)) | None) => {
                self.session = None;
                if !self.owed.is_empty() {
                    self.redial("closed");
                }
                None
            }
            Woke::Socket(SocketEvent::SendFailed { socket, .. }) if socket == self.sockets => {
                self.redial("send_error");
                None
            }
            Woke::Socket(_) => None,
            Woke::Retry => {
                self.retry_at = None;
                if !self.owed.is_empty() && self.dialing.is_none() {
                    self.redial("retry");
                }
                None
            }
            Woke::Quiet => {
                let quiet = self.quiet_since();
                if quiet.is_some_and(|q| q.elapsed() >= self.silence) {
                    self.redial("silence");
                }
                None
            }
        }
    }

    /// The later of the last media read and the write of the oldest owed ask; `None` while nothing is owed.
    fn quiet_since(&self) -> Option<Instant> {
        let oldest = self.owed.iter().map(|(_, at)| *at).min()?;
        Some(oldest.max(*self.heard.lock().expect("heard")))
    }

    /// Without a session the ask waits for the next one, which is asked every owed frame.
    fn send(&mut self, msg: FodMsg) {
        match self.session {
            Some(_) => self.unsent.push_back(msg),
            None if self.dialing.is_none() && self.retry_at.is_none() => self.redial("ask"),
            None => {}
        }
    }

    /// The old connection is closed before the rebind, so its close leaves from the new socket and frees the server's
    /// place at once (first-version.md §3 rule 4).
    fn dial(&mut self, path: Path, why: &'static str) {
        self.hang_up();
        self.spaced = !self.owed.is_empty();
        self.dialled_at = Instant::now();
        let conn = self.dials;
        self.dials += 1;
        self.pending.push_back(Outcome::Dial { conn, path, why });
        self.sockets += 1;
        let rebound = bind(path, self.sockets, self.socket_events.clone()).and_then(|s| self.endpoint.rebind_abstract(s));
        if let Err(err) = rebound {
            self.pending.push_back(Outcome::DialFailed { conn, error: format!("bind {path}: {err}") });
            self.retry_at = Some(self.dialled_at + REDIAL_EVERY);
            return;
        }
        self.path = path;
        let (dialer, endpoint, deadline) = (self.dialer.clone(), self.endpoint.clone(), self.deadline);
        self.dialing = Some(tokio::spawn(async move {
            tokio::time::timeout(deadline, dialer.open(&endpoint)).await.context("the dial's deadline passed")?
        }));
    }

    fn hang_up(&mut self) {
        if let Some(old) = self.session.take() {
            old.close();
        }
        if let Some(dialing) = self.dialing.take() {
            dialing.abort();
        }
        self.retry_at = None;
        self.unsent.clear();
    }
}

/// What the new connection is asked: a fill's owed frames as one run from the first to the fill's end, every other
/// owed frame by itself.
fn re_asks(owed: &[(u32, Instant)], fill: Option<(u32, u32)>) -> Vec<FodMsg> {
    let in_fill = |f: u32| fill.is_some_and(|(from, to)| (from..=to).contains(&f));
    let mut msgs: Vec<FodMsg> = Vec::new();
    if let (Some((_, to)), Some(first)) = (fill, owed.iter().map(|(f, _)| *f).filter(|f| in_fill(*f)).min()) {
        msgs.push(FodMsg::StreamFrames { from: Some(first), to: Some(to) });
    }
    msgs.extend(owed.iter().filter(|(f, _)| !in_fill(*f)).map(|(frame, _)| FodMsg::RequestFrame { frame: *frame }));
    msgs
}

/// Whether a connection unused for `away` has passed the idle timeout and is gone at the server.
pub fn stale(away: Duration) -> bool {
    away >= IDLE
}

/// `CLOCK_BOOTTIME`, which counts the time the device slept; `Instant` does not on Linux or Android.
pub fn boot_clock() -> Duration {
    // SAFETY: `clock_gettime` only writes the `timespec` it is given, which outlives the call.
    let t = unsafe {
        let mut t: libc::timespec = std::mem::zeroed();
        libc::clock_gettime(libc::CLOCK_BOOTTIME, &mut t);
        t
    };
    Duration::new(t.tv_sec as u64, t.tv_nsec as u32)
}

async fn sleep_until(at: Option<Instant>) {
    match at {
        Some(at) => tokio::time::sleep_until(at.into()).await,
        None => std::future::pending().await,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::transport::tests::{serve, temp_dir, until_up};
    use std::collections::HashSet;
    use std::net::SocketAddr;

    const FIXTURE: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/../../fixtures/us_cine_smoke/us_cine_smoke.sbnd");

    /// A new connection is asked a fill's owed frames as one run from the first owed to the fill's end, and every
    /// other owed frame by itself; nothing owed asks nothing.
    #[test]
    fn the_new_connection_is_asked_what_is_owed() {
        let now = Instant::now();
        let owed = [(7, now), (3, now), (5, now), (40, now)];
        let asked = re_asks(&owed, Some((2, 9)));
        assert_eq!(asked.len(), 2);
        assert!(matches!(asked[0], FodMsg::StreamFrames { from: Some(3), to: Some(9) }), "{:?}", asked[0]);
        assert!(matches!(asked[1], FodMsg::RequestFrame { frame: 40 }), "{:?}", asked[1]);
        assert!(re_asks(&[], Some((2, 9))).is_empty());
        assert_eq!(re_asks(&owed, None).len(), 4);
    }

    /// A connection unused for the idle timeout is gone, one used a moment less is not, and the boot clock moves
    /// on with the monotonic one while the device is awake.
    #[test]
    fn the_return_check_is_the_idle_timeout_on_the_boot_clock() {
        assert!(!stale(IDLE - Duration::from_millis(1)));
        assert!(stale(IDLE));
        let (boot, mono) = (boot_clock(), Instant::now());
        std::thread::sleep(Duration::from_millis(20));
        assert!(boot_clock() - boot >= mono.elapsed() - Duration::from_millis(1));
    }

    /// **What is owed is dialled for until it comes.** Twelve refused dials, each a second after the last began, fail
    /// no ask; the dial that opens is asked the owed frame and the fill's owed run, and every one arrives.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn dials_failing_past_six_keep_the_asks_owed_until_one_opens() {
        let dir = temp_dir("redial-past-six");
        let (url, hash) = serve(&dir, std::path::Path::new(FIXTURE)).await;
        let windows = Windows::default();
        until_up(|| crate::transport::dial(&url, hash, &windows)).await.close();
        let mut redial = Redial::new(&url, hash, &Windows::default(), None, None).await.unwrap();
        redial.ask(0);
        redial.fill(1, 2);
        for _ in 0..12 {
            redial.dialing.take().expect("a dial").abort();
            redial.dialled_at -= REDIAL_EVERY;
            assert!(matches!(redial.on(Woke::Dialled(Err(anyhow::anyhow!("refused")))), Some(Outcome::DialFailed { .. })));
            assert_eq!(redial.retry_at, Some(redial.dialled_at + REDIAL_EVERY), "the next dial starts a second after this one");
            redial.on(Woke::Retry);
            assert_eq!(redial.owed.len(), 3, "an owed ask was dropped");
        }
        let mut whole = Vec::new();
        let answered = tokio::time::timeout(Duration::from_secs(10), async {
            while whole.len() < 3 {
                if let Outcome::Event(Event::Frame { index, .. }) = redial.next().await {
                    whole.push(index);
                }
            }
        });
        answered.await.expect("the owed asks did not arrive");
        std::fs::remove_dir_all(&dir).ok();
        whole.sort();
        assert_eq!(whole, [0, 1, 2]);
        assert!(!redial.owed());
    }

    /// **A re-dial starts a second after the last until a frame arrives**, a session that opens and closes before one
    /// included: its close waits out the second, the system's word does not, and after a frame the close dials at once.
    #[tokio::test]
    async fn a_redial_waits_a_second_after_the_last_until_a_frame() {
        let mut redial = Redial::new("https://127.0.0.1:9/", [0; 32], &Windows::default(), None, None).await.unwrap();
        redial.owed = vec![(4, Instant::now())];
        redial.redial("retry");
        redial.pending.clear();
        redial.on(Woke::Session(None));
        assert!(redial.pending.is_empty() && redial.dialing.is_none(), "a close re-dialled at once");
        assert_eq!(redial.retry_at, Some(redial.dialled_at + REDIAL_EVERY));
        redial.on(Woke::Session(Some(Ok(Event::Frame { index: 9, body: Default::default(), at: Instant::now() }))));
        redial.on(Woke::Session(None));
        assert!(matches!(redial.pending.pop_front(), Some(Outcome::Dial { why: "closed", .. })), "a close after a frame waited");
        redial.pending.clear();
        redial.redial("write_error");
        assert!(redial.pending.is_empty() && redial.retry_at.is_some());
        redial.moved(Path { source: [127, 0, 0, 2].into(), network: None });
        assert!(matches!(redial.pending.pop_front(), Some(Outcome::Dial { why: "os", .. })), "the system's word waited");
    }

    /// A refusal ends a fill's whole range from the refused frame on and nothing else.
    #[tokio::test]
    async fn a_refusal_ends_its_fill() {
        let mut redial = Redial::new("https://127.0.0.1:9/", [0; 32], &Windows::default(), None, None).await.unwrap();
        let now = Instant::now();
        redial.owed = [2, 3, 4, 5, 9].map(|f| (f, now)).to_vec();
        redial.fill = Some((2, 5));
        redial.on(Woke::Session(Some(Ok(Event::Frame { index: 2, body: Default::default(), at: now }))));
        redial.on(Woke::Session(Some(Ok(Event::Refused { frame: 4, reason: String::new() }))));
        assert_eq!(redial.owed.iter().map(|(f, _)| *f).collect::<Vec<_>>(), [3, 9]);
    }

    /// The deadline doubles only when it ends a dial, at most to 120 s, and is 5 s again once a session opens.
    #[tokio::test]
    async fn the_deadline_doubles_on_its_own_expiry_only() {
        let dir = temp_dir("redial-deadline");
        let (url, hash) = serve(&dir, std::path::Path::new(FIXTURE)).await;
        let mut redial = Redial::new(&url, hash, &Windows::default(), None, None).await.unwrap();
        for want in [10, 20, 40, 80, 120, 120] {
            let expired = tokio::time::timeout(Duration::ZERO, std::future::pending::<()>()).await.unwrap_err();
            redial.on(Woke::Dialled(Err::<Session, _>(expired).context("the dial's deadline passed")));
            assert_eq!(redial.deadline, Duration::from_secs(want));
        }
        redial.dialing.take().map(|d| d.abort());
        redial.redial("retry");
        let up = tokio::time::timeout(Duration::from_secs(10), async { while !matches!(redial.next().await, Outcome::Up { .. }) {} });
        up.await.expect("no session");
        std::fs::remove_dir_all(&dir).ok();
        assert_eq!(redial.deadline, DIAL_DEADLINE);
    }

    /// A UDP relay to `server`: each datagram from a client socket forwarded, the first byte of each logged with its
    /// source, and the answers returned to that socket.
    async fn logging_relay(server: SocketAddr) -> (SocketAddr, Arc<Mutex<Vec<(SocketAddr, u8)>>>) {
        let near = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.unwrap());
        let (addr, log) = (near.local_addr().unwrap(), Arc::new(Mutex::new(Vec::new())));
        let logged = log.clone();
        tokio::spawn(async move {
            let mut ups: Vec<(SocketAddr, Arc<tokio::net::UdpSocket>)> = Vec::new();
            let mut buf = vec![0u8; 1 << 16];
            while let Ok((n, from)) = near.recv_from(&mut buf).await {
                logged.lock().unwrap().push((from, buf[0]));
                if !ups.iter().any(|(c, _)| *c == from) {
                    let far = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.unwrap());
                    far.connect(server).await.unwrap();
                    let (down, near) = (far.clone(), near.clone());
                    tokio::spawn(async move {
                        let mut buf = vec![0u8; 1 << 16];
                        while let Ok(n) = down.recv(&mut buf).await {
                            let _ = near.send_to(&buf[..n], from).await;
                        }
                    });
                    ups.push((from, far));
                }
                let far = &ups.iter().find(|(c, _)| *c == from).unwrap().1;
                let _ = far.send(&buf[..n]).await;
            }
        });
        (addr, log)
    }

    /// **The old connection's close leaves from the new socket.** On the system's word the old connection is closed
    /// and the one endpoint rebound before anything more is sent, so its old socket sends nothing once the new one
    /// has; every owed ask is answered on the new connection.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn the_old_connection_closes_from_the_new_socket() {
        let dir = temp_dir("redial-close");
        let (url, hash) = serve(&dir, std::path::Path::new(FIXTURE)).await;
        let server: SocketAddr = url.trim_start_matches("https://").trim_end_matches('/').parse().unwrap();
        let (relay, log) = logging_relay(server).await;
        let relay_url = format!("https://{relay}/");
        let windows = Windows::default();
        until_up(|| crate::transport::dial(&url, hash, &windows)).await.close();
        let mut redial = Redial::new(&relay_url, hash, &Windows::default(), None, None).await.unwrap();
        while !matches!(redial.next().await, Outcome::Up { .. }) {}
        redial.ask(0);
        while !matches!(redial.next().await, Outcome::Event(Event::Frame { index: 0, .. })) {}
        let old = log.lock().unwrap()[0].0;
        let before = log.lock().unwrap().len();
        let old_connection = redial.session.as_ref().unwrap().connection().clone();
        redial.ask(1);
        redial.ask(2);
        redial.moved(Path { source: [127, 0, 0, 2].into(), network: None });
        let mut whole = Vec::new();
        let answered = tokio::time::timeout(Duration::from_secs(20), async {
            while whole.len() < 2 {
                if let Outcome::Event(Event::Frame { index, .. }) = redial.next().await {
                    whole.push(index);
                }
            }
        });
        answered.await.expect("the owed asks were not answered");
        std::fs::remove_dir_all(&dir).ok();
        whole.sort();
        assert_eq!(whole, [1, 2]);
        let log = log.lock().unwrap();
        assert!(log[before..].iter().any(|(from, _)| *from != old), "nothing from a new socket");
        assert!(matches!(old_connection.close_reason(), Some(quinn::ConnectionError::LocallyClosed)));
        let old_sent_late = log[before..].iter().skip_while(|(from, _)| *from == old).any(|(from, _)| *from == old);
        assert!(!old_sent_late, "the old socket sent after the new one: {:?}", &log[before..]);
    }

    /// A relay as `logging_relay`, whose answers to a client socket stop once the test names it in `deaf`.
    async fn muting_relay(server: SocketAddr) -> (SocketAddr, Arc<Mutex<Vec<SocketAddr>>>, Arc<Mutex<HashSet<SocketAddr>>>) {
        let near = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.unwrap());
        let addr = near.local_addr().unwrap();
        let (seen, deaf) = (Arc::new(Mutex::new(Vec::new())), Arc::new(Mutex::new(HashSet::new())));
        let (seen2, deaf2) = (seen.clone(), deaf.clone());
        tokio::spawn(async move {
            let mut ups: Vec<(SocketAddr, Arc<tokio::net::UdpSocket>)> = Vec::new();
            let mut buf = vec![0u8; 1 << 16];
            while let Ok((n, from)) = near.recv_from(&mut buf).await {
                if !ups.iter().any(|(c, _)| *c == from) {
                    seen2.lock().unwrap().push(from);
                    let far = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.unwrap());
                    far.connect(server).await.unwrap();
                    let (down, near, deaf) = (far.clone(), near.clone(), deaf2.clone());
                    tokio::spawn(async move {
                        let mut buf = vec![0u8; 1 << 16];
                        while let Ok(n) = down.recv(&mut buf).await {
                            if !deaf.lock().unwrap().contains(&from) {
                                let _ = near.send_to(&buf[..n], from).await;
                            }
                        }
                    });
                    ups.push((from, far));
                }
                let far = &ups.iter().find(|(c, _)| *c == from).unwrap().1;
                let _ = far.send(&buf[..n]).await;
            }
        });
        (addr, seen, deaf)
    }

    /// **Sessions accepted that then stay silent are re-dialled a second apart, the ask still owed**: past six of them
    /// it is answered on the first session that is not.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn silent_accepted_sessions_keep_the_ask_owed() {
        let dir = temp_dir("redial-silent");
        let (url, hash) = serve(&dir, std::path::Path::new(FIXTURE)).await;
        let server: SocketAddr = url.trim_start_matches("https://").trim_end_matches('/').parse().unwrap();
        let (relay, seen, deaf) = muting_relay(server).await;
        let windows = Windows::default();
        until_up(|| crate::transport::dial(&url, hash, &windows)).await.close();
        let redial = Redial::new(&format!("https://{relay}/"), hash, &Windows::default(), None, None).await.unwrap();
        let mut redial = redial.silence(Duration::from_millis(200));
        let (mut ups, mut redials, mut answered) = (0, Vec::new(), false);
        let run = tokio::time::timeout(Duration::from_secs(20), async {
            while !answered {
                match redial.next().await {
                    Outcome::Up { .. } => {
                        ups += 1;
                        if ups <= 8 {
                            deaf.lock().unwrap().extend(seen.lock().unwrap().iter().copied());
                        }
                        if ups == 1 {
                            redial.ask(0);
                        }
                    }
                    Outcome::Dial { why, .. } if why != "first" => redials.push(Instant::now()),
                    Outcome::Event(Event::Frame { index: 0, .. }) => answered = true,
                    _ => {}
                }
            }
        });
        let finished = run.await;
        std::fs::remove_dir_all(&dir).ok();
        assert!(finished.is_ok(), "the ask was not answered: {ups} accepted sessions, {} re-dials", redials.len());
        assert_eq!(redials.len(), 8);
        let gaps: Vec<_> = redials.windows(2).map(|w| w[1] - w[0]).collect();
        assert!(gaps.iter().all(|g| *g >= REDIAL_EVERY - Duration::from_millis(5)), "re-dials closer than a second: {gaps:?}");
    }

    /// A dial whose bind fails (the new network's address already gone) is tried again a second after it began.
    #[tokio::test]
    async fn a_failed_bind_is_retried() {
        let mut redial = Redial::new("https://127.0.0.1:9/", [0; 32], &Windows::default(), None, None).await.unwrap();
        redial.owed = vec![(4, Instant::now())];
        redial.moved(Path { source: [192, 0, 2, 1].into(), network: None });
        assert!(redial.pending.iter().any(|o| matches!(o, Outcome::DialFailed { error, .. } if error.starts_with("bind"))));
        assert_eq!(redial.retry_at, Some(redial.dialled_at + REDIAL_EVERY));
    }
}
