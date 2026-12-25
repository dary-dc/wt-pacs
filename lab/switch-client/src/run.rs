//! The run: one endpoint, a session on it, and on each change a move of the session, a new one, or nothing.

use crate::path::{bind, first_held, route, still_assigned, unspecified, NetId, Path, SocketEvent};
use crate::rows::{Cpu, Frames, Rows};
use crate::wire::{self, Net, Session};
use crate::{Args, Ask, Mode, Switch, Trigger, When};
use anyhow::{bail, Context, Result};
use fod::FodMsg;
use std::collections::HashSet;
use std::net::SocketAddr;
use std::sync::Arc;
use std::time::{Duration, Instant};
use tokio::sync::mpsc::{unbounded_channel, UnboundedReceiver, UnboundedSender};
use wtransport::quinn;

pub enum Signal {
    Netlink(Instant, &'static str),
    /// One line of `--monitor`'s output: Apple's path monitor reporting an update.
    Monitor(Instant, String),
    /// A change whatever the routes say, so a test can move a session on loopback.
    #[cfg(test)]
    Force(Instant),
    /// A forced change whose old address stays, as when Wi-Fi appears beside mobile data.
    #[cfg(test)]
    Appears(Instant),
    #[cfg(test)]
    Socket(SocketEvent),
}

/// The connection a make-before-break reconnect left, until the answers it owes are whole or it fails.
struct Old {
    session: Session,
    conn: u32,
    owed: Vec<u32>,
}

struct Run<'a> {
    args: &'a Args,
    rows: Rows,
    server: SocketAddr,
    host: String,
    config: quinn::ClientConfig,
    endpoint: quinn::Endpoint,
    path: Path,
    sockets: u32,
    socket_events: UnboundedSender<SocketEvent>,
    net: UnboundedSender<Net>,
    conn: u32,
    session: Session,
    old: Option<Old>,
    frames: Frames,
    started: HashSet<u32>,
    asked: Vec<u32>,
    refused: HashSet<u32>,
    /// The later of the last media read and the write of the oldest owed ask; the silence counts from it.
    quiet_since: Instant,
    udp_rx: u64,
    switches: Vec<Switch>,
    switched: UnboundedSender<(Instant, String)>,
}

pub async fn run(
    args: &Args,
    mut rows: Rows,
    mut signals: UnboundedReceiver<Signal>,
) -> Result<()> {
    let authority = args
        .url
        .strip_prefix("https://")
        .context("the URL is not https://")?
        .trim_end_matches('/');
    let server = tokio::net::lookup_host(authority)
        .await?
        .next()
        .context("no address for the URL")?;
    let host = authority
        .rsplit_once(':')
        .map_or(authority, |(h, _)| h)
        .trim_matches(['[', ']'])
        .to_string();
    let config = wire::client_config(cert_hash(&args.cert_sha256)?, args.zero_rtt)?;
    let path = route_now(args, server, args.network).context("no route to the server")?;
    let (cpu_rows, mut cpu) = unbounded_channel();
    tokio::spawn(cpu_each_second(rows.start, cpu_rows));
    let bound = if args.mode == Mode::None {
        Path {
            source: unspecified(server),
            network: None,
        }
    } else {
        path
    };
    let (socket_events, mut sockets) = unbounded_channel();
    let (net, mut events) = unbounded_channel();
    let runtime = quinn::default_runtime().context("no async runtime")?;
    let endpoint = quinn::Endpoint::new_with_abstract_socket(
        quinn::EndpointConfig::default(),
        None,
        bind(bound, 0, socket_events.clone())?,
        runtime,
    )?;
    let bound = Path {
        source: endpoint.local_addr()?.ip(),
        ..bound
    };
    rows.row(
        Instant::now(),
        "dial",
        None,
        None,
        &format!("conn=0 socket=0 src={path} bound={bound}"),
    );
    let (switched, mut exits) = unbounded_channel();
    let session = wire::open(
        endpoint.connect_with(config.clone(), server, &host)?,
        false,
        0,
        net.clone(),
    )
    .await?;
    let mut run = Run {
        args,
        rows,
        server,
        host,
        config,
        endpoint,
        path,
        sockets: 0,
        socket_events,
        net,
        conn: 0,
        session,
        old: None,
        frames: Frames::default(),
        started: HashSet::new(),
        asked: Vec::new(),
        refused: HashSet::new(),
        quiet_since: Instant::now(),
        udp_rx: 0,
        switches: args.switch.clone(),
        switched,
    };
    let (first, last) = args.frames;
    if args.ask == Ask::Fill {
        run.asked = (first..=last).collect();
        run.send(FodMsg::StreamFrames {
            from: first,
            to: last,
        })
        .await;
    }
    let mut pace = tokio::time::interval(Duration::from_millis(args.pace_ms));
    pace.set_missed_tick_behavior(tokio::time::MissedTickBehavior::Skip);
    let mut tick = tokio::time::interval(Duration::from_millis(10));
    let deadline = tokio::time::sleep(Duration::from_secs(args.timeout_s));
    tokio::pin!(deadline);
    loop {
        tokio::select! {
            Some(event) = events.recv() => run.on_net(event).await,
            Some(event) = sockets.recv() => run.on_socket(event).await,
            Some(signal) = signals.recv() => run.on_signal(signal).await,
            _ = pace.tick(), if args.ask == Ask::Pace && run.asked.len() <= (last - first) as usize => {
                if !run.owed() {
                    run.quiet_since = Instant::now();
                }
                let frame = first + run.asked.len() as u32;
                run.asked.push(frame);
                run.send(FodMsg::RequestFrame { frame }).await;
            }
            Some((at, note)) = exits.recv() => run.rows.row(at, "switch_exit", None, None, &note),
            Some((at, used)) = cpu.recv() => run.rows.row(at, "cpu", None, None, &format!("us={}", used.as_micros())),
            _ = tick.tick() => {
                let since = run.rows.start.elapsed();
                run.fire(|when| matches!(when, When::At(at) if *at <= since));
                let silent = run.quiet_since.elapsed() > Duration::from_millis(args.silence_ms);
                if args.trigger == Trigger::Stall && run.owed() && silent {
                    run.change(Instant::now(), "silence", false).await;
                }
            }
            _ = &mut deadline => {
                run.end("timeout");
                bail!("timed out after {} s", args.timeout_s);
            }
        }
        if run.asked.len() == (last - first + 1) as usize && !run.owed() {
            run.end("done");
            return Ok(());
        }
    }
}

impl Run<'_> {
    fn owed_frames(&self) -> impl Iterator<Item = u32> + '_ {
        self.asked
            .iter()
            .copied()
            .filter(|f| !self.frames.has(*f) && !self.refused.contains(f))
    }

    fn owed(&self) -> bool {
        self.owed_frames().next().is_some()
    }

    async fn send(&mut self, msg: FodMsg) {
        let (event, frame) = match msg {
            FodMsg::RequestFrame { frame } => ("ask", Some(frame)),
            FodMsg::StreamFrames { from, .. } => ("fill", Some(from)),
            _ => ("send", None),
        };
        self.rows.row(
            Instant::now(),
            event,
            frame,
            None,
            &format!("conn={}", self.conn),
        );
        if let Err(err) = self.session.send(&msg).await {
            self.rows.row(
                Instant::now(),
                "write_error",
                frame,
                None,
                &format!("{err:#}"),
            );
            if self.args.trigger == Trigger::Stall {
                Box::pin(self.change(Instant::now(), "write_error", false)).await;
            }
        }
    }

    async fn on_net(&mut self, event: Net) {
        match event {
            Net::Read { at } => self.quiet_since = self.quiet_since.max(at),
            Net::Handshake { conn, at, note } => {
                self.rows
                    .row(at, "handshake", None, None, &format!("conn={conn} {note}"))
            }
            Net::FirstByte { frame, at } => {
                self.started.insert(frame);
                self.rows.row(at, "first_byte", Some(frame), None, "");
                self.fire(|when| *when == When::FirstByte(frame));
            }
            Net::Whole { frame, bytes, at } => {
                let event = if self.frames.whole(frame, bytes) {
                    "again"
                } else {
                    "last_byte"
                };
                self.rows.row(at, event, Some(frame), Some(bytes), "");
            }
            Net::Broken {
                conn,
                frame,
                bytes,
                at,
                why,
            } => {
                if let Some(frame) = frame {
                    self.frames.broken(frame, bytes);
                }
                self.rows.row(
                    at,
                    "broken",
                    frame,
                    Some(bytes),
                    &format!("conn={conn} {why}"),
                );
            }
            Net::Refused { frame, reason, at } => {
                let to = if self.args.ask == Ask::Fill {
                    self.args.frames.1
                } else {
                    frame
                };
                self.refused.extend(frame..=to);
                self.rows.row(at, "refused", Some(frame), None, &reason);
            }
            Net::Closed { conn, at, why } => {
                self.rows
                    .row(at, "closed", None, None, &format!("conn={conn} {why}"));
                if self.old.as_ref().is_some_and(|old| old.conn == conn) {
                    self.retire_old().await;
                }
                if conn == self.conn && self.args.trigger == Trigger::Stall {
                    self.change(at, "closed", false).await;
                }
            }
        }
        self.close_old_once_paid().await;
    }

    async fn close_old_once_paid(&mut self) {
        let paid = |old: &Old| {
            old.owed
                .iter()
                .all(|f| self.frames.has(*f) || self.refused.contains(f))
        };
        if self.old.as_ref().is_some_and(paid) {
            self.retire_old().await;
        }
    }

    /// Closes the old connection, if any, and asks on the current one what it still owed.
    async fn retire_old(&mut self) {
        let Some(old) = self.old.take() else { return };
        self.rows.row(
            Instant::now(),
            "close",
            None,
            None,
            &format!("conn={}", old.conn),
        );
        old.session.connection.close(0u32.into(), b"moved");
        self.udp_rx += old.session.connection.stats().udp_rx.bytes;
        let paid = |f: &u32| self.frames.has(*f) || self.refused.contains(f);
        let owed: Vec<u32> = old.owed.into_iter().filter(|f| !paid(f)).collect();
        for frame in owed {
            self.send(FodMsg::RequestFrame { frame }).await;
        }
    }

    async fn on_socket(&mut self, event: SocketEvent) {
        match event {
            SocketEvent::Answered { socket, at } => {
                self.rows
                    .row(at, "answered", None, None, &format!("socket={socket}"))
            }
            SocketEvent::SendFailed { socket, at, err } => {
                self.rows.row(
                    at,
                    "send_error",
                    None,
                    None,
                    &format!("socket={socket} {err}"),
                );
                if socket == self.sockets && self.args.trigger == Trigger::Stall {
                    self.change(at, "send_error", false).await;
                }
            }
        }
    }

    async fn on_signal(&mut self, signal: Signal) {
        match signal {
            Signal::Netlink(at, kind) => {
                self.rows.row(at, "netlink", None, None, kind);
                self.on_os_word(at).await;
            }
            Signal::Monitor(at, line) => {
                self.rows.row(at, "monitor", None, None, &line);
                self.on_os_word(at).await;
            }
            #[cfg(test)]
            Signal::Force(at) => self.change(at, "forced", false).await,
            #[cfg(test)]
            Signal::Appears(at) => self.change(at, "appears", true).await,
            #[cfg(test)]
            Signal::Socket(event) => self.on_socket(event).await,
        }
    }

    async fn on_os_word(&mut self, at: Instant) {
        if self.args.trigger == Trigger::Os
            && self.next().is_ok_and(|p| p.source != self.path.source)
        {
            self.change(at, "os", still_assigned(self.path.source))
                .await;
        }
    }

    fn next(&self) -> std::io::Result<Path> {
        destination(|n| route_now(self.args, self.server, n), self.args.standby)
    }

    async fn change(&mut self, at: Instant, why: &str, old_stays: bool) {
        self.move_or_redial(at, why, old_stays).await;
        self.quiet_since = Instant::now();
    }

    /// Each switch `due` says is due, run once by `sh -c`; its exit comes back as a `switch_exit` row.
    fn fire(&mut self, due: impl Fn(&When) -> bool) {
        let (now, later): (Vec<Switch>, _) = std::mem::take(&mut self.switches)
            .into_iter()
            .partition(|s| due(&s.when));
        self.switches = later;
        for switch in now {
            let frame = match switch.when {
                When::FirstByte(frame) => Some(frame),
                When::At(_) => None,
            };
            self.rows
                .row(Instant::now(), "switch", frame, None, &switch.command);
            let exited = self.switched.clone();
            let mut command = tokio::process::Command::new("sh");
            command
                .arg("-c")
                .arg(&switch.command)
                .stdin(std::process::Stdio::null());
            tokio::spawn(async move {
                let note = match command.output().await {
                    Ok(out) => format!(
                        "{} {}{}",
                        out.status,
                        String::from_utf8_lossy(&out.stdout),
                        String::from_utf8_lossy(&out.stderr)
                    ),
                    Err(err) => err.to_string(),
                };
                let _ = exited.send((
                    Instant::now(),
                    note.split_whitespace().collect::<Vec<_>>().join(" "),
                ));
            });
        }
    }

    /// `self.path` moves only once the session is on the new socket, so a failed dial is retried on the next
    /// message.
    async fn move_or_redial(&mut self, at: Instant, why: &str, old_stays: bool) {
        let next = match self.next() {
            Ok(next) => next,
            Err(err) => {
                return self
                    .rows
                    .row(at, "change", None, None, &format!("{why} no route: {err}"))
            }
        };
        self.rows.row(
            at,
            "change",
            None,
            None,
            &format!("{why} src={}->{next}", self.path),
        );
        if self.args.mode == Mode::None {
            self.path = next;
            return;
        }
        self.sockets += 1;
        let socket = match bind(next, self.sockets, self.socket_events.clone()) {
            Ok(socket) => socket,
            Err(err) => {
                return self.rows.row(
                    Instant::now(),
                    "error",
                    None,
                    None,
                    &format!("bind {next}: {err}"),
                )
            }
        };
        self.retire_old().await;
        if self.args.mode == Mode::Reconnect && old_stays {
            return self.make_before_break(next, socket).await;
        }
        if self.args.mode == Mode::Reconnect {
            self.session.connection.close(0u32.into(), b"moved");
        }
        let started = Instant::now();
        if let Err(err) = self.endpoint.rebind_abstract(socket) {
            return self
                .rows
                .row(started, "error", None, None, &format!("rebind: {err}"));
        }
        if self.args.mode == Mode::Migrate {
            self.path = next;
            return self.rows.row(
                started,
                "move",
                None,
                None,
                &format!("socket={}", self.sockets),
            );
        }
        if let Some(old) = self.redial(started).await {
            self.udp_rx += old.connection.stats().udp_rx.bytes;
            let owed: Vec<u32> = self.owed_frames().collect();
            self.ask_again(owed).await;
            self.path = next;
        }
    }

    /// The new connection dials from its own endpoint, so the old one stays on the old socket: it keeps what it
    /// owes now (a pace's asks, a fill's frames begun), and every other owed frame is asked on the new one.
    async fn make_before_break(&mut self, next: Path, socket: Arc<dyn quinn::AsyncUdpSocket>) {
        let started = Instant::now();
        let runtime = quinn::default_runtime().expect("the run's runtime");
        let config = quinn::EndpointConfig::default();
        let endpoint =
            match quinn::Endpoint::new_with_abstract_socket(config, None, socket, runtime) {
                Ok(endpoint) => endpoint,
                Err(err) => {
                    return self
                        .rows
                        .row(started, "error", None, None, &format!("endpoint: {err}"))
                }
            };
        let old_endpoint = std::mem::replace(&mut self.endpoint, endpoint);
        let Some(session) = self.redial(started).await else {
            self.endpoint = old_endpoint;
            return;
        };
        self.path = next;
        let kept: Vec<u32> = match self.args.ask {
            Ask::Pace => self.owed_frames().collect(),
            Ask::Fill => self
                .owed_frames()
                .filter(|f| self.started.contains(f))
                .collect(),
        };
        let note = format!("conn={} frames={kept:?}", self.conn - 1);
        self.rows.row(Instant::now(), "keep", None, None, &note);
        let rest: Vec<u32> = self.owed_frames().filter(|f| !kept.contains(f)).collect();
        self.old = Some(Old {
            session,
            conn: self.conn - 1,
            owed: kept,
        });
        self.ask_again(rest).await;
        self.close_old_once_paid().await;
    }

    /// The old session once the new one is open; `None`, with an error row, when the dial fails.
    async fn redial(&mut self, started: Instant) -> Option<Session> {
        self.conn += 1;
        self.rows.row(
            started,
            "dial",
            None,
            None,
            &format!("conn={} socket={}", self.conn, self.sockets),
        );
        let opened = match self
            .endpoint
            .connect_with(self.config.clone(), self.server, &self.host)
        {
            Ok(connecting) => {
                wire::open(connecting, self.args.zero_rtt, self.conn, self.net.clone()).await
            }
            Err(err) => Err(err.into()),
        };
        match opened {
            Ok(session) => Some(std::mem::replace(&mut self.session, session)),
            Err(err) => {
                self.rows.row(
                    Instant::now(),
                    "error",
                    None,
                    None,
                    &format!("dial: {err:#}"),
                );
                None
            }
        }
    }

    /// Asks `frames` on the current session: a fill from the first to the range's end, a pace one by one.
    async fn ask_again(&mut self, frames: Vec<u32>) {
        match (self.args.ask, frames.first()) {
            (_, None) => {}
            (Ask::Fill, Some(&from)) => {
                self.send(FodMsg::StreamFrames {
                    from,
                    to: self.args.frames.1,
                })
                .await
            }
            (Ask::Pace, _) => {
                for frame in frames {
                    self.send(FodMsg::RequestFrame { frame }).await;
                }
            }
        }
    }

    fn end(&mut self, why: &str) {
        let udp_rx = self.udp_rx + self.session.connection.stats().udp_rx.bytes;
        let note = format!(
            "{why} twice={} udp_rx={udp_rx} conns={}",
            self.frames.twice,
            self.conn + 1
        );
        self.rows.row(Instant::now(), "end", None, None, &note);
    }
}

fn cert_hash(hex: &str) -> Result<[u8; 32]> {
    let bytes = (0..32).map(|i| {
        hex.get(2 * i..2 * i + 2)
            .and_then(|b| u8::from_str_radix(b, 16).ok())
    });
    bytes
        .collect::<Option<Vec<u8>>>()
        .and_then(|h| h.try_into().ok())
        .context("--cert-sha256 is not 64 hex digits")
}

/// From `start`'s first second on, the CPU time used since the last reading, read apart from the run so that a
/// dial or a redial does not hold it back.
async fn cpu_each_second(start: Instant, out: UnboundedSender<(Instant, Duration)>) {
    let second = Duration::from_secs(1);
    let mut tick = tokio::time::interval_at((start + second).into(), second);
    let mut cpu = Cpu::default();
    loop {
        tick.tick().await;
        if out.send((Instant::now(), cpu.since_last())).is_err() {
            return;
        }
    }
}

/// Where a change moves to: the default path, or while that has no route, the standby network's.
fn route_now(args: &Args, server: SocketAddr, network: Option<NetId>) -> std::io::Result<Path> {
    if args.sources.is_empty() {
        route(server, network)
    } else {
        first_held(&args.sources)
    }
}

fn destination(
    route: impl Fn(Option<NetId>) -> std::io::Result<Path>,
    standby: Option<NetId>,
) -> std::io::Result<Path> {
    match (route(None), standby) {
        (Err(_), Some(standby)) => route(Some(standby)),
        (default, _) => default,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use clap::Parser;
    use std::sync::atomic::{AtomicBool, AtomicU32, Ordering};
    use std::sync::Mutex;

    #[derive(Parser)]
    struct Server {
        #[command(flatten)]
        serve: series_server::ServeConfig,
    }

    /// A loopback server with `--raw-quic` on a series of `count` frames of `len` bytes; its address and pin.
    async fn serve(count: u32, len: usize) -> (SocketAddr, String) {
        let _ = wtransport::tls::rustls::crypto::ring::default_provider().install_default();
        static RUNS: AtomicU32 = AtomicU32::new(0);
        let run = RUNS.fetch_add(1, Ordering::Relaxed);
        let dir = std::env::temp_dir().join(format!("switch-client-{}-{run}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let frames: Vec<Vec<u8>> = (0..count).map(|i| vec![i as u8; len]).collect();
        let refs: Vec<&[u8]> = frames.iter().map(|f| &f[..]).collect();
        let series = dir.join("s.sbnd");
        series_bundle::write_bundle(
            &series,
            format!("{{\"frameCount\":{count}}}").as_bytes(),
            &refs,
        )
        .unwrap();
        let identity = wtransport::Identity::self_signed(["localhost", "127.0.0.1"]).unwrap();
        let (cert, key) = (dir.join("cert.pem"), dir.join("key.pem"));
        identity
            .certificate_chain()
            .store_pemfile(&cert)
            .await
            .unwrap();
        identity
            .private_key()
            .store_secret_pemfile(&key)
            .await
            .unwrap();
        let port = std::net::UdpSocket::bind("127.0.0.1:0")
            .and_then(|s| s.local_addr())
            .unwrap()
            .port();
        let [cert, key, series] = [cert, key, series].map(|p| p.display().to_string());
        let port_arg = port.to_string();
        let args = [
            "s",
            "--series",
            &series,
            "--port",
            &port_arg,
            "--bind",
            "127.0.0.1",
            "--raw-quic",
            "--cert-pem",
            &cert,
        ];
        let config = Server::parse_from([&args[..], &["--key-pem", &key]].concat()).serve;
        tokio::spawn(series_server::run_server(config, std::future::pending()));
        let hash = identity.certificate_chain().as_slice()[0].hash();
        let hex: String = hash.as_ref().iter().map(|b| format!("{b:02x}")).collect();
        (([127, 0, 0, 1], port).into(), hex)
    }

    /// A UDP relay to `server` that drops every datagram either way while `dark` is set and, if `slow`, waits 1 ms
    /// after each datagram toward the client (about 1 MB/s); the address to dial.
    async fn relay(server: SocketAddr, dark: Arc<AtomicBool>, slow: bool) -> SocketAddr {
        let near = tokio::net::UdpSocket::bind("127.0.0.1:0").await.unwrap();
        let far = tokio::net::UdpSocket::bind("127.0.0.1:0").await.unwrap();
        far.connect(server).await.unwrap();
        let addr = near.local_addr().unwrap();
        tokio::spawn(async move {
            let (mut up, mut down) = (vec![0u8; 1 << 16], vec![0u8; 1 << 16]);
            let mut client = None;
            loop {
                tokio::select! {
                    Ok((n, from)) = near.recv_from(&mut up) => {
                        client = Some(from);
                        if !dark.load(Ordering::Relaxed) {
                            let _ = far.send(&up[..n]).await;
                        }
                    }
                    Ok(n) = far.recv(&mut down) => {
                        if let (Some(to), false) = (client, dark.load(Ordering::Relaxed)) {
                            let _ = near.send_to(&down[..n], to).await;
                        }
                        if slow {
                            tokio::time::sleep(Duration::from_millis(1)).await;
                        }
                    }
                }
            }
        });
        addr
    }

    #[derive(Clone, Default)]
    struct Shared(Arc<Mutex<Vec<u8>>>);

    impl std::io::Write for Shared {
        fn write(&mut self, buf: &[u8]) -> std::io::Result<usize> {
            self.0.lock().unwrap().write(buf)
        }
        fn flush(&mut self) -> std::io::Result<()> {
            Ok(())
        }
    }

    /// What a test does once the first frame is whole.
    enum Then {
        Nothing,
        Force,
        Appears,
        Netlink,
        Monitor,
        Dark(Duration),
        Slow,
        Socket(Vec<SocketEvent>),
    }

    struct Row {
        t: u128,
        event: String,
        frame: Option<u32>,
        note: String,
    }

    /// The client run with `flags` against a loopback server of `count` frames of `len` bytes, doing `then` once
    /// the first frame is whole; the rows in the order written. The run must end `Ok` within 20 s.
    async fn rows_of(count: u32, len: usize, flags: &[&str], then: Then) -> Vec<Row> {
        let (server, cert_sha256) = serve(count, len).await;
        let dark = Arc::new(AtomicBool::new(false));
        let dialled = match then {
            Then::Dark(_) => relay(server, dark.clone(), false).await,
            Then::Slow => relay(server, dark.clone(), true).await,
            _ => server,
        };
        let url = format!("https://{dialled}/");
        let line = [
            "s",
            "--url",
            &url,
            "--cert-sha256",
            &cert_sha256,
            "--timeout-s",
            "20",
        ];
        let args = crate::Args::parse_from([&line[..], flags].concat());
        let out = Shared::default();
        let (signals, watch) = unbounded_channel();
        let seen = out.clone();
        tokio::spawn(async move {
            while !String::from_utf8_lossy(&seen.0.lock().unwrap()).contains("\tlast_byte\t") {
                tokio::time::sleep(Duration::from_millis(1)).await;
            }
            match then {
                Then::Nothing | Then::Slow => {}
                Then::Socket(events) => {
                    signals.send(Signal::Force(Instant::now())).unwrap();
                    for event in events {
                        signals.send(Signal::Socket(event)).unwrap();
                    }
                }
                Then::Force => signals.send(Signal::Force(Instant::now())).unwrap(),
                Then::Appears => signals.send(Signal::Appears(Instant::now())).unwrap(),
                Then::Netlink => signals
                    .send(Signal::Netlink(Instant::now(), "addr"))
                    .unwrap(),
                Then::Monitor => signals
                    .send(Signal::Monitor(Instant::now(), "satisfied lo0".into()))
                    .unwrap(),
                Then::Dark(d) => {
                    dark.store(true, Ordering::Relaxed);
                    tokio::time::sleep(d).await;
                    dark.store(false, Ordering::Relaxed);
                }
            }
            std::future::pending::<()>().await
        });
        run(
            &args,
            Rows::new(Instant::now(), Box::new(out.clone())),
            watch,
        )
        .await
        .expect("run");
        let text = String::from_utf8(out.0.lock().unwrap().clone()).unwrap();
        let cells = text
            .lines()
            .skip(1)
            .map(|l| l.split('\t').map(String::from).collect::<Vec<_>>());
        cells
            .map(|c| Row {
                t: c[0].parse().unwrap(),
                event: c[1].clone(),
                frame: c[2].parse().ok(),
                note: c[4].clone(),
            })
            .collect()
    }

    fn count(rows: &[Row], event: &str, note: &str) -> usize {
        rows.iter()
            .filter(|r| r.event == event && r.note.contains(note))
            .count()
    }

    fn the(rows: &[Row], event: &str, note: &str) -> usize {
        let at = rows
            .iter()
            .position(|r| r.event == event && r.note.contains(note));
        at.unwrap_or_else(|| panic!("no {event} {note}"))
    }

    const FILL: [&str; 6] = ["--ask", "fill", "--frames", "0-39", "--pace-ms", "1"];
    const PACE: [&str; 6] = ["--ask", "pace", "--frames", "0-39", "--pace-ms", "1"];

    /// Migrating mid-fill keeps the one connection: the session moves to a second socket, that socket hears the
    /// server, no new dial or ask is made, and every frame arrives once.
    #[tokio::test]
    async fn a_migrated_fill_keeps_its_connection() {
        let rows = rows_of(
            40,
            1 << 20,
            &[&FILL[..], &["--mode", "migrate"]].concat(),
            Then::Force,
        )
        .await;
        assert_eq!(count(&rows, "move", "socket=1"), 1);
        assert_eq!(count(&rows, "answered", "socket=1"), 1);
        assert_eq!(count(&rows, "dial", ""), 1);
        assert_eq!(count(&rows, "fill", ""), 1);
        assert_eq!(count(&rows, "last_byte", ""), 40);
        assert_eq!(count(&rows, "end", "done twice=0 "), 1);
        assert_eq!(count(&rows, "end", "conns=1"), 1);
    }

    /// Reconnecting mid-fill closes the first connection, dials a second from the second socket and asks the fill
    /// again from the first frame not yet whole when it asks, which is not the range's first; every frame arrives.
    #[tokio::test]
    async fn a_reconnected_fill_resumes_from_its_first_missing_frame() {
        let rows = rows_of(
            40,
            1 << 20,
            &[&FILL[..], &["--mode", "reconnect"]].concat(),
            Then::Force,
        )
        .await;
        assert_eq!(count(&rows, "move", ""), 0);
        assert_eq!(count(&rows, "closed", "conn=0"), 1);
        assert_eq!(count(&rows, "dial", "conn=1 socket=1"), 1);
        assert_eq!(count(&rows, "handshake", "conn=1 1rtt"), 1);
        assert_eq!(count(&rows, "answered", "socket=1"), 1);
        let refill = the(&rows, "fill", "conn=1");
        let whole: HashSet<u32> = rows[..refill]
            .iter()
            .filter(|r| r.event == "last_byte")
            .filter_map(|r| r.frame)
            .collect();
        let missing = (0..40).find(|f| !whole.contains(f));
        assert!(missing > Some(0));
        assert_eq!(rows[refill].frame, missing);
        assert_eq!(count(&rows, "last_byte", ""), 40);
        assert_eq!(count(&rows, "end", "done"), 1);
        assert_eq!(count(&rows, "end", "conns=2"), 1);
    }

    /// Reconnecting while the old address stays is make-before-break: each answer the old connection owes at the
    /// dial (a pace's asks, a fill's frames begun) finishes on it after the dial and is not asked again, and the old
    /// connection closes after the last of them (the client's `close` row, or the `closed` one if that comes first).
    #[tokio::test]
    async fn a_reconnect_beside_a_live_old_path_lets_the_old_connection_finish() {
        let pace = ["--ask", "pace", "--frames", "0-39", "--pace-ms", "20"];
        for ask in [&pace[..], &FILL[..]] {
            let rows = rows_of(
                40,
                1 << 20,
                &[ask, &["--mode", "reconnect"]].concat(),
                Then::Appears,
            )
            .await;
            let dial = rows[the(&rows, "dial", "conn=1")].t;
            let whole_at = |f: u32| {
                rows.iter()
                    .find(|r| r.event == "last_byte" && r.frame == Some(f))
                    .map(|r| r.t)
            };
            let frames = |keep: &dyn Fn(&Row) -> bool| {
                rows.iter()
                    .filter(|r| keep(r))
                    .filter_map(|r| r.frame)
                    .collect()
            };
            let started: HashSet<u32> = frames(&|r| r.event == "first_byte" && r.t < dial);
            let asked_old: HashSet<u32> = frames(&|r| r.event == "ask" && r.note == "conn=0");
            let in_flight = if asked_old.is_empty() {
                started
            } else {
                asked_old
            };
            let owed: Vec<u32> = in_flight
                .into_iter()
                .filter(|f| whole_at(*f).is_none_or(|t| t > dial))
                .collect();
            assert!(!owed.is_empty(), "nothing owed at the dial");
            let closes = |r: &&Row| {
                (r.event == "close" || r.event == "closed") && r.note.starts_with("conn=0")
            };
            let closed = rows.iter().find(closes).expect("conn=0 never closed").t;
            for f in &owed {
                assert!(
                    whole_at(*f).is_some_and(|t| t > dial && t < closed),
                    "frame {f}: dial {dial} closed {closed}"
                );
                let again = rows
                    .iter()
                    .any(|r| r.event == "ask" && r.frame == Some(*f) && r.note == "conn=1");
                assert!(!again, "frame {f} asked again");
            }
            assert_eq!(count(&rows, "last_byte", ""), 40);
            assert_eq!(count(&rows, "end", "done"), 1);
            assert_eq!(count(&rows, "end", "conns=2"), 1);
        }
    }

    /// Reconnecting a paced run asks again, on the new connection, each frame asked and not yet whole, and every
    /// ask on it is stamped after its handshake, including those the pace owed while the dial held the loop.
    #[tokio::test]
    async fn a_reconnected_pace_asks_again_what_it_is_owed() {
        let flags = [
            "--mode",
            "reconnect",
            "--ask",
            "pace",
            "--pace-ms",
            "2",
            "--frames",
            "0-199",
        ];
        let rows = rows_of(200, 64 << 10, &flags, Then::Force).await;
        let handshake = rows[the(&rows, "handshake", "conn=1")].t;
        let asks: Vec<u128> = rows
            .iter()
            .filter(|r| r.event == "ask" && r.note == "conn=1")
            .map(|r| r.t)
            .collect();
        assert!(!asks.is_empty());
        assert!(asks.iter().all(|t| *t >= handshake), "{handshake} {asks:?}");
        assert_eq!(count(&rows, "last_byte", ""), 200);
        assert_eq!(count(&rows, "end", "done"), 1);
    }

    /// Under the stall trigger, a pace slower than the silence is no change: the silence counts from the ask, not
    /// from the last frame, and not while nothing is owed.
    #[tokio::test]
    async fn a_pace_slower_than_the_silence_is_no_change() {
        let flags = [
            "--mode",
            "migrate",
            "--trigger",
            "stall",
            "--ask",
            "pace",
            "--pace-ms",
            "500",
            "--frames",
            "0-3",
        ];
        let rows = rows_of(8, 64 << 10, &flags, Then::Nothing).await;
        assert_eq!(count(&rows, "change", ""), 0);
        assert_eq!(count(&rows, "end", "done"), 1);
    }

    /// A run writes a `cpu` row each second on the rows' clock from its first second, the dial's included, each with
    /// its CPU time in µs.
    #[tokio::test]
    async fn a_cpu_row_each_second() {
        let flags = [
            "--mode",
            "none",
            "--ask",
            "pace",
            "--pace-ms",
            "500",
            "--frames",
            "0-5",
        ];
        let rows = rows_of(8, 1 << 10, &flags, Then::Nothing).await;
        let cpu: Vec<&Row> = rows.iter().filter(|r| r.event == "cpu").collect();
        assert!(cpu.len() >= 2, "{} cpu rows in a 2.5 s run", cpu.len());
        for (n, row) in cpu.iter().enumerate() {
            let second = (n as u128 + 1) * 1_000_000;
            assert!(
                (second..second + 200_000).contains(&row.t),
                "cpu row {n} at {} µs",
                row.t
            );
            assert!(
                row.note
                    .strip_prefix("us=")
                    .is_some_and(|us| us.parse::<u64>().is_ok()),
                "{}",
                row.note
            );
        }
    }

    /// A change moves to the default path while it has a route, and to the standby network only while it has none.
    #[test]
    fn the_standby_only_while_the_default_has_no_route() {
        let wifi = Path {
            source: [10, 0, 0, 2].into(),
            network: Some(100),
        };
        let cell = Path {
            source: [10, 9, 0, 2].into(),
            network: Some(101),
        };
        let up = |n: Option<NetId>| Ok(if n == Some(101) { cell } else { wifi });
        let down = |n: Option<NetId>| {
            if n == Some(101) {
                Ok(cell)
            } else {
                Err(std::io::ErrorKind::NetworkUnreachable.into())
            }
        };
        assert_eq!(destination(up, Some(101)).unwrap(), wifi);
        assert_eq!(destination(down, Some(101)).unwrap(), cell);
        assert!(destination(down, None).is_err());
    }

    /// Under the OS trigger, an rtnetlink message after which the route still leaves from the same address moves
    /// nothing.
    #[tokio::test]
    async fn a_netlink_message_that_keeps_the_source_moves_nothing() {
        let rows = rows_of(
            40,
            1 << 20,
            &[&FILL[..], &["--mode", "migrate"]].concat(),
            Then::Netlink,
        )
        .await;
        assert_eq!(count(&rows, "netlink", "addr"), 1);
        assert_eq!(count(&rows, "change", ""), 0);
        assert_eq!(count(&rows, "end", "conns=1"), 1);
    }

    /// A path monitor's update is the OS's word as an rtnetlink message is: logged, and while the first held source
    /// stays the same, nothing moves.
    #[tokio::test]
    async fn a_monitor_update_that_keeps_the_source_moves_nothing() {
        let flags = [
            &FILL[..],
            &["--mode", "migrate", "--sources", "10.255.255.254,127.0.0.3"],
        ]
        .concat();
        let rows = rows_of(40, 1 << 20, &flags, Then::Monitor).await;
        assert_eq!(count(&rows, "monitor", "satisfied lo0"), 1);
        assert_eq!(count(&rows, "dial", "src=127.0.0.3 bound=127.0.0.3"), 1);
        assert_eq!(count(&rows, "change", ""), 0);
        assert_eq!(count(&rows, "end", "conns=1"), 1);
    }

    /// Under the stall trigger, the close of the connection a reconnect left is not a second change.
    #[tokio::test]
    async fn the_old_connections_close_is_no_change() {
        let flags = [&FILL[..], &["--mode", "reconnect", "--trigger", "stall"]].concat();
        let rows = rows_of(40, 1 << 20, &flags, Then::Force).await;
        assert_eq!(count(&rows, "closed", "conn=0"), 1);
        assert_eq!(count(&rows, "change", "forced"), 1);
        let changes: Vec<&str> = rows
            .iter()
            .filter(|r| r.event == "change")
            .map(|r| r.note.as_str())
            .collect();
        assert_eq!(count(&rows, "change", "closed"), 0, "{changes:?}");
    }

    /// `--zero-rtt` reaches the redial: its handshake row names 0-RTT's outcome, not a plain 1-RTT dial.
    #[tokio::test]
    async fn zero_rtt_reaches_the_redial() {
        let flags = [&PACE[..], &["--mode", "reconnect", "--zero-rtt"]].concat();
        let rows = rows_of(40, 1 << 20, &flags, Then::Force).await;
        assert_eq!(count(&rows, "handshake", "conn=1 0rtt"), 1);
        assert_eq!(count(&rows, "end", "done"), 1);
    }

    /// A path dark for a second while a fill is owed is a change per silence (300 ms, and quinn's probe backoff
    /// past the light), not one per 10 ms check: the silence starts again at each change; once the path is back
    /// every frame arrives on the one connection.
    #[tokio::test]
    async fn a_dark_path_changes_once_per_silence() {
        let flags = [
            "--mode",
            "migrate",
            "--trigger",
            "stall",
            "--ask",
            "fill",
            "--frames",
            "0-39",
        ];
        let rows = rows_of(
            40,
            256 << 10,
            &flags,
            Then::Dark(Duration::from_millis(1000)),
        )
        .await;
        let changes = count(&rows, "change", "silence");
        assert!((2..=10).contains(&changes), "{changes} changes");
        assert_eq!(count(&rows, "last_byte", ""), 40);
        assert_eq!(count(&rows, "end", "done twice=0 "), 1);
    }

    /// A refused frame ends: it is asked once, and the run ends `done`; a refused fill ends its whole range.
    #[tokio::test]
    async fn a_refusal_ends_the_frame_and_the_run_is_done() {
        let pace = [
            "--mode",
            "migrate",
            "--ask",
            "pace",
            "--pace-ms",
            "1",
            "--frames",
            "6-9",
        ];
        let rows = rows_of(8, 64 << 10, &pace, Then::Nothing).await;
        assert_eq!(
            rows.iter()
                .filter(|r| r.event == "ask" && r.frame == Some(8))
                .count(),
            1
        );
        assert_eq!(count(&rows, "refused", ""), 2);
        assert_eq!(count(&rows, "end", "done"), 1);
        let fill = ["--mode", "migrate", "--ask", "fill", "--frames", "6-9"];
        let rows = rows_of(8, 64 << 10, &fill, Then::Nothing).await;
        assert_eq!(count(&rows, "refused", ""), 1);
        assert_eq!(count(&rows, "end", "done"), 1);
    }

    /// `--mode none` dials once from an unbound socket and on a change writes the change and does nothing else.
    #[tokio::test]
    async fn none_leaves_the_connection_on_its_unbound_socket() {
        let rows = rows_of(
            40,
            1 << 20,
            &[&FILL[..], &["--mode", "none"]].concat(),
            Then::Force,
        )
        .await;
        assert_eq!(
            count(&rows, "dial", "conn=0 socket=0 src=127.0.0.1 bound=0.0.0.0"),
            1
        );
        assert_eq!(count(&rows, "change", "forced"), 1);
        assert_eq!(count(&rows, "move", "") + count(&rows, "dial", "conn=1"), 0);
        assert_eq!(count(&rows, "last_byte", ""), 40);
        assert_eq!(count(&rows, "end", "done twice=0 udp_rx="), 1);
        assert_eq!(count(&rows, "end", "conns=1"), 1);
    }

    /// Under the stall trigger, a frame slower to arrive than the silence is no change while its bytes keep coming:
    /// every media read, not only a frame's first and last byte, ends the silence.
    #[tokio::test]
    async fn a_frame_slower_than_the_silence_is_no_change() {
        let flags = [
            "--mode",
            "migrate",
            "--trigger",
            "stall",
            "--ask",
            "pace",
            "--pace-ms",
            "2000",
            "--frames",
            "0-1",
        ];
        let rows = rows_of(2, 1 << 20, &flags, Then::Slow).await;
        let (first, last) = (
            rows[the(&rows, "first_byte", "")].t,
            rows[the(&rows, "last_byte", "")].t,
        );
        assert!(
            last - first > 600_000,
            "frame 0 took {} us, not past twice the silence",
            last - first
        );
        assert_eq!(count(&rows, "change", ""), 0);
        assert_eq!(count(&rows, "end", "done"), 1);
    }

    /// Under the stall trigger, a pace faster than the silence does not keep a dark path from being a change: the
    /// silence counts from the oldest owed ask, not from the latest.
    #[tokio::test]
    async fn a_dark_path_under_a_fast_pace_is_a_change() {
        let flags = [
            "--mode",
            "migrate",
            "--trigger",
            "stall",
            "--ask",
            "pace",
            "--pace-ms",
            "50",
            "--frames",
            "0-39",
        ];
        let rows = rows_of(
            40,
            64 << 10,
            &flags,
            Then::Dark(Duration::from_millis(1000)),
        )
        .await;
        assert!(count(&rows, "change", "silence") >= 1);
        assert_eq!(count(&rows, "end", "done"), 1);
    }

    /// Under the stall trigger, a failed send is a change only on the socket the session is on: the old socket's
    /// is written and does nothing, the current socket's moves the session.
    #[tokio::test]
    async fn only_the_current_sockets_send_error_is_a_change() {
        let failed = |socket| SocketEvent::SendFailed {
            socket,
            at: Instant::now(),
            err: std::io::Error::other("test"),
        };
        let flags = [&FILL[..], &["--mode", "migrate", "--trigger", "stall"]].concat();
        let rows = rows_of(
            40,
            1 << 20,
            &flags,
            Then::Socket(vec![failed(0), failed(1)]),
        )
        .await;
        assert_eq!(count(&rows, "send_error", "socket=0"), 1);
        assert_eq!(count(&rows, "send_error", "socket=1"), 1);
        assert_eq!(count(&rows, "change", "send_error"), 1);
        assert_eq!(count(&rows, "move", "socket=2"), 1);
        assert_eq!(count(&rows, "end", "done"), 1);
    }

    /// A switch runs once, at its time on the rows' clock or right after its frame's first byte, and its exit
    /// status and output come back as a row of their own.
    #[tokio::test]
    async fn each_switch_runs_once_at_its_time_or_frame() {
        let flags = [
            "--ask",
            "pace",
            "--frames",
            "0-59",
            "--pace-ms",
            "50",
            "--mode",
            "migrate",
        ];
        let switches = [
            "--switch",
            "2000=echo at",
            "--switch",
            "first_byte:5=echo frame; exit 3",
        ];
        let rows = rows_of(
            60,
            1 << 10,
            &[&flags[..], &switches[..]].concat(),
            Then::Nothing,
        )
        .await;
        assert_eq!(count(&rows, "switch", "echo at"), 1);
        assert!(rows[the(&rows, "switch", "echo at")].t >= 2_000_000);
        let on_frame = the(&rows, "switch", "echo frame");
        assert_eq!(rows[on_frame].frame, Some(5));
        assert_eq!(
            (rows[on_frame - 1].event.as_str(), rows[on_frame - 1].frame),
            ("first_byte", Some(5))
        );
        assert_eq!(count(&rows, "switch", ""), 2);
        assert_eq!(count(&rows, "switch_exit", "exit status: 0 at"), 1);
        assert_eq!(count(&rows, "switch_exit", "exit status: 3 frame"), 1);
    }
}
