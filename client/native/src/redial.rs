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

/// The browser's deadlines, `stallMs`, `redialMs`, `tries` and `dialMs`: `docs/ARCHITECTURE.md` §Re-dial and re-issue.
pub const SILENCE: Duration = Duration::from_secs(3);
const REDIAL_EVERY: Duration = Duration::from_secs(1);
const TRIES: u32 = 6;
const DIAL_DEADLINE: Duration = Duration::from_secs(5);
/// The server's idle timeout, quinn's default: `docs/WIRE.md` §How many sessions a server admits.
pub const IDLE: Duration = Duration::from_secs(30);

pub enum Outcome {
    Dial { conn: u32, path: Path, why: &'static str },
    Up { conn: u32 },
    Event(Event),
    DialFailed { conn: u32, error: String },
    /// Every try spent since a frame last arrived: these asks are failed, once.
    GaveUp(Vec<u32>),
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
    failures: u32,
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
            failures: 0,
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
            self.failures = 0;
            self.dial(next, "os");
        }
    }

    /// A new connection on the default network's route; nothing while there is none, until `moved`.
    pub fn redial(&mut self, why: &'static str) {
        if let Ok(path) = route(self.dialer.server, None) {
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
                self.session = Some(session);
                *self.heard.lock().expect("heard") = Instant::now();
                self.unsent = re_asks(&self.owed, self.fill).into();
                let now = Instant::now();
                self.owed.iter_mut().for_each(|(_, at)| *at = now);
                Some(Outcome::Up { conn: self.dials - 1 })
            }
            Woke::Dialled(Err(err)) => {
                self.dialing = None;
                self.failures += 1;
                let failed = Outcome::DialFailed { conn: self.dials - 1, error: format!("{err:#}") };
                if self.failures >= TRIES {
                    self.failures = 0;
                    self.fill = None;
                    self.pending.push_back(Outcome::GaveUp(self.owed.drain(..).map(|(f, _)| f).collect()));
                } else {
                    self.retry_at = Some(Instant::now() + REDIAL_EVERY);
                }
                Some(failed)
            }
            Woke::Session(Some(Ok(event))) => {
                match &event {
                    Event::Frame { index, .. } => {
                        self.owed.retain(|(f, _)| f != index);
                        self.failures = 0;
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
        if let Some(old) = self.session.take() {
            old.close();
        }
        if let Some(dialing) = self.dialing.take() {
            dialing.abort();
        }
        self.retry_at = None;
        self.unsent.clear();
        let conn = self.dials;
        self.dials += 1;
        self.pending.push_back(Outcome::Dial { conn, path, why });
        self.sockets += 1;
        let rebound = bind(path, self.sockets, self.socket_events.clone()).and_then(|s| self.endpoint.rebind_abstract(s));
        if let Err(err) = rebound {
            self.pending.push_back(Outcome::DialFailed { conn, error: format!("bind {path}: {err}") });
            return;
        }
        self.path = path;
        let (dialer, endpoint, deadline) = (self.dialer.clone(), self.endpoint.clone(), dial_deadline(self.failures));
        self.dialing = Some(tokio::spawn(async move {
            tokio::time::timeout(deadline, dialer.open(&endpoint)).await.context("the dial's deadline passed")?
        }));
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

/// A dial's deadline doubles with each failure since a frame last arrived.
fn dial_deadline(failures: u32) -> Duration {
    DIAL_DEADLINE * 2u32.pow(failures.min(TRIES))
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
