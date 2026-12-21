//! The run: one endpoint, a session on it, and on each change either a move of the session or a new one.

use crate::path::{bind, route_source};
use crate::rows::{Frames, Rows};
use crate::wire::{self, Net, Session};
use crate::{Args, Ask, Mode, Trigger};
use anyhow::{bail, Context, Result};
use fod::FodMsg;
use std::net::{IpAddr, SocketAddr};
use std::time::{Duration, Instant};
use tokio::sync::mpsc::{unbounded_channel, UnboundedReceiver, UnboundedSender};
use wtransport::quinn;

pub enum Signal {
    Netlink(Instant, &'static str),
    /// A change whatever the routes say, so a test can move a session on loopback.
    #[cfg(test)]
    Force(Instant),
}

struct Run<'a> {
    args: &'a Args,
    rows: Rows,
    server: SocketAddr,
    host: String,
    config: quinn::ClientConfig,
    endpoint: quinn::Endpoint,
    source: IpAddr,
    sockets: u32,
    answered: UnboundedSender<(u32, Instant)>,
    net: UnboundedSender<Net>,
    conn: u32,
    session: Session,
    frames: Frames,
    asked: Vec<u32>,
    last_heard: Instant,
    udp_rx: u64,
}

pub async fn run(args: &Args, mut rows: Rows, mut signals: UnboundedReceiver<Signal>) -> Result<()> {
    let authority = args.url.strip_prefix("https://").context("the URL is not https://")?.trim_end_matches('/');
    let server = tokio::net::lookup_host(authority).await?.next().context("no address for the URL")?;
    let host = authority.rsplit_once(':').map_or(authority, |(h, _)| h).trim_matches(['[', ']']).to_string();
    let config = wire::client_config(cert_hash(&args.cert_sha256)?, args.zero_rtt)?;
    let source = route_source(server).context("no route to the server")?;
    let (answered, mut answers) = unbounded_channel();
    let (net, mut events) = unbounded_channel();
    let runtime = quinn::default_runtime().context("no async runtime")?;
    let endpoint = quinn::Endpoint::new_with_abstract_socket(
        quinn::EndpointConfig::default(),
        None,
        bind(source, 0, answered.clone())?,
        runtime,
    )?;
    let started = Instant::now();
    rows.row(started, "dial", None, None, &format!("conn=0 src={source}"));
    let session = wire::open(endpoint.connect_with(config.clone(), server, &host)?, false, 0, net.clone()).await?;
    let mut run = Run {
        args,
        rows,
        server,
        host,
        config,
        endpoint,
        source,
        sockets: 0,
        answered,
        net,
        conn: 0,
        session,
        frames: Frames::default(),
        asked: Vec::new(),
        last_heard: started,
        udp_rx: 0,
    };
    let (first, last) = args.frames;
    if args.ask == Ask::Fill {
        run.asked = (first..=last).collect();
        run.send(Instant::now(), FodMsg::StreamFrames { from: Some(first), to: Some(last) }).await;
    }
    let mut pace = tokio::time::interval(Duration::from_millis(args.pace_ms));
    pace.set_missed_tick_behavior(tokio::time::MissedTickBehavior::Skip);
    let mut silence = tokio::time::interval(Duration::from_millis(10));
    let deadline = tokio::time::sleep(Duration::from_secs(args.timeout_s));
    tokio::pin!(deadline);
    loop {
        tokio::select! {
            Some(event) = events.recv() => run.on_net(event).await,
            Some((socket, at)) = answers.recv() => run.rows.row(at, "answered", None, None, &format!("socket={socket}")),
            Some(signal) = signals.recv() => run.on_signal(signal).await,
            at = pace.tick(), if args.ask == Ask::Pace && run.asked.len() <= (last - first) as usize => {
                let frame = first + run.asked.len() as u32;
                run.asked.push(frame);
                run.send(at.into_std(), FodMsg::RequestFrame { frame }).await;
            }
            _ = silence.tick(), if args.trigger == Trigger::Stall => {
                if run.owed() && run.last_heard.elapsed() > Duration::from_millis(args.silence_ms) {
                    run.change(Instant::now(), "silence").await;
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
    fn owed(&self) -> bool {
        self.asked.iter().any(|f| !self.frames.has(*f))
    }

    async fn send(&mut self, at: Instant, msg: FodMsg) {
        let (event, frame) = match msg {
            FodMsg::RequestFrame { frame } => ("ask", Some(frame)),
            _ => ("fill", None),
        };
        self.rows.row(at, event, frame, None, &format!("conn={}", self.conn));
        if let Err(err) = self.session.send(&msg).await {
            self.rows.row(Instant::now(), "write_error", frame, None, &format!("{err:#}"));
            if self.args.trigger == Trigger::Stall {
                Box::pin(self.change(Instant::now(), "write_error")).await;
            }
        }
    }

    async fn on_net(&mut self, event: Net) {
        match event {
            Net::Handshake { conn, at, note } => self.rows.row(at, "handshake", None, None, &format!("conn={conn} {note}")),
            Net::FirstByte { frame, at } => {
                self.last_heard = self.last_heard.max(at);
                self.rows.row(at, "first_byte", Some(frame), None, "");
            }
            Net::Whole { frame, bytes, at } => {
                self.last_heard = self.last_heard.max(at);
                let event = if self.frames.whole(frame, bytes) { "again" } else { "last_byte" };
                self.rows.row(at, event, Some(frame), Some(bytes), "");
            }
            Net::Broken { conn, frame, bytes, at, why } => {
                if let Some(frame) = frame {
                    self.frames.broken(frame, bytes);
                }
                self.rows.row(at, "broken", frame, Some(bytes), &format!("conn={conn} {why}"));
            }
            Net::Refused { frame, reason, at } => {
                self.asked.retain(|f| *f != frame);
                self.rows.row(at, "refused", Some(frame), None, &reason);
            }
            Net::Closed { conn, at, why } => {
                self.rows.row(at, "closed", None, None, &format!("conn={conn} {why}"));
                if conn == self.conn && self.args.trigger == Trigger::Stall {
                    self.change(at, "closed").await;
                }
            }
        }
    }

    async fn on_signal(&mut self, signal: Signal) {
        match signal {
            Signal::Netlink(at, kind) => {
                self.rows.row(at, "netlink", None, None, kind);
                if self.args.trigger == Trigger::Os && route_source(self.server).is_ok_and(|s| s != self.source) {
                    self.change(at, "os").await;
                }
            }
            #[cfg(test)]
            Signal::Force(at) => self.change(at, "forced").await,
        }
    }

    /// Moves the session, or replaces it, onto a socket bound to the address the route now leaves from.
    async fn change(&mut self, at: Instant, why: &str) {
        self.last_heard = Instant::now();
        let source = match route_source(self.server) {
            Ok(source) => source,
            Err(err) => return self.rows.row(at, "change", None, None, &format!("{why} no route: {err}")),
        };
        self.rows.row(at, "change", None, None, &format!("{why} src={}->{source}", self.source));
        self.sockets += 1;
        let socket = match bind(source, self.sockets, self.answered.clone()) {
            Ok(socket) => socket,
            Err(err) => return self.rows.row(Instant::now(), "error", None, None, &format!("bind {source}: {err}")),
        };
        self.source = source;
        if self.args.mode == Mode::Reconnect {
            self.udp_rx += self.session.connection.stats().udp_rx.bytes;
            self.session.connection.close(0u32.into(), b"moved");
        }
        let started = Instant::now();
        if let Err(err) = self.endpoint.rebind_abstract(socket) {
            return self.rows.row(started, "error", None, None, &format!("rebind: {err}"));
        }
        match self.args.mode {
            Mode::Migrate => self.rows.row(started, "move", None, None, &format!("socket={}", self.sockets)),
            Mode::Reconnect => self.redial(started).await,
        }
    }

    async fn redial(&mut self, started: Instant) {
        self.conn += 1;
        self.rows.row(started, "dial", None, None, &format!("conn={} socket={}", self.conn, self.sockets));
        let opened = match self.endpoint.connect_with(self.config.clone(), self.server, &self.host) {
            Ok(connecting) => wire::open(connecting, self.args.zero_rtt, self.conn, self.net.clone()).await,
            Err(err) => Err(err.into()),
        };
        match opened {
            Ok(session) => self.session = session,
            Err(err) => return self.rows.row(Instant::now(), "error", None, None, &format!("dial: {err:#}")),
        }
        let owed: Vec<u32> = self.asked.iter().copied().filter(|f| !self.frames.has(*f)).collect();
        match (self.args.ask, owed.first()) {
            (_, None) => {}
            (Ask::Fill, Some(&from)) => {
                self.send(Instant::now(), FodMsg::StreamFrames { from: Some(from), to: Some(self.args.frames.1) }).await
            }
            (Ask::Pace, _) => {
                for frame in owed {
                    self.send(Instant::now(), FodMsg::RequestFrame { frame }).await;
                }
            }
        }
    }

    fn end(&mut self, why: &str) {
        let udp_rx = self.udp_rx + self.session.connection.stats().udp_rx.bytes;
        let note = format!("{why} twice={} udp_rx={udp_rx} conns={}", self.frames.twice, self.conn + 1);
        self.rows.row(Instant::now(), "end", None, None, &note);
    }
}

fn cert_hash(hex: &str) -> Result<[u8; 32]> {
    let bytes = (0..32).map(|i| hex.get(2 * i..2 * i + 2).and_then(|b| u8::from_str_radix(b, 16).ok()));
    bytes.collect::<Option<Vec<u8>>>().and_then(|h| h.try_into().ok()).context("--cert-sha256 is not 64 hex digits")
}

#[cfg(test)]
mod tests {
    use super::*;
    use clap::Parser;
    use std::sync::{Arc, Mutex};

    #[derive(Parser)]
    struct Server {
        #[command(flatten)]
        serve: series_server::ServeConfig,
    }

    /// A loopback server with `--raw-quic` on a series of `count` frames of `len` bytes; its URL and pin.
    async fn serve(count: u32, len: usize) -> (String, String) {
        let _ = wtransport::tls::rustls::crypto::ring::default_provider().install_default();
        static RUNS: std::sync::atomic::AtomicU32 = std::sync::atomic::AtomicU32::new(0);
        let run = RUNS.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        let dir = std::env::temp_dir().join(format!("switch-client-{}-{run}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let frames: Vec<Vec<u8>> = (0..count).map(|i| vec![i as u8; len]).collect();
        let refs: Vec<&[u8]> = frames.iter().map(|f| &f[..]).collect();
        let series = dir.join("s.sbnd");
        series_bundle::write_bundle(&series, format!("{{\"frameCount\":{count}}}").as_bytes(), &refs).unwrap();
        let identity = wtransport::Identity::self_signed(["localhost", "127.0.0.1"]).unwrap();
        let (cert, key) = (dir.join("cert.pem"), dir.join("key.pem"));
        identity.certificate_chain().store_pemfile(&cert).await.unwrap();
        identity.private_key().store_secret_pemfile(&key).await.unwrap();
        let port = std::net::UdpSocket::bind("127.0.0.1:0").and_then(|s| s.local_addr()).unwrap().port();
        let [cert, key, series] = [cert, key, series].map(|p| p.display().to_string());
        let port = port.to_string();
        let args = ["s", "--series", &series, "--port", &port, "--bind", "127.0.0.1", "--raw-quic", "--cert-pem", &cert];
        let config = Server::parse_from([&args[..], &["--key-pem", &key]].concat()).serve;
        tokio::spawn(series_server::run_server(config, std::future::pending()));
        let hash = identity.certificate_chain().as_slice()[0].hash();
        let hex: String = hash.as_ref().iter().map(|b| format!("{b:02x}")).collect();
        (format!("https://127.0.0.1:{port}/"), hex)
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

    /// 40 frames of 1 MiB, asked as `ask` says, with one change forced once the first frame is whole, while most
    /// are still owed; the rows, as (event, note) pairs.
    async fn with_a_change(mode: &str, ask: &str) -> Vec<(String, String)> {
        let (url, cert_sha256) = serve(40, 1 << 20).await;
        let line = ["s", "--url", &url, "--cert-sha256", &cert_sha256, "--frames", "0-39", "--pace-ms", "1"];
        let args = crate::Args::parse_from([&line[..], &["--mode", mode, "--ask", ask, "--timeout-s", "30"]].concat());
        let out = Shared::default();
        let (signals, watch) = unbounded_channel();
        let seen = out.clone();
        tokio::spawn(async move {
            while !String::from_utf8_lossy(&seen.0.lock().unwrap()).contains("\tlast_byte\t") {
                tokio::time::sleep(Duration::from_millis(1)).await;
            }
            signals.send(Signal::Force(Instant::now())).unwrap();
            std::future::pending::<()>().await
        });
        run(&args, Rows::new(Instant::now(), Box::new(out.clone())), watch).await.expect("run");
        let text = String::from_utf8(out.0.lock().unwrap().clone()).unwrap();
        text.lines().skip(1).map(|l| l.split('\t').collect::<Vec<_>>()).map(|c| (c[1].into(), c[4].into())).collect()
    }

    fn count(rows: &[(String, String)], event: &str, note: &str) -> usize {
        rows.iter().filter(|(e, n)| e == event && n.contains(note)).count()
    }

    /// Migrating mid-fill keeps the one connection: the session moves to a second socket, that socket hears the
    /// server, no new dial or ask is made, and every frame arrives once.
    #[tokio::test]
    async fn a_migrated_fill_keeps_its_connection() {
        let rows = with_a_change("migrate", "fill").await;
        assert_eq!(count(&rows, "move", "socket=1"), 1, "{rows:?}");
        assert_eq!(count(&rows, "answered", "socket=1"), 1, "{rows:?}");
        assert_eq!(count(&rows, "dial", ""), 1, "{rows:?}");
        assert_eq!(count(&rows, "fill", ""), 1, "{rows:?}");
        assert_eq!(count(&rows, "last_byte", ""), 40, "{rows:?}");
        assert_eq!(count(&rows, "end", "done twice=0 "), 1, "{rows:?}");
        assert_eq!(count(&rows, "end", "conns=1"), 1, "{rows:?}");
    }

    /// Reconnecting mid-fill closes the first connection, dials a second from the second socket and asks the fill
    /// again from the first frame not yet whole; every frame arrives.
    #[tokio::test]
    async fn a_reconnected_fill_resumes_from_its_first_missing_frame() {
        let rows = with_a_change("reconnect", "fill").await;
        assert_eq!(count(&rows, "move", ""), 0, "{rows:?}");
        assert_eq!(count(&rows, "closed", "conn=0"), 1, "{rows:?}");
        assert_eq!(count(&rows, "dial", "conn=1 socket=1"), 1, "{rows:?}");
        assert_eq!(count(&rows, "handshake", "conn=1 1rtt"), 1, "{rows:?}");
        assert_eq!(count(&rows, "answered", "socket=1"), 1, "{rows:?}");
        assert_eq!(count(&rows, "fill", "conn=1"), 1, "{rows:?}");
        assert_eq!(count(&rows, "last_byte", ""), 40, "{rows:?}");
        assert_eq!(count(&rows, "end", "done"), 1, "{rows:?}");
        assert_eq!(count(&rows, "end", "conns=2"), 1, "{rows:?}");
    }

    /// Reconnecting a paced run asks again, on the new connection, each frame asked and not yet whole.
    #[tokio::test]
    async fn a_reconnected_pace_asks_again_what_it_is_owed() {
        let rows = with_a_change("reconnect", "pace").await;
        assert!(count(&rows, "ask", "conn=1") > 0, "{rows:?}");
        assert_eq!(count(&rows, "last_byte", ""), 40, "{rows:?}");
        assert_eq!(count(&rows, "end", "done"), 1, "{rows:?}");
    }
}
