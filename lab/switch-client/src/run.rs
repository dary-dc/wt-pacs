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
