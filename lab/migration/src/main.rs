//! One QUIC connection kept across a network change without `Endpoint::rebind`: README.md.
use std::net::{IpAddr, Ipv4Addr, Ipv6Addr, SocketAddr};
use std::sync::atomic::Ordering::Relaxed;
use std::sync::Arc;
use std::time::{Duration, Instant, SystemTime};

mod tcp;

use anyhow::{bail, Context, Result};
use quinn::rustls::pki_types::{CertificateDer, PrivatePkcs8KeyDer};
use quinn::rustls::RootCertStore;
use quinn::{
    ClientConfig, Connection, ConnectionError, ConnectionStats, Endpoint, ReadExactError, RecvStream, ServerConfig,
    TransportConfig, VarInt,
};

// The addresses run.sh gives the two namespaces.
const SERVER: SocketAddr = SocketAddr::new(IpAddr::V4(Ipv4Addr::new(10, 9, 0, 1)), 4433);
const SERVER_V6: SocketAddr = SocketAddr::new(IpAddr::V6(Ipv6Addr::new(0xfd00, 9, 0, 0, 0, 0, 0, 1)), 4433);
const CLIENT_ON_WIFI: Ipv4Addr = Ipv4Addr::new(10, 1, 0, 2);

const EVERY: Duration = Duration::from_millis(10);
const IDLE_TIMEOUT: Duration = Duration::from_secs(3);
// The product's idle limit, past quinn's 3.07 s path validation timer: README.md §The third table.
const LONG_IDLE_TIMEOUT: Duration = Duration::from_secs(30);
const LONG_RUN: Duration = Duration::from_secs(15);
const SLOW_WRITES_EVERY: Duration = Duration::from_secs(1);
const NUMBERS_IN_A_PADDED_WRITE: u32 = 250;
const KEEP_ALIVE: Duration = Duration::from_millis(1500);
// run.sh takes wifi away 2 s after the client connects: the silent server is quiet across it.
const SILENT_SERVER_QUIET: std::ops::Range<Duration> = Duration::from_secs(1)..Duration::from_secs(3);
// A silent client's keep-alive leaves KEEP_ALIVE after the last packet it received: README.md §Timeouts.
const KEEP_ALIVE_LESS_A_MARGIN: Duration = KEEP_ALIVE.saturating_sub(Duration::from_millis(100));
const SENT_AFTER_THE_MOVE: u32 = 100;
const SENT_TO_A_RECEIVER_AFTER_THE_MOVE: u32 = 10;
const NUMBERS_IN_A_FULL_SPEED_WRITE: usize = 4096;
// run.sh restores the link 1 s after the cut; the server then has the time to send across it.
const FINISHED_WITHOUT_A_MOVE_AT: Duration = Duration::from_secs(6);
const SHORT_SILENCE: Duration = Duration::from_millis(100);
const LONG_SILENCE: Duration = Duration::from_millis(500);
const NO_MOVE_BY: Duration = Duration::from_secs(10);
const READ_EVERYTHING: VarInt = VarInt::from_u32(0);
const READ_A_GAP: VarInt = VarInt::from_u32(1);
const NEVER_MOVED: VarInt = VarInt::from_u32(2);

#[derive(Clone, Copy, PartialEq, Debug)]
enum Case {
    Moves,
    Stays,
    Reconnects,
    SilentKeepAlive,
    Silent,
    GapShort,
    GapLong,
    /// The client writes only its 0 and keeps a keep-alive; the gap outlasts it.
    GapReader,
    RouteMoves,
    SameAddress,
    MovesIpv6,
    /// The client writes only its 0; the server writes one number each `Some(spacing)`, or as fast as it can.
    Receives(Option<Duration>),
    /// The client writes one number a second; run.sh drops what the server sends over `lte` for 2 s after the cut.
    LostWrites,
    /// As `LostWrites`, each write 250 numbers (1,000 bytes).
    LostPadded,
    /// The client writes only its 0, keep-alive 1.5 s; the server's first 2 s over `lte` dropped.
    LostKeepAlive,
    /// The client writes only its 0, no keep-alive; the server's first 2 s over `lte` dropped.
    LostOwedAck,
    /// As `LostWrites`, nothing dropped.
    WritesSlowly,
}

impl Case {
    fn parse(name: &str) -> Result<Case> {
        Ok(match name {
            "moves" => Case::Moves,
            "stays" => Case::Stays,
            "reconnects" => Case::Reconnects,
            "silent-keep-alive" => Case::SilentKeepAlive,
            "silent" => Case::Silent,
            "gap-short" => Case::GapShort,
            "gap-long" => Case::GapLong,
            "gap-reader" => Case::GapReader,
            "route-moves" => Case::RouteMoves,
            "same-address" => Case::SameAddress,
            "moves-ipv6" => Case::MovesIpv6,
            "lost-writes" => Case::LostWrites,
            "lost-padded" => Case::LostPadded,
            "lost-keep-alive" => Case::LostKeepAlive,
            "lost-owed-ack" => Case::LostOwedAck,
            "writes-slowly" => Case::WritesSlowly,
            "receives-full" => Case::Receives(None),
            _ => match name.strip_prefix("receives-").map(str::parse) {
                Some(Ok(ms)) => Case::Receives(Some(Duration::from_millis(ms))),
                _ => bail!("no case {name}"),
            },
        })
    }

    fn name(self) -> String {
        match self {
            Case::Receives(Some(spacing)) => format!("Receives{}ms", spacing.as_millis()),
            Case::Receives(None) => "ReceivesFull".into(),
            _ => format!("{self:?}"),
        }
    }

    fn server(self) -> SocketAddr {
        if self == Case::MovesIpv6 { SERVER_V6 } else { SERVER }
    }

    fn client_wildcard(self) -> IpAddr {
        if self == Case::MovesIpv6 { Ipv6Addr::UNSPECIFIED.into() } else { Ipv4Addr::UNSPECIFIED.into() }
    }

    fn server_pauses(self) -> bool {
        matches!(self, Case::SilentKeepAlive | Case::Silent)
    }

    fn client_bound_to_wifi(self) -> bool {
        matches!(self, Case::Stays | Case::Reconnects)
    }

    fn client_silent(self) -> bool {
        matches!(
            self,
            Case::SilentKeepAlive | Case::Silent | Case::GapReader | Case::Receives(_) | Case::LostKeepAlive | Case::LostOwedAck
        )
    }

    fn keeps_alive(self) -> bool {
        matches!(self, Case::SilentKeepAlive | Case::GapReader | Case::LostKeepAlive)
    }

    fn long_idle(self) -> bool {
        matches!(self, Case::LostWrites | Case::LostPadded | Case::LostKeepAlive | Case::LostOwedAck | Case::WritesSlowly)
    }

    fn idle_limit(self) -> Duration {
        if self.long_idle() { LONG_IDLE_TIMEOUT } else { IDLE_TIMEOUT }
    }

    /// The client's spacing between writes, and the numbers in each.
    fn client_writes(self) -> (Duration, u32) {
        match self {
            Case::LostWrites | Case::WritesSlowly => (SLOW_WRITES_EVERY, 1),
            Case::LostPadded => (SLOW_WRITES_EVERY, NUMBERS_IN_A_PADDED_WRITE),
            _ => (EVERY, 1),
        }
    }

    /// When the server finishes its numbers whether or not the client moved; None: 100 (10) after the move.
    fn finishes_at(self) -> Option<Duration> {
        match self {
            Case::SameAddress => Some(FINISHED_WITHOUT_A_MOVE_AT),
            _ if self.long_idle() => Some(LONG_RUN),
            _ => None,
        }
    }

    /// None: a case whose outcome is counted, not asserted.
    fn expected(self) -> Option<Facts> {
        use Ended::*;
        use Silence::*;
        let (handshakes, new_address, quiet_until_the_keep_alive, client_sent_after_the_move, ended, longest_silence) =
            match self {
                Case::LostWrites | Case::LostPadded | Case::WritesSlowly => (1, true, false, true, ClientReadEverything, None),
                Case::LostKeepAlive => (1, true, false, false, ClientReadEverything, None),
                Case::LostOwedAck => (1, true, false, false, TimedOut, None),
                Case::Moves | Case::MovesIpv6 => (1, true, false, true, ClientReadEverything, None),
                Case::Stays => (1, false, false, false, TimedOut, None),
                Case::Reconnects => (2, true, false, true, ClientReadEverything, None),
                Case::SilentKeepAlive => (1, true, true, false, ClientReadEverything, None),
                Case::Silent => (1, false, false, false, TimedOut, None),
                Case::GapShort => (1, true, false, true, ClientReadEverything, Some(Long)),
                Case::GapLong => (1, false, false, false, TimedOut, None),
                Case::GapReader => (1, true, false, false, ClientReadEverything, Some(Long)),
                Case::RouteMoves => (1, true, false, true, ClientReadEverything, Some(Short)),
                Case::SameAddress => (1, false, false, false, ClientReadEverything, Some(Long)),
                Case::Receives(_) => return None,
            };
        Some(Facts {
            handshakes,
            new_address,
            same_port: true,
            quiet_until_the_keep_alive,
            client_sent_after_the_move,
            in_order: true,
            ended,
            longest_silence,
            given_up: self.long_idle().then_some(matches!(self, Case::LostWrites | Case::LostKeepAlive | Case::LostOwedAck)),
        })
    }
}

/// The longest wait between two of a stream's numbers, either way.
#[derive(Clone, Copy, PartialEq, Debug)]
enum Silence {
    Short,
    Between,
    Long,
}

impl Silence {
    fn of(wait: Duration) -> Silence {
        match wait {
            w if w < SHORT_SILENCE => Silence::Short,
            w if w < LONG_SILENCE => Silence::Between,
            _ => Silence::Long,
        }
    }
}

#[derive(PartialEq, Debug)]
enum Ended {
    ClientReadEverything,
    TimedOut,
    Other(String),
}

#[derive(PartialEq, Debug)]
struct Facts {
    handshakes: usize,
    new_address: bool,
    same_port: bool,
    quiet_until_the_keep_alive: bool,
    client_sent_after_the_move: bool,
    in_order: bool,
    ended: Ended,
    longest_silence: Option<Silence>,
    /// quinn logged "path validation failed" at least once: its timer ended unanswered and it went back to the first address.
    given_up: Option<bool>,
}

#[derive(Default)]
struct Numbers {
    next: u32,
    skipped_or_restarted: bool,
    last_at: Option<Instant>,
    longest_wait: Duration,
}

impl Numbers {
    fn take(&mut self, number: u32) {
        self.skipped_or_restarted |= number != self.next;
        self.next = number + 1;
        let now = Instant::now();
        if let Some(last) = self.last_at.replace(now) {
            self.longest_wait = self.longest_wait.max(now - last);
        }
    }
}

struct Seen {
    from: SocketAddr,
    last: SocketAddr,
    moved_after: Option<Duration>,
    moved_at: Option<SystemTime>,
    ended_at: SystemTime,
    last_sent_before_the_move: Duration,
    /// Each change of the client's address at the send tick, from the handshake: true to a new address, false back to the first.
    changes: Vec<(Duration, bool)>,
    stats: ConnectionStats,
    client: Numbers,
    client_after_the_move: u32,
    end: ConnectionError,
}

fn transport(keep_alive: bool, idle: Duration, role: &str) -> Arc<TransportConfig> {
    let mut transport = TransportConfig::default();
    transport.max_idle_timeout(Some(idle.try_into().unwrap()));
    if keep_alive {
        transport.keep_alive_interval(Some(KEEP_ALIVE));
    }
    #[cfg(feature = "qlog")]
    transport.qlog_stream(qlog::stream(role));
    #[cfg(not(feature = "qlog"))]
    let _ = role;
    Arc::new(transport)
}

/// `<role>.qlog`, and `<role>-numbers.txt`: each stream number read, at its time on the qlog file's clock.
#[cfg(feature = "qlog")]
mod qlog {
    use std::io::Write;
    use std::sync::{Mutex, OnceLock};
    use std::time::Instant;

    static START: OnceLock<Instant> = OnceLock::new();
    static NUMBERS: OnceLock<Mutex<std::fs::File>> = OnceLock::new();

    pub fn stream(role: &str) -> Option<quinn::QlogStream> {
        let mut config = quinn::QlogConfig::default();
        config.writer(Box::new(std::fs::File::create(format!("{role}.qlog")).ok()?));
        config.start_time(*START.get_or_init(Instant::now));
        NUMBERS.set(Mutex::new(std::fs::File::create(format!("{role}-numbers.txt")).ok()?)).ok()?;
        config.into_stream()
    }

    pub fn number_read(number: u32) {
        if let (Some(start), Some(file)) = (START.get(), NUMBERS.get()) {
            let _ = writeln!(file.lock().unwrap(), "{:.3} {number}", start.elapsed().as_secs_f64() * 1e3);
        }
    }
}

/// Counts two of quinn-proto's own log lines (0.11.19, `connection/mod.rs`): README.md §The third table.
mod quinn_log {
    use std::sync::atomic::{AtomicU32, Ordering::Relaxed};
    use tracing::field::{Field, Visit};
    use tracing_subscriber::layer::{Context, Layer, SubscriberExt};

    /// `trace!("migration initiated")` in `migrate`: a packet came from a new address.
    pub static MIGRATIONS: AtomicU32 = AtomicU32::new(0);
    /// `debug!("path validation failed")` at `Timer::PathValidation`: quinn went back to the previous path.
    pub static VALIDATIONS_FAILED: AtomicU32 = AtomicU32::new(0);

    struct Count;

    impl<S: tracing::Subscriber> Layer<S> for Count {
        fn enabled(&self, metadata: &tracing::Metadata<'_>, _: Context<'_, S>) -> bool {
            metadata.target() == "quinn_proto::connection"
        }

        fn on_event(&self, event: &tracing::Event<'_>, _: Context<'_, S>) {
            let mut message = Message(String::new());
            event.record(&mut message);
            match message.0.as_str() {
                "migration initiated" => MIGRATIONS.fetch_add(1, Relaxed),
                "path validation failed" => VALIDATIONS_FAILED.fetch_add(1, Relaxed),
                _ => 0,
            };
        }
    }

    struct Message(String);

    impl Visit for Message {
        fn record_debug(&mut self, field: &Field, value: &dyn std::fmt::Debug) {
            if field.name() == "message" {
                self.0 = format!("{value:?}");
            }
        }
    }

    pub fn count() {
        tracing::subscriber::set_global_default(tracing_subscriber::registry().with(Count)).unwrap();
    }
}

#[tokio::main]
async fn main() -> Result<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [role, case] = args.as_slice() else { bail!("usage: migration server|client CASE") };
    if case == "tcp" {
        return match role.as_str() {
            "server" => tcp::server().await,
            "client" => tcp::client().await,
            _ => bail!("usage: migration server|client CASE"),
        };
    }
    let case = Case::parse(case)?;
    match role.as_str() {
        "server" => server(case).await,
        "client" => client(case).await,
        _ => bail!("usage: migration server|client CASE"),
    }
}

async fn server(case: Case) -> Result<()> {
    quinn_log::count();
    let key = rcgen::generate_simple_self_signed(vec![case.server().ip().to_string()])?;
    let cert = key.cert.der().clone();
    let private_key = PrivatePkcs8KeyDer::from(key.key_pair.serialize_der());
    let mut config = ServerConfig::with_single_cert(vec![cert.clone()], private_key.into())?;
    config.transport_config(transport(false, case.idle_limit(), "server"));
    let endpoint = Endpoint::server(config, case.server())?;
    std::fs::write("cert.der", &cert)?;

    let mut seen: Vec<Seen> = Vec::new();
    let mut wait = Duration::from_secs(30);
    while let Ok(Some(incoming)) = tokio::time::timeout(wait, endpoint.accept()).await {
        let first = seen.first().map_or(incoming.remote_address(), |s| s.from);
        seen.push(serve(incoming.await?, first, case).await?);
        wait = Duration::from_secs(2);
    }

    let expected = case.expected();
    let facts = facts(&seen, case, expected.as_ref().is_some_and(|e| e.longest_silence.is_some()))?;
    let counted_only_if_moved = case == Case::LostOwedAck && !facts.new_address;
    let pass = counted_only_if_moved || expected.as_ref().is_none_or(|e| *e == facts);
    let verdict = match (&expected, facts.new_address) {
        _ if counted_only_if_moved => "stayed",
        (Some(_), _) => if pass { "pass" } else { "FAIL" },
        (None, true) => "moved",
        (None, false) => "stayed",
    };
    print!("{:<17} {verdict}", case.name());
    for (i, s) in seen.iter().enumerate() {
        print!(" | connection {}: {} -> {}", i + 1, s.from, s.last);
        if let (Some(after), true) = (s.moved_after, s.last != s.from) {
            print!(" at {:.2} s", after.as_secs_f64());
        }
        print!(", client's 0..{} ({} after the move), {}", s.client.next, s.client_after_the_move, s.end);
    }
    print_against_run_sh(seen.last().context("no connection")?);
    if case.long_idle() {
        print_path_validation(&seen[0]);
    }
    if expected.as_ref().is_some_and(|e| e.longest_silence.is_some()) {
        print!(" | longest silence {:?}", longest_silence(seen.last().context("no connection")?));
    }
    println!();
    if !pass {
        println!("  expected {expected:?}\n  saw      {facts:?}");
        std::process::exit(1);
    }
    Ok(())
}

/// When `run.sh` wrote them: the cut's and the link's return's times, as seconds since the epoch, in files `cut` and `restored`.
fn print_against_run_sh(last: &Seen) {
    let read = |file| std::fs::read_to_string(file).ok()?.trim().parse::<f64>().ok();
    let epoch = |t: SystemTime| t.duration_since(SystemTime::UNIX_EPOCH).unwrap().as_secs_f64();
    for (name, at) in [("cut", read("cut")), ("return", read("restored"))] {
        let Some(at) = at else { continue };
        match (last.moved_at, last.last != last.from) {
            (Some(moved), true) => print!(" | moved {:.0} ms after the {name}", (epoch(moved) - at) * 1e3),
            _ => print!(" | ended {:.0} ms after the {name}", (epoch(last.ended_at) - at) * 1e3),
        }
    }
}

/// Moves seen at the send tick and in quinn's log, quinn's challenges and their answers, and the longest wait between the server's numbers as the client read them.
fn print_path_validation(s: &Seen) {
    let clients = match &s.end {
        ConnectionError::ApplicationClosed(c) => std::str::from_utf8(&c.reason).ok().and_then(|r| r.parse::<u64>().ok()),
        _ => None,
    };
    let changes: Vec<String> =
        s.changes.iter().map(|(at, new)| format!("{} {:.2} s", if *new { "moved" } else { "back" }, at.as_secs_f64())).collect();
    print!(
        " | at the send tick {}; quinn's log: migration initiated {}, path validation failed {}; PATH_CHALLENGE sent {}, PATH_RESPONSE received {}; the client's longest wait {}",
        if changes.is_empty() { "no move".into() } else { changes.join(", ") },
        quinn_log::MIGRATIONS.load(Relaxed),
        quinn_log::VALIDATIONS_FAILED.load(Relaxed),
        s.stats.frame_tx.path_challenge,
        s.stats.frame_rx.path_response,
        clients.map_or("unknown".into(), |us| format!("{} ms", us / 1000)),
    );
}

/// The longest wait between numbers: the server's own reading, and the client's, which it sends as its close reason.
fn longest_silence(last: &Seen) -> Duration {
    let clients = match &last.end {
        ConnectionError::ApplicationClosed(c) => std::str::from_utf8(&c.reason).ok().and_then(|r| r.parse().ok()),
        _ => None,
    };
    last.client.longest_wait.max(Duration::from_micros(clients.unwrap_or(0)))
}

fn facts(seen: &[Seen], case: Case, with_silence: bool) -> Result<Facts> {
    let last = seen.last().context("no connection")?;
    Ok(Facts {
        handshakes: seen.len(),
        new_address: seen.iter().any(|s| s.last != seen[0].from) || quinn_log::MIGRATIONS.load(Relaxed) > 0,
        same_port: seen.iter().all(|s| s.last.port() == s.from.port()),
        quiet_until_the_keep_alive: last
            .moved_after
            .is_some_and(|after| after >= last.last_sent_before_the_move + KEEP_ALIVE_LESS_A_MARGIN),
        client_sent_after_the_move: last.client_after_the_move > 0,
        in_order: seen.iter().all(|s| !s.client.skipped_or_restarted),
        ended: match &last.end {
            ConnectionError::ApplicationClosed(c) if c.error_code == READ_EVERYTHING => Ended::ClientReadEverything,
            ConnectionError::TimedOut => Ended::TimedOut,
            other => Ended::Other(other.to_string()),
        },
        longest_silence: with_silence.then(|| Silence::of(longest_silence(last))),
        given_up: case.long_idle().then_some(quinn_log::VALIDATIONS_FAILED.load(Relaxed) > 0),
    })
}

/// Sends a number each 10 ms (a receiver's spacing) until 100 (10) have left after the client's address differs from
/// `first`, or 10 s pass, or until `Case::finishes_at`.
async fn serve(connection: Connection, first: SocketAddr, case: Case) -> Result<Seen> {
    let from = connection.remote_address();
    let start = Instant::now();
    let (mut send, recv) = connection.accept_bi().await?;
    let reading = tokio::spawn(read_from_client(recv, connection.clone(), first));
    let (every, after_the_move) = match case {
        Case::Receives(spacing) => (spacing.unwrap_or(Duration::ZERO), SENT_TO_A_RECEIVER_AFTER_THE_MOVE),
        _ => (EVERY, SENT_AFTER_THE_MOVE),
    };
    let numbers_a_write = if case == Case::Receives(None) { NUMBERS_IN_A_FULL_SPEED_WRITE } else { 1 };
    let mut ticks = tokio::time::interval(every.max(Duration::from_micros(1)));
    let mut moved_after = None;
    let mut moved_at = None;
    let mut last_sent_before_the_move = Duration::ZERO;
    let mut sent: u32 = 0;
    let mut sent_after_the_move = 0;
    let (mut at, mut changes) = (first, Vec::new());
    loop {
        if !every.is_zero() {
            ticks.tick().await;
        }
        let now_at = connection.remote_address();
        if now_at != at {
            changes.push((start.elapsed(), now_at != first));
            at = now_at;
        }
        if now_at != first && moved_after.is_none() {
            moved_after = Some(start.elapsed());
            moved_at = Some(SystemTime::now());
        }
        match case.finishes_at() {
            Some(end) if start.elapsed() > end => {
                send.finish()?;
                break;
            }
            None if start.elapsed() > NO_MOVE_BY => {
                connection.close(NEVER_MOVED, b"");
                break;
            }
            _ => {}
        }
        if case.server_pauses() && SILENT_SERVER_QUIET.contains(&start.elapsed()) {
            continue;
        }
        if moved_after.is_some() && case.finishes_at().is_none() {
            if sent_after_the_move == after_the_move {
                send.finish()?;
                break;
            }
            sent_after_the_move += 1;
        }
        let bytes: Vec<u8> = (sent..sent + numbers_a_write as u32).flat_map(u32::to_be_bytes).collect();
        if send.write_all(&bytes).await.is_err() {
            break;
        }
        sent += numbers_a_write as u32;
        if moved_after.is_none() {
            last_sent_before_the_move = start.elapsed();
        }
    }
    let end = connection.closed().await;
    let ended_at = SystemTime::now();
    let stats = connection.stats();
    let (client, client_after_the_move) = reading.await?;
    let last = connection.remote_address();
    Ok(Seen {
        from,
        last,
        moved_after,
        moved_at,
        ended_at,
        last_sent_before_the_move,
        changes,
        stats,
        client,
        client_after_the_move,
        end,
    })
}

async fn read_from_client(mut recv: RecvStream, connection: Connection, first: SocketAddr) -> (Numbers, u32) {
    let mut numbers = Numbers::default();
    let mut after_the_move = 0;
    let mut number = [0; 4];
    while recv.read_exact(&mut number).await.is_ok() {
        numbers.take(u32::from_be_bytes(number));
        #[cfg(feature = "qlog")]
        qlog::number_read(u32::from_be_bytes(number));
        if connection.remote_address() != first {
            after_the_move += 1;
        }
    }
    (numbers, after_the_move)
}

async fn client(case: Case) -> Result<()> {
    let mut roots = RootCertStore::empty();
    roots.add(CertificateDer::from(std::fs::read("cert.der")?))?;
    let mut config = ClientConfig::with_root_certificates(Arc::new(roots))?;
    config.transport_config(transport(case.keeps_alive(), case.idle_limit(), "client"));

    let bind = if case.client_bound_to_wifi() { CLIENT_ON_WIFI.into() } else { case.client_wildcard() };
    exchange(bind, &config, case).await?;
    if case == Case::Reconnects {
        exchange(case.client_wildcard(), &config, case).await?;
    }
    Ok(())
}

/// One connection: sends a number each 10 ms (a second, `Case::client_writes`; only 0 when silent), reads the server's to their end, closes with its
/// longest wait between them, in microseconds, as the reason.
async fn exchange(bind: IpAddr, config: &ClientConfig, case: Case) -> Result<()> {
    let mut endpoint = Endpoint::client(SocketAddr::new(bind, 0))?;
    endpoint.set_default_client_config(config.clone());
    let server = case.server();
    let connection = endpoint.connect(server, &server.ip().to_string())?.await?;
    println!("connected from {}", endpoint.local_addr()?);
    let (mut send, mut recv) = connection.open_bi().await?;

    let sending = tokio::spawn(async move {
        let (every, numbers_a_write) = case.client_writes();
        let mut ticks = tokio::time::interval(every);
        for first in (0u32..).step_by(numbers_a_write as usize) {
            let bytes: Vec<u8> = (first..first + numbers_a_write).flat_map(u32::to_be_bytes).collect();
            if send.write_all(&bytes).await.is_err() {
                return;
            }
            if case.client_silent() {
                std::future::pending::<()>().await;
            }
            ticks.tick().await;
        }
    });

    let mut numbers = Numbers::default();
    let mut bytes = vec![0; 4 * NUMBERS_IN_A_FULL_SPEED_WRITE];
    let mut held = 0;
    let read = loop {
        match recv.read(&mut bytes[held..]).await {
            Ok(Some(n)) => {
                held += n;
                let whole = held / 4 * 4;
                bytes[..whole].chunks_exact(4).for_each(|b| numbers.take(u32::from_be_bytes(b.try_into().unwrap())));
                bytes.copy_within(whole..held, 0);
                held -= whole;
            }
            Ok(None) if held == 0 => break Ok(()),
            Ok(None) => break Err(ReadExactError::FinishedEarly(held)),
            Err(e) => break Err(e.into()),
        }
    };
    sending.abort();
    if read.is_ok() {
        let code = if numbers.skipped_or_restarted { READ_A_GAP } else { READ_EVERYTHING };
        connection.close(code, numbers.longest_wait.as_micros().to_string().as_bytes());
        endpoint.wait_idle().await;
    }
    connection.closed().await;
    Ok(())
}
