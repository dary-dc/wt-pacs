//! FoD ask → envelope on a server uni stream. No server-side ask queue —
//! `docs/adr/reject-server-ordering.md`. Per-frame work is [`pipeline::FramePipeline`].

use crate::media::frame_store::FrameStore;
use crate::transport::admission::{Admission, AdmissionLimits};
use crate::media::series_tree::{SeriesRefusal, SeriesName, SeriesTree};
use crate::media::read_path::ReadMode;
use crate::transport::link::{ControlStream, Link, QuicSend, QuicSession};
use crate::transport::pipeline::{FramePipeline, ProductPipeline};
use crate::transport::planner::{fill_range, Command, Planner, Step, ASKS_AHEAD};
use crate::transport::tuning::TransportTuning;
use crate::transport::origin::{parse_origin, Origins};
use crate::transport::reports::Reports;
use crate::transport::{banner, websocket};
use crate::transport::wire::{read_fod_msg, write_fod_msg, QuicStream};
use anyhow::{Context, Result};
use fod::FodMsg;
use std::future::Future;
use std::ops::ControlFlow;
use std::net::{IpAddr, Ipv4Addr, Ipv6Addr, SocketAddr};
use std::path::PathBuf;
use std::sync::Arc;
use std::time::Duration;
use tokio::sync::{mpsc, oneshot};
use tracing::{info, warn};
use wtransport::endpoint::IncomingSessionFuture;
use wtransport::{quinn, Identity, VarInt};

#[cfg(feature = "lab-levers")]
use crate::transport::lab_levers::{self, LabLevers, SessionLevers};
#[cfg(feature = "telemetry")]
use crate::record::tap::Tap;
#[cfg(feature = "telemetry")]
use crate::transport::pipeline::RecordedPipeline;

#[derive(clap::Args, Clone)]
pub struct ServeConfig {
    /// UDP, and TCP under `--websocket`; 0 takes a free one, which the banner's `wt_url` names.
    #[arg(long = "port", value_name = "PORT", default_value = "4433")]
    pub wt_port: u16,
    /// One series for every session, the URL's path not read; or `--root`.
    #[arg(long = "series", value_name = "SERIES", required_unless_present = "root", conflicts_with = "root")]
    pub series_path: Option<PathBuf>,
    /// Many series, each session's named by its URL, `/<Study>/<Series>`. docs/WIRE.md §Naming the series
    #[arg(long, value_name = "DIR")]
    pub root: Option<PathBuf>,
    #[arg(long, default_value = "server/dev-cert/cert.pem")]
    pub cert_pem: PathBuf,
    #[arg(long, default_value = "server/dev-cert/key.pem")]
    pub key_pem: PathBuf,
    /// Bind address for the QUIC endpoint. Default: dual-stack `[::]`, falling back to `0.0.0.0`
    /// when the host has no IPv6.
    #[arg(long)]
    pub bind: Option<IpAddr>,
    #[command(flatten)]
    pub tuning: TransportTuning,
    #[command(flatten)]
    pub admission: AdmissionLimits,
    /// Also serve the same envelopes over a WebSocket, TCP on `--port`. docs/WIRE.md §The WebSocket mapping
    #[arg(long, default_value_t = false)]
    pub websocket: bool,
    /// Keep the visit reports pages `POST` to the WebSocket's listener, one file a day in DIR. docs/adr/telemetry-in-production.md §10
    #[arg(long, value_name = "DIR", requires = "websocket")]
    pub reports: Option<PathBuf>,
    /// Every WebSocket dial comes through a proxy that names its reader in `X-Real-IP`, the address admission
    /// counts; a dial without one is refused. Only for a listener no reader reaches directly. deploy/README.md
    #[arg(long, default_value_t = false, requires = "websocket")]
    pub websocket_behind_proxy: bool,
    /// Also offer `wt-pacs/1`, the paused native client's raw QUIC, beside `h3`. docs/WIRE.md §The raw QUIC mapping
    #[arg(long, default_value_t = false)]
    pub raw_quic: bool,
    /// A page origin admitted, `scheme://host[:port]`; repeatable. None: a page on the host it dials. docs/WIRE.md
    #[arg(long = "allow-origin", value_name = "ORIGIN", value_parser = parse_origin)]
    pub allow_origins: Vec<String>,
    /// A page dialling with `list=default` is told at its accept that the server takes its list, as one dialling with
    /// `list=1` always is; a dial with neither, an older page's, never is. docs/WIRE.md §The list
    #[arg(long, default_value_t = false)]
    pub list_default: bool,
    #[cfg(feature = "lab-levers")]
    #[command(flatten)]
    pub lab: LabLevers,
}

/// `H3_NO_ERROR`, HTTP/3's code for a graceful close.
const STOPPING: VarInt = VarInt::from_u32(0x100);

/// The native client's ALPN, offered beside WebTransport's `h3` under `--raw-quic`. `docs/WIRE.md` §The raw QUIC mapping.
pub const NATIVE_ALPN: &[u8] = b"wt-pacs/1";

/// `series-probe`'s ALPN: the handshake is the whole answer, so a healthcheck logs nothing. deploy/README.md §Health
pub const PROBE_ALPN: &[u8] = b"wt-pacs-probe";

/// Binds and serves until `stop`, then closes every session with `STOPPING` and waits up to 250 ms for them. deploy/README.md
pub async fn run_server(config: ServeConfig, stop: impl Future<Output = ()>) -> Result<()> {
    BoundServer::bind(config).await?.serve(stop).await
}

/// A server whose sockets are bound and banner printed, not yet accepting: its address can be read before any dial.
pub struct BoundServer {
    endpoint: quinn::Endpoint,
    websocket: Option<(tokio::net::TcpListener, tokio_rustls::TlsAcceptor)>,
    sessions: Sessions,
    #[cfg(feature = "lab-levers")]
    hold: bool,
}

impl BoundServer {
    /// `--port 0` takes a free UDP port; `--websocket` then binds TCP on that same port.
    pub async fn bind(config: ServeConfig) -> Result<Self> {
        #[cfg(feature = "lab-levers")]
        let config = lab_levers::apply(config);
        let identity = Identity::load_pemfiles(&config.cert_pem, &config.key_pem)
            .await
            .with_context(|| format!("load TLS identity from {} and {}", config.cert_pem.display(), config.key_pem.display()))?;
        let cert_sha256 = cert_sha256_hex(&identity)?;

        let (endpoint, bound) = build_endpoint(&config, &identity)?;
        let port = endpoint.local_addr().context("the QUIC endpoint's address")?.port();
        let websocket = if config.websocket {
            Some(websocket::bind(config.bind, port, &identity)?)
        } else {
            None
        };

        let series = match (&config.series_path, &config.root) {
            (Some(path), _) => {
                let store = FrameStore::open(path).context("open series")?;
                #[cfg(feature = "lab-levers")]
                let store = config.lab.forcing_misses(store);
                #[cfg(feature = "telemetry")]
                crate::record::set_run_meta(crate::record::RunMeta {
                    series: path.display().to_string(),
                    series_frames: store.frame_count(),
                });
                Series::One(Arc::new(store))
            }
            (None, Some(root)) => Series::Tree(Arc::new(SeriesTree::new(root.clone()))),
            (None, None) => anyhow::bail!("--series or --root"),
        };

        banner::print(&config, port, &series, &bound, &cert_sha256);
        Ok(BoundServer {
            endpoint,
            websocket,
            sessions: Sessions::new(&config, series),
            #[cfg(feature = "lab-levers")]
            hold: config.lab.hold_sessions,
        })
    }

    /// The QUIC endpoint's bound address; with no `--bind`, the unspecified address and the bound port.
    pub fn local_addr(&self) -> Result<SocketAddr> {
        self.endpoint.local_addr().context("the QUIC endpoint's address")
    }

    /// Serves until `stop`, then closes every session with `STOPPING` and waits up to 250 ms for them.
    pub async fn serve(self, stop: impl Future<Output = ()>) -> Result<()> {
        #[cfg(feature = "lab-levers")]
        let hold = self.hold;
        let BoundServer { endpoint, websocket, sessions, .. } = self;
        if let Some((listener, tls)) = websocket {
            tokio::spawn(websocket::serve(listener, tls, sessions.clone()));
        }
        let mut stop = std::pin::pin!(stop);
        loop {
            let incoming = tokio::select! {
                incoming = endpoint.accept() => incoming.context("the QUIC endpoint stopped")?,
                () = &mut stop => break,
            };
            let peer = incoming.remote_address();
            if !incoming.remote_address_validated() && sessions.admission.crowded(peer.ip()) {
                incoming.retry().expect("an Incoming whose address is not validated may retry");
                continue;
            }
            let Some(admitted) = sessions.admission.admit(peer.ip()) else {
                info!(%peer, "session refused: the admission bound is reached");
                incoming.refuse();
                continue;
            };
            let sessions = sessions.clone();
            tokio::spawn(async move {
                let _admitted = admitted;
                #[cfg(feature = "lab-levers")]
                if hold {
                    return lab_levers::hold_session(incoming).await;
                }
                if let Err(err) = handle_incoming(incoming, sessions).await {
                    warn!(err = %format_args!("{err:#}"), "session ended");
                }
            });
        }
        endpoint.close(STOPPING.into_inner().try_into()?, b"server stopping");
        let _ = tokio::time::timeout(Duration::from_millis(250), endpoint.wait_idle()).await;
        Ok(())
    }
}

#[cfg(feature = "lab-levers")]
pub(super) fn largest_frame(store: &FrameStore) -> u64 {
    (0..store.frame_count()).map(|i| u64::from(store.frame_span(i).len)).max().unwrap_or(0)
}

/// `--series`: one store for every session. `--root`: the store each session's URL names.
#[derive(Clone)]
pub(super) enum Series {
    One(Arc<FrameStore>),
    Tree(Arc<SeriesTree>),
}

/// What every session is served with, fixed at start.
#[derive(Clone)]
pub(super) struct Sessions {
    pub(super) series: Series,
    pub(super) admission: Admission,
    read_mode: ReadMode,
    pub(super) origins: Origins,
    pub(super) reports: Option<Reports>,
    pub(super) websocket_behind_proxy: bool,
    list_default: bool,
    #[cfg(feature = "lab-levers")]
    pub(super) lab: SessionLevers,
    #[cfg(feature = "telemetry")]
    taps: Arc<dyn Fn() -> Option<Tap> + Send + Sync>,
}

impl Sessions {
    fn new(config: &ServeConfig, series: Series) -> Self {
        let read_mode = ReadMode::parse(std::env::var("WTPACS_READ_PATH").ok().as_deref())
            .unwrap_or_else(|err| {
                warn!("{err}; using auto");
                ReadMode::Auto
            });
        let sessions = Sessions {
            series,
            admission: Admission::new(config.admission),
            read_mode,
            origins: Origins::new(&config.allow_origins),
            reports: config.reports.clone().map(Reports::new),
            websocket_behind_proxy: config.websocket_behind_proxy,
            list_default: config.list_default,
            #[cfg(feature = "lab-levers")]
            lab: SessionLevers::default(),
            #[cfg(feature = "telemetry")]
            taps: Arc::new(Tap::for_session),
        };
        #[cfg(feature = "lab-levers")]
        let sessions = config.lab.onto(sessions);
        sessions
    }

    pub(super) fn pipeline(&self, store: Arc<FrameStore>, exact: Option<Arc<FrameStore>>, link: Link) -> ProductPipeline {
        #[cfg(feature = "lab-levers")]
        let link = link.with_levers(self.lab.link(&store));
        let pipeline = ProductPipeline::new(store, link, self.read_mode).with_exact(exact);
        #[cfg(feature = "lab-levers")]
        let pipeline = pipeline.advising_past_slots(self.lab.advise_tile_names);
        pipeline
    }

    fn planner(&self, product: &ProductPipeline) -> Planner {
        let n = product.store().frame_count();
        let exact = product.exact_frames();
        let plan = Planner::new(n + exact.unwrap_or(0)).exact_from(exact.map(|_| n));
        #[cfg(feature = "lab-levers")]
        let plan = if self.lab.bound_asks { plan.bounded() } else { plan };
        plan
    }

    /// The store a session dialled at `url` (path and query) reads; under `--series` the path is not read.
    pub(super) async fn store_for(&self, url: &str) -> Result<Arc<FrameStore>, SeriesRefusal> {
        let tree = match &self.series {
            Series::One(store) => return Ok(Arc::clone(store)),
            Series::Tree(tree) => Arc::clone(tree),
        };
        let path = url.split('?').next().unwrap_or_default();
        let name = SeriesName::parse(path).ok_or(SeriesRefusal::BadName)?;
        let digest = query(url, "digest").map(str::to_owned);
        let found = tokio::task::spawn_blocking(move || tree.find(&name, digest.as_deref())).await;
        found.unwrap_or(Err(SeriesRefusal::Busy))
    }

    /// The exact series `?exact=` names by its coded UID in the view's study under `--root`; none, or not found, serves the view alone.
    pub(super) async fn exact_for(&self, url: &str) -> Option<Arc<FrameStore>> {
        let Series::Tree(tree) = &self.series else { return None };
        let view = SeriesName::parse(url.split('?').next().unwrap_or_default())?;
        let name = view.beside(query(url, "exact")?)?;
        let tree = Arc::clone(tree);
        tokio::task::spawn_blocking(move || tree.find(&name, None).ok()).await.ok().flatten()
    }

    /// One session, whatever carries it: `opening` first, then each ask `read` forwards, until
    /// the asks end or a send fails. The reader is stopped before this returns.
    pub(super) async fn serve<F>(
        &self,
        mut product: ProductPipeline,
        opening: Option<Command>,
        read: impl FnOnce(mpsc::Sender<Command>) -> F,
    ) -> Result<()>
    where
        F: Future<Output = ()> + Send + 'static,
    {
        let (tx, mut asks) = mpsc::channel(ASKS_AHEAD);
        if let Some(ask) = opening {
            tx.send(ask).await.ok();
        }
        let reader = tokio::spawn(read(tx));
        let plan = self.planner(&product).skipping(product.open_frames());
        #[cfg(feature = "telemetry")]
        let result = match (self.taps)() {
            Some(tap) => drive(&mut RecordedPipeline::new(product, tap), &mut asks, plan).await,
            None => drive(&mut product, &mut asks, plan).await,
        };
        #[cfg(not(feature = "telemetry"))]
        let result = drive(&mut product, &mut asks, plan).await;
        reader.abort();
        let _ = reader.await;
        result
    }
}

/// Lower-case hex SHA-256 of the leaf certificate — the value a browser pins through
/// `serverCertificateHashes`, printed in the banner for the harness and `dev-transport.json`.
fn cert_sha256_hex(identity: &Identity) -> Result<String> {
    let leaf = identity
        .certificate_chain()
        .as_slice()
        .first()
        .context("certificate PEM holds no certificate")?;
    Ok(leaf
        .hash()
        .as_ref()
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect())
}

/// One endpoint for every ALPN offered, configured as wtransport's `ServerConfigBuilder::build` does.
fn build_endpoint(config: &ServeConfig, identity: &Identity) -> Result<(quinn::Endpoint, String)> {
    let mut tls = wtransport::tls::server::build_default_tls_config(identity.clone_identity());
    tls.alpn_protocols.push(PROBE_ALPN.to_vec());
    if config.raw_quic {
        tls.alpn_protocols.push(NATIVE_ALPN.to_vec());
    }
    let mut quic = quinn::ServerConfig::with_crypto(Arc::new(quinn::crypto::rustls::QuicServerConfig::try_from(tls)?));
    quic.transport_config(Arc::new(config.tuning.to_transport_config()?));
    quic.migration(true);
    bind_any(config.bind, config.wt_port, "QUIC endpoint", |addr, dual_stack| {
        let socket = unbound_socket(addr, dual_stack, socket2::Type::DGRAM)?;
        socket.bind(&addr.into())?;
        quinn::Endpoint::new(endpoint_config_from(identity), Some(quic.clone()), socket.into(), Arc::new(quinn::TokioRuntime))
    })
}

/// The stateless-reset and connection-ID keys derived from the TLS key, so a server restarted on the same key resets the
/// sessions its predecessor held: docs/transport/evidence/server-restart.md.
fn endpoint_config_from(identity: &Identity) -> quinn::EndpointConfig {
    use ring::hmac::{sign, Key, HMAC_SHA256};
    let root = Key::new(HMAC_SHA256, identity.private_key().secret_der());
    let reset = Key::new(HMAC_SHA256, sign(&root, b"wt-pacs stateless reset").as_ref());
    let cid = sign(&root, b"wt-pacs connection id").as_ref()[..8].try_into().map(u64::from_le_bytes).expect("8 of 32 bytes");
    let mut config = quinn::EndpointConfig::new(Arc::new(reset));
    config.cid_generator(move || Box::new(quinn_proto::HashedConnectionIdGenerator::from_key(cid)));
    config
}

/// Binds `ip`, or else `[::]` dual-stack and then IPv4 any, and names what bound: a host without an IPv6 stack
/// refuses the dual-stack socket.
pub(crate) fn bind_any<T>(
    ip: Option<IpAddr>,
    port: u16,
    what: &str,
    bind: impl Fn(SocketAddr, bool) -> std::io::Result<T>,
) -> Result<(T, String)> {
    let binds = match ip {
        Some(ip) => vec![(SocketAddr::new(ip, port), false, ip.to_string())],
        None => vec![
            (SocketAddr::new(Ipv6Addr::UNSPECIFIED.into(), port), true, "[::] dual-stack".to_string()),
            (SocketAddr::new(Ipv4Addr::UNSPECIFIED.into(), port), false, "0.0.0.0 (IPv4 fallback: no dual-stack)".to_string()),
        ],
    };
    let mut binds = binds.into_iter().peekable();
    while let Some((addr, dual_stack, label)) = binds.next() {
        match bind(addr, dual_stack) {
            Ok(bound) => return Ok((bound, label)),
            Err(err) if binds.peek().is_some() => warn!(%err, "{what}: {label} bind failed; trying the next"),
            Err(err) => return Err(err).with_context(|| format!("{what} on {label}, port {port}")),
        }
    }
    unreachable!("the last bind returns its own error")
}

pub(crate) fn unbound_socket(addr: SocketAddr, dual_stack: bool, ty: socket2::Type) -> std::io::Result<socket2::Socket> {
    use socket2::{Domain, Socket};
    let socket = Socket::new(Domain::for_address(addr), ty, None)?;
    if dual_stack {
        socket.set_only_v6(false)?;
    }
    Ok(socket)
}

/// The ALPN TLS chose routes the session: `docs/native/README.md` §8.1.
async fn handle_incoming(incoming: quinn::Incoming, sessions: Sessions) -> Result<()> {
    let mut connecting = incoming.accept().context("incoming connection")?;
    let alpn = connecting
        .handshake_data()
        .await
        .context("handshake")?
        .downcast::<quinn::crypto::rustls::HandshakeData>()
        .ok()
        .and_then(|handshake| handshake.protocol);
    if alpn.as_deref() == Some(PROBE_ALPN) {
        connecting.await.context("probe")?.close(quinn::VarInt::from_u32(0), b"");
        return Ok(());
    }
    if alpn.as_deref() == Some(NATIVE_ALPN) {
        let connection = connecting.await.context("raw QUIC session")?;
        #[cfg(feature = "telemetry")]
        tokio::spawn(crate::record::path::run(connection.clone()));
        let result = serve_raw(&connection, &sessions).await;
        return ended(&connection, result);
    }
    let session_request = IncomingSessionFuture::with_quic_connecting(connecting).await.context("incoming session")?;
    if !sessions.origins.admit(session_request.origin(), session_request.authority()) {
        log_origin_refusal(session_request.origin(), session_request.authority());
        session_request.forbidden().await;
        return Ok(());
    }
    let url = session_request.path().to_owned();
    let found = sessions.store_for(&url).await;
    let exact = sessions.exact_for(&url).await;
    let connection = session_request.accept().await.context("accept session")?;
    let store = match found {
        Ok(store) => store,
        Err(refusal) => {
            log_series_refusal(refusal, &url);
            connection.close(VarInt::from_u32(refusal.code()), refusal.reason().as_bytes());
            return Ok(());
        }
    };
    // Read before the first frame: the whole point of an opening ask is to serve behind the accept
    // rather than behind the client's control stream. `docs/ARCHITECTURE.md`.
    let opening = parse_opening_ask(&url, store.frame_count());
    let list = match query(&url, "list") {
        Some("1") => true,
        Some("default") => sessions.list_default,
        _ => false,
    };

    #[cfg(feature = "telemetry")]
    tokio::spawn(crate::record::path::run(connection.quic_connection().clone()));

    let session = || QuicSession::WebTransport(connection.clone());
    let exact_from = exact.as_ref().map(|_| store.frame_count());
    let link = |control| Link::quic(session(), control, exact_from);
    let result = async {
        match opening {
            Some(ask) => {
                let (ctl_tx, ctl_rx) = oneshot::channel();
                let link = link(ControlStream::Coming(ctl_rx));
                let control = connection.clone();
                let read = |tx| async move {
                    let Ok((send, mut recv)) = control.accept_bi().await else { return };
                    let mut send = QuicSend::WebTransport(send);
                    if list && write_fod_msg(&mut send, &FodMsg::List).await.is_err() {
                        return;
                    }
                    ctl_tx.send(send).ok();
                    while read_asks(&mut recv, &tx).await.is_continue() {}
                };
                sessions.serve(sessions.pipeline(store, exact, link), Some(ask), read).await
            }
            None => {
                let (send, mut recv) = connection.accept_bi().await.context("accept control bidi")?;
                let mut send = QuicSend::WebTransport(send);
                if list {
                    write_fod_msg(&mut send, &FodMsg::List).await?;
                }
                let link = link(ControlStream::Open(send));
                let read = |tx| async move { while read_asks(&mut recv, &tx).await.is_continue() {} };
                sessions.serve(sessions.pipeline(store, exact, link), None, read).await
            }
        }
    }
    .await;
    ended(connection.quic_connection(), result)
}

/// No opening ask: the first FoD message rides the client's first flight. `docs/WIRE.md` §The raw QUIC mapping.
/// A raw session names no series, so under `--root` it is refused as a bad series name.
async fn serve_raw(connection: &quinn::Connection, sessions: &Sessions) -> Result<()> {
    let store = match sessions.store_for("").await {
        Ok(store) => store,
        Err(refusal) => {
            log_series_refusal(refusal, "");
            connection.close(quinn::VarInt::from_u32(refusal.code()), refusal.reason().as_bytes());
            return Ok(());
        }
    };
    let (send, mut recv) = connection.accept_bi().await.context("accept control bidi")?;
    let session = QuicSession::Raw(connection.clone());
    let control = ControlStream::Open(QuicSend::Raw(send));
    let link = Link::quic(session, control, None);
    let read = |tx| async move { while read_asks(&mut recv, &tx).await.is_continue() {} };
    sessions.serve(sessions.pipeline(store, None, link), None, read).await
}

/// However a session ended, its path is reported and a goodbye is not an error.
fn ended(connection: &quinn::Connection, result: Result<()>) -> Result<()> {
    report_path(connection);
    match result {
        Err(err) if closed_by_peer(connection, &err) => {
            info!(err = %format_args!("{err:#}"), "session closed by peer");
            Ok(())
        }
        result => result,
    }
}

/// A client's mistake at INFO, the operator's at WARN.
pub(super) fn log_series_refusal(refusal: SeriesRefusal, url: &str) {
    let (code, reason) = (refusal.code(), refusal.reason());
    if refusal.is_the_servers() {
        warn!(code, url, "session refused: {reason}");
    } else {
        info!(code, url, "session refused: {reason}");
    }
}

/// Answered 403, which a page cannot read: the operator's log is where it is named. docs/WIRE.md
pub(super) fn log_origin_refusal(origin: Option<&str>, authority: &str) {
    warn!(origin, authority, "session refused: origin not allowed");
}

/// The peer went: it stopped a stream the server was writing, or closed. `docs/WIRE.md` §FoD messages.
fn closed_by_peer(connection: &quinn::Connection, err: &anyhow::Error) -> bool {
    use wtransport::error::{ConnectionError, StreamOpeningError};
    let stopped = err.chain().any(|e| matches!(e.downcast_ref(), Some(quinn::WriteError::Stopped(_))));
    let gone = err.chain().any(|e| {
        matches!(e.downcast_ref(), Some(StreamOpeningError::NotConnected))
            || e.downcast_ref::<ConnectionError>().is_some()
            || e.downcast_ref::<quinn::ConnectionError>().is_some()
    });
    let closed = matches!(
        connection.close_reason(),
        Some(quinn::ConnectionError::ApplicationClosed(_) | quinn::ConnectionError::LocallyClosed)
    );
    stopped || (gone && closed)
}

/// The address's opening ask (`fod::ask_in_address`) as the planner's fill. `None` for absent, malformed, or out of
/// range — the session then proceeds as without it.
pub(super) fn parse_opening_ask(path: &str, frames: u32) -> Option<Command> {
    let FodMsg::StreamFrames { from, to } = fod::ask_in_address(path)? else { return None };
    fill_range(from, to, frames).ok()?;
    Some(Command::Fill { from, to })
}

/// The first `key=` of the URL's query, as sent: a value is never unescaped.
fn query<'a>(url: &'a str, key: &str) -> Option<&'a str> {
    url.split_once('?')?.1.split('&').find_map(|f| f.strip_prefix(key)?.strip_prefix('='))
}

/// Once per session, so a deployment can see the MTU, loss and RTT it actually got.
fn report_path(connection: &quinn::Connection) {
    let s = connection.stats();
    info!(
        mtu = s.path.current_mtu,
        rtt_us = s.path.rtt.as_micros() as u64,
        cwnd = s.path.cwnd,
        sent = s.path.sent_packets,
        lost = s.path.lost_packets,
        congestion_events = s.path.congestion_events,
        datagrams_tx = s.udp_tx.datagrams,
        sendmsg = s.udp_tx.ios,
        "session path"
    );
}

/// The loop over `Command`, with no stream in it, so a test can drive it without QUIC. However it
/// ends, outstanding finishes get their grace.
pub(super) async fn drive<P: FramePipeline>(
    pipeline: &mut P,
    asks: &mut mpsc::Receiver<Command>,
    plan: Planner,
) -> Result<()> {
    let result = steps(pipeline, asks, plan).await;
    pipeline.finish().await;
    result
}

async fn steps<P: FramePipeline>(pipeline: &mut P, asks: &mut mpsc::Receiver<Command>, mut plan: Planner) -> Result<()> {
    loop {
        // A message arriving meanwhile ends the bound's wait: `docs/WIRE.md` §The list.
        if let Some(wait) = pipeline.begin_after().filter(|_| plan.listed()) {
            tokio::select! {
                Some(ask) = asks.recv() => plan.push(ask),
                () = tokio::time::sleep(wait) => continue,
            }
        }
        match plan.next(|| asks.try_recv().ok())? {
            Step::Serve { frame, next } => pipeline.serve(frame, &next).await?,
            Step::Refuse { frame, reason } => pipeline.refuse(frame, reason).await?,
            Step::Wait => match asks.recv().await {
                Some(ask) => plan.push(ask),
                None => return Ok(()),
            },
            Step::End => return Ok(()),
        }
    }
}

async fn read_asks(control_recv: &mut impl QuicStream<quinn::RecvStream>, tx: &mpsc::Sender<Command>) -> ControlFlow<()> {
    forward(read_fod_msg(control_recv).await, tx).await
}

/// One FoD message as the loop's asks; `Break` once the reader should stop. `None` is the peer's
/// goodbye: the session ends at the next frame, a fill too.
pub(super) async fn forward(msg: Result<Option<FodMsg>>, tx: &mpsc::Sender<Command>) -> ControlFlow<()> {
    let ask = match msg {
        Ok(Some(FodMsg::RequestFrame { frame })) => Command::Frame(frame),
        Ok(Some(FodMsg::StreamFrames { from, to })) => Command::Fill { from, to },
        Ok(Some(FodMsg::EndStream)) => Command::EndStream,
        Ok(Some(FodMsg::Want { order })) => Command::Want(order),
        Ok(Some(FodMsg::FrameError { .. } | FodMsg::List)) => return ControlFlow::Continue(()),
        Ok(None) => Command::EndSession,
        Err(err) => Command::Failed(err),
    };
    let last = matches!(ask, Command::Failed(_) | Command::EndSession);
    if tx.send(ask).await.is_err() || last {
        return ControlFlow::Break(());
    }
    ControlFlow::Continue(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::transport::planner::Next;
    use anyhow::anyhow;
    use crate::transport::wire::write_fod_msg;
    use fod::FodMsg;
    use frame_envelope::unwrap;
    use std::io::Write;
    use std::path::Path;
    use std::time::Duration;
    use wtransport::config::IpBindConfig;
    use wtransport::endpoint::endpoint_side;
    use wtransport::stream::{RecvStream, SendStream};
    use wtransport::{ClientConfig, Endpoint, ServerConfig};
    use tokio_tungstenite::tungstenite;

    /// The server with no stop, for a test whose start fails.
    fn run_server(config: ServeConfig) -> impl Future<Output = Result<()>> {
        super::run_server(config, std::future::pending())
    }

    /// `config` bound, its port read back, and served until the test ends.
    async fn serving(config: ServeConfig) -> (u16, tokio::task::JoinHandle<Result<()>>) {
        let bound = binding_again_while_taken(|| BoundServer::bind(config.clone())).await.expect("bound");
        let port = bound.local_addr().expect("address").port();
        (port, tokio::spawn(bound.serve(std::future::pending())))
    }

    /// Port 0's free UDP number may be one another test holds on TCP, failing `--websocket`'s bind on it.
    async fn binding_again_while_taken<F: Future<Output = Result<BoundServer>>>(mut bind: impl FnMut() -> F) -> Result<BoundServer> {
        let taken = |err: &anyhow::Error| {
            err.chain().any(|cause| cause.downcast_ref::<std::io::Error>().is_some_and(|io| io.kind() == std::io::ErrorKind::AddrInUse))
        };
        for _ in 1..BINDS {
            match bind().await {
                Err(err) if taken(&err) => continue,
                ended => return ended,
            }
        }
        bind().await
    }

    const BINDS: usize = 8;

    type Ws = tokio_tungstenite::WebSocketStream<tokio_rustls::client::TlsStream<tokio::net::TcpStream>>;

    /// A series of `frames` frames and a dev certificate in a temp dir of its own, removed on
    /// drop; the crypto provider installed.
    struct Fixture {
        dir: PathBuf,
        series: PathBuf,
        cert_pem: PathBuf,
        key_pem: PathBuf,
        cert_hash: [u8; 32],
    }

    impl Fixture {
        async fn identity(&self) -> Identity {
            Identity::load_pemfiles(&self.cert_pem, &self.key_pem).await.expect("identity")
        }

        fn new(frames: u32) -> Self {
            static N: std::sync::atomic::AtomicU32 = std::sync::atomic::AtomicU32::new(0);
            let n = N.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
            let dir = std::env::temp_dir().join(format!("wtpacs-test-{}-{n}", std::process::id()));
            std::fs::create_dir_all(&dir).expect("tmpdir");
            let series = write_series(&dir, frames);
            let (cert_pem, key_pem, cert_hash) = write_dev_cert(&dir);
            let _ = rustls::crypto::ring::default_provider().install_default();
            Self { dir, series, cert_pem, key_pem, cert_hash }
        }

        /// A server on a free loopback port: shared streams, every lab flag off.
        fn config(&self) -> ServeConfig {
            ServeConfig {
                wt_port: 0,
                series_path: Some(self.series.clone()),
                root: None,
                cert_pem: self.cert_pem.clone(),
                key_pem: self.key_pem.clone(),
                bind: Some(IpAddr::V4(std::net::Ipv4Addr::LOCALHOST)),
                tuning: TransportTuning::default(),
                admission: AdmissionLimits::default(),
                websocket: false,
                reports: None,
                websocket_behind_proxy: false,
                raw_quic: false,
                allow_origins: Vec::new(),
                list_default: false,
                #[cfg(feature = "lab-levers")]
                lab: LabLevers::default(),
            }
        }
    }

    impl Fixture {
        /// The series copied to `<root>/TOMG/TOMG.sbnd` and garbage at `<root>/TOMG/BAD0.sbnd`; the root.
        fn root(&self) -> PathBuf {
            let study = self.dir.join("root/TOMG");
            std::fs::create_dir_all(&study).expect("study dir");
            std::fs::copy(&self.series, study.join("TOMG.sbnd")).expect("publish");
            std::fs::write(study.join("BAD0.sbnd"), [b'x'; 4096]).expect("garbage");
            self.dir.join("root")
        }

        fn rooted(&self) -> ServeConfig {
            ServeConfig { series_path: None, root: Some(self.root()), ..self.config() }
        }

        /// Under `--root`, `TOMG/TOMG` this fixture's `n` view frames and `TOMG/EXAC` `m` exact ones, its entry `i`
        /// holding `pattern(n + i)`: what a one bundle of `n + m` would serve.
        fn paired(&self, m: u32) -> ServeConfig {
            let root = self.root();
            let n = FrameStore::open(&self.series).expect("the view").frame_count();
            let bodies: Vec<Vec<u8>> = (n..n + m).map(pattern).collect();
            let refs: Vec<&[u8]> = bodies.iter().map(Vec::as_slice).collect();
            series_bundle::write_bundle(&root.join("TOMG/EXAC.sbnd"), format!("{{\"frameCount\":{m}}}").as_bytes(), &refs)
                .expect("write the exact series");
            ServeConfig { series_path: None, root: Some(root), ..self.config() }
        }
    }

    /// The view's series with its exact one named, as the page dials it.
    const PAIRED: &str = "TOMG/TOMG?exact=EXAC";

    /// Each refusal under `--root`, as `(URL path and query, code, reason)`: docs/WIRE.md §Refusing a series.
    const REFUSED: [(&str, u32, &str); 4] = [
        ("TOMG/1.2.3", 1, "bad series name"),
        ("TOMG/TOMH", 2, "series not found"),
        ("TOMG/TOMG?digest=00", 3, "series changed"),
        ("TOMG/BAD0", 4, "series unreadable"),
    ];

    impl Drop for Fixture {
        fn drop(&mut self) {
            std::fs::remove_dir_all(&self.dir).ok();
        }
    }

    /// Records what the loop hands the pipeline: the frame and what follows it.
    struct LoopRecorder {
        store: Arc<FrameStore>,
        seen: Vec<(u32, Next)>,
        fills: u32,
        drained: bool,
    }

    impl FramePipeline for LoopRecorder {
        fn store(&self) -> &Arc<FrameStore> {
            &self.store
        }
        async fn read(&mut self, frame: u32, next: &Next) -> Result<bytes::Bytes> {
            self.fills += u32::from(matches!(next, Next::Fill { first: true, .. }));
            self.seen.push((frame, next.clone()));
            Ok(bytes::Bytes::new())
        }
        async fn write(&mut self, _frame: u32, _body: bytes::Bytes, _served: crate::transport::link::Served) -> Result<()> {
            Ok(())
        }
        async fn refuse(&mut self, _frame: u32, _reason: String) -> Result<()> {
            Ok(())
        }
        async fn finish(&mut self) {
            self.drained = true;
        }
    }

    /// A want arriving while the bound holds ends the wait: its head is begun at once, not
    /// when the old want's bytes drain, and nothing the old want named is begun meanwhile.
    #[tokio::test]
    async fn a_want_arriving_while_the_bound_holds_is_begun_at_once() {
        struct Held {
            store: Arc<FrameStore>,
            seen: Vec<u32>,
            at: Vec<std::time::Instant>,
            last: Option<std::time::Instant>,
        }
        impl FramePipeline for Held {
            fn store(&self) -> &Arc<FrameStore> {
                &self.store
            }
            async fn read(&mut self, frame: u32, _next: &Next) -> Result<bytes::Bytes> {
                self.seen.push(frame);
                self.at.push(std::time::Instant::now());
                self.last = Some(std::time::Instant::now());
                Ok(bytes::Bytes::new())
            }
            async fn write(&mut self, _frame: u32, _body: bytes::Bytes, _served: crate::transport::link::Served) -> Result<()> {
                Ok(())
            }
            async fn refuse(&mut self, _frame: u32, _reason: String) -> Result<()> {
                Ok(())
            }
            async fn finish(&mut self) {}
            fn begin_after(&self) -> Option<Duration> {
                self.last.filter(|at| at.elapsed() < Duration::from_millis(200)).map(|_| Duration::from_millis(1))
            }
        }
        let fx = Fixture::new(10);
        let store = Arc::new(FrameStore::open(&fx.series).expect("open store"));
        let mut held = Held { store, seen: Vec::new(), at: Vec::new(), last: None };
        let (tx, mut rx) = mpsc::channel(ASKS_AHEAD);
        tx.try_send(Command::Want(vec![[0, 3]])).expect("queue the first want");
        tokio::spawn(async move {
            tokio::time::sleep(Duration::from_millis(50)).await;
            tx.send(Command::Want(vec![[9, 9]])).await.expect("send the second want");
        });
        let plan = Planner::new(held.store.frame_count());
        drive(&mut held, &mut rx, plan).await.expect("drive");
        assert_eq!(held.seen, vec![0, 9], "a frame the old want named was begun, or the new want's head was not");
        assert!(held.at[1] - held.at[0] < Duration::from_millis(150), "the new want's head waited for the bound");
    }

    /// A client's `frame_error` is ignored: the reader goes on and the loop is handed nothing.
    /// `docs/WIRE.md` §FoD messages
    #[tokio::test]
    async fn a_clients_frame_error_is_ignored() {
        let (tx, mut rx) = mpsc::channel(ASKS_AHEAD);
        let msg = FodMsg::FrameError { frame_index: 3, reason: "sent by a client".into() };
        assert!(forward(Ok(Some(msg)), &tx).await.is_continue(), "a client's frame_error stopped the reader");
        assert!(rx.try_recv().is_err(), "a client's frame_error reached the loop as an ask");
    }

    /// **The loop's own line.** `Step::Serve`'s `next` reaches `serve`; a fill names one frame
    /// ahead and is counted once. No QUIC — the seam below `serve` is `pipeline.rs`'s.
    /// `docs/adr/disk-access.md`.
    #[tokio::test]
    async fn the_loop_hands_serve_the_frames_the_planner_named() {
        let fx = Fixture::new(4);
        let store = Arc::new(FrameStore::open(&fx.series).expect("open store"));

        let mut rec = LoopRecorder {
            store,
            seen: Vec::new(),
            fills: 0,
            drained: false,
        };
        let (tx, mut rx) = mpsc::channel(ASKS_AHEAD);
        for ask in [Command::Frame(0), Command::Frame(2), Command::Frame(3)] {
            tx.try_send(ask).expect("queue ask");
        }
        drop(tx);
        let plan = Planner::new(rec.store.frame_count());
        drive(&mut rec, &mut rx, plan).await.expect("drive");
        let tiles = |names: &[u32]| Next::Tiles(names.to_vec());
        assert_eq!(
            rec.seen,
            vec![(0, tiles(&[2, 3])), (2, tiles(&[3])), (3, tiles(&[]))],
            "the planner's names did not reach serve"
        );

        let mut rec = LoopRecorder {
            store: Arc::clone(rec.store()),
            seen: Vec::new(),
            fills: 0,
            drained: false,
        };
        let (tx, mut rx) = mpsc::channel(ASKS_AHEAD);
        tx.try_send(Command::Fill { from: 1, to: 3 }).expect("queue fill");
        tx.try_send(Command::EndStream).expect("queue end");
        drop(tx);
        let plan = Planner::new(rec.store.frame_count());
        drive(&mut rec, &mut rx, plan).await.expect("drive fill");
        assert_eq!(rec.fills, 0, "a fill cancelled by EndStream was counted");

        let mut rec = LoopRecorder {
            store: Arc::clone(rec.store()),
            seen: Vec::new(),
            fills: 0,
            drained: false,
        };
        let (tx, mut rx) = mpsc::channel(ASKS_AHEAD);
        tx.try_send(Command::Fill { from: 1, to: 3 }).expect("queue fill");
        drop(tx);
        let plan = Planner::new(rec.store.frame_count());
        drive(&mut rec, &mut rx, plan).await.expect("drive fill");
        let fill = |after, first| Next::Fill { after, first };
        assert_eq!(
            rec.seen,
            vec![(1, fill(Some(2), true)), (2, fill(Some(3), false)), (3, fill(None, false))],
            "a fill did not name one frame ahead"
        );
        assert_eq!(rec.fills, 1, "a fill that served was not counted once");
    }

    /// However the asks end — a reader that failed included — outstanding finishes get their
    /// grace before the loop returns. `docs/WIRE.md` §Stream modes.
    #[tokio::test]
    async fn the_loop_drains_its_finishes_however_the_asks_end() {
        let fx = Fixture::new(2);
        let store = Arc::new(FrameStore::open(&fx.series).expect("open store"));
        let mut rec = LoopRecorder { store, seen: Vec::new(), fills: 0, drained: false };
        let (tx, mut rx) = mpsc::channel(ASKS_AHEAD);
        tx.try_send(Command::Frame(0)).expect("queue ask");
        tx.try_send(Command::Failed(anyhow!("a malformed message"))).expect("queue failure");
        let plan = Planner::new(rec.store.frame_count());
        assert!(drive(&mut rec, &mut rx, plan).await.is_err(), "the failure was swallowed");
        assert!(rec.drained, "a session that ended in error skipped the finishes' grace");
    }

    /// A goodbye that reaches the loop behind a fill ends the session before the fill's next frame.
    /// `docs/WIRE.md` §A goodbye is not an error.
    #[tokio::test]
    async fn a_goodbye_behind_a_fill_ends_it_before_its_next_frame() {
        let fx = Fixture::new(4);
        let store = Arc::new(FrameStore::open(&fx.series).expect("open store"));
        let mut rec = LoopRecorder { store, seen: Vec::new(), fills: 0, drained: false };
        let (tx, mut rx) = mpsc::channel(ASKS_AHEAD);
        tx.try_send(Command::Fill { from: 0, to: 3 }).expect("queue fill");
        assert!(forward(Ok(None), &tx).await.is_break(), "the reader read on after the goodbye");
        let plan = Planner::new(rec.store.frame_count());
        tokio::time::timeout(Duration::from_secs(5), drive(&mut rec, &mut rx, plan))
            .await
            .expect("the goodbye did not end the loop")
            .expect("drive");
        assert!(rec.seen.is_empty(), "the fill served {:?} after the goodbye", rec.seen);
    }

    /// One session served by `handle_incoming` itself, so the test sees what the session ended
    /// with. `client` gets the connection, which stays open until the session has ended unless
    /// `client` closes it.
    async fn one_session<F, Fut>(tuning: TransportTuning, client: F) -> Result<()>
    where
        F: FnOnce(wtransport::Connection) -> Fut,
        Fut: Future<Output = ()>,
    {
        one_session_of(Fixture::new(4), tuning, client).await
    }

    async fn one_session_of<F, Fut>(fx: Fixture, tuning: TransportTuning, client: F) -> Result<()>
    where
        F: FnOnce(wtransport::Connection) -> Fut,
        Fut: Future<Output = ()>,
    {
        let sessions = plain_sessions(&fx.series);
        let config = ServeConfig { tuning, ..fx.config() };
        let identity = Identity::load_pemfiles(&config.cert_pem, &config.key_pem)
            .await
            .expect("identity");
        let (endpoint, _) = build_endpoint(&config, &identity).expect("endpoint");
        let port = endpoint.local_addr().expect("bound").port();
        let server =
            tokio::spawn(async move { handle_incoming(endpoint.accept().await.expect("incoming"), sessions).await });
        let connection = dial(port, fx.cert_hash, "").await;
        client(connection.clone()).await;
        let ended = tokio::time::timeout(Duration::from_secs(10), server)
            .await
            .expect("the session never ended")
            .expect("session task");
        drop(connection);
        ended
    }

    async fn open_control(connection: &wtransport::Connection) -> (SendStream, RecvStream) {
        connection.open_bi().await.expect("open bi").await.expect("bi ready")
    }

    /// Shared streams, nothing recorded.
    fn plain_sessions(series: &Path) -> Sessions {
        Sessions {
            series: Series::One(Arc::new(FrameStore::open(series).expect("open store"))),
            admission: Admission::new(AdmissionLimits::default()),
            read_mode: ReadMode::Auto,
            origins: Origins::SameHost,
            reports: None,
            websocket_behind_proxy: false,
            list_default: false,
            #[cfg(feature = "lab-levers")]
            lab: SessionLevers::default(),
            #[cfg(feature = "telemetry")]
            taps: Arc::new(|| None),
        }
    }

    /// **A goodbye is not an error.** A session ends with the client closing it, and that is a normal end, not a WARN. `docs/WIRE.md` §FoD messages.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_client_that_closes_after_its_frames_ends_its_session_cleanly() {
        let ended = one_session(TransportTuning::default(), |connection| async move {
            let (mut control, _recv) = open_control(&connection).await;
            control
                .write_all(&fod::encode_fod_msg(&FodMsg::RequestFrame { frame: 1 }).unwrap())
                .await
                .expect("ask");
            let mut media = connection.accept_uni().await.expect("accept media uni");
            let (idx, _) = tokio::time::timeout(Duration::from_secs(10), read_envelope(&mut media))
                .await
                .expect("frame never arrived");
            assert_eq!(idx, 1);
            connection.close(0u32.into(), b"done");
        })
        .await;
        assert!(ended.is_ok(), "a client's close ended its session as {ended:?}");
    }

    /// **A client that stops a frame's stream has not ended its session.** The stream is that
    /// frame's alone, so the next ask is still served, and the close after it is a goodbye.
    /// `docs/WIRE.md` §FoD messages.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_client_that_stops_a_frames_stream_is_still_served() {
        let ended = one_session(TransportTuning::default(), |connection| async move {
            let (mut control, _recv) = open_control(&connection).await;
            let ask = |frame| fod::encode_fod_msg(&FodMsg::RequestFrame { frame }).unwrap();
            control.write_all(&ask(0)).await.expect("ask");
            let media = connection.accept_uni().await.expect("accept frame 0's uni");
            drop(media);
            tokio::time::sleep(Duration::from_millis(200)).await;
            control.write_all(&ask(1)).await.expect("ask");
            let (idx, _) = tokio::time::timeout(Duration::from_secs(10), Frames(connection.clone()).next())
                .await
                .expect("the ask after a stopped stream was not served");
            assert_eq!(idx, 1);
        })
        .await;
        assert!(ended.is_ok(), "a stopped frame's stream ended the session as {ended:?}");
    }

    /// **A stop on a frame's stream mid-write declines that frame alone.** Frame 0 outgrows the
    /// client's stream window, so the server is still writing it when the client stops it: the fill
    /// goes on to frames 1 and 2, frame 0 asked again comes whole, and the close is a goodbye.
    /// `docs/WIRE.md` §FoD messages.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_stop_mid_write_skips_that_frame_and_the_session_serves_on() {
        let mut fx = Fixture::new(1);
        let big = vec![7u8; 8 << 20];
        let (one, two) = (pattern(1), pattern(2));
        fx.series = fx.dir.join("big.sbnd");
        series_bundle::write_bundle(&fx.series, br#"{"frameCount":3}"#, &[&big[..], &one[..], &two[..]])
            .expect("write series");
        let ended = one_session_of(fx, TransportTuning::default(), |connection| async move {
            let (mut control, _recv) = open_control(&connection).await;
            let fill = FodMsg::StreamFrames { from: 0, to: 2 };
            control.write_all(&fod::encode_fod_msg(&fill).unwrap()).await.expect("fill");
            let mut media = connection.accept_uni().await.expect("accept frame 0's uni");
            let mut head = [0u8; 8];
            read_exact(&mut media, &mut head).await;
            assert_eq!(u32::from_be_bytes(head[4..].try_into().unwrap()), 0);
            media.quic_stream_mut().stop(0u32.into()).expect("stop frame 0");
            let mut frames = Frames(connection.clone());
            let after = tokio::time::timeout(Duration::from_secs(10), frames.whole(2)).await;
            assert_eq!(after.expect("the fill did not go on past the stopped frame"), vec![1, 2]);
            let ask = FodMsg::RequestFrame { frame: 0 };
            control.write_all(&fod::encode_fod_msg(&ask).unwrap()).await.expect("ask");
            let (idx, codestream) = tokio::time::timeout(Duration::from_secs(10), frames.next())
                .await
                .expect("the ask after a stopped frame was not served");
            assert_eq!((idx, codestream.len()), (0, big.len()));
            connection.close(0u32.into(), b"done");
        })
        .await;
        assert!(ended.is_ok(), "a stop mid-write ended the session as {ended:?}");
    }

    /// **A stop on the control stream is still a goodbye.** The refusal the server writes there
    /// fails as stopped and ends the session at INFO, with no close from the client.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_stop_on_the_control_stream_ends_the_session_cleanly() {
        let ended = one_session(TransportTuning::default(), |connection| async move {
            let (mut control, mut recv) = open_control(&connection).await;
            recv.quic_stream_mut().stop(0u32.into()).expect("stop control");
            let out_of_range = FodMsg::RequestFrame { frame: 99 };
            control.write_all(&fod::encode_fod_msg(&out_of_range).unwrap()).await.expect("ask");
            // Held open until the session ends: dropping it would finish it, a goodbye of its own.
            tokio::time::timeout(Duration::from_secs(5), connection.closed())
                .await
                .expect("a stop on the control stream did not end the session");
            drop((control, recv));
        })
        .await;
        assert!(ended.is_ok(), "a stop on the control stream ended the session as {ended:?}");
    }

    /// A message the server cannot read still ends the session in error, a goodbye or not.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_malformed_ask_ends_its_session_in_error() {
        let ended = one_session(TransportTuning::default(), |connection| async move {
            let (mut control, _recv) = open_control(&connection).await;
            let mut bytes = 5u32.to_le_bytes().to_vec();
            bytes.extend_from_slice(b"xxxxx");
            control.write_all(&bytes).await.expect("write");
        })
        .await;
        assert!(ended.is_err(), "a malformed ask ended its session cleanly");
    }

    /// A peer that goes silent until the connection times out has not said goodbye.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_session_that_times_out_ends_in_error() {
        let idle = TransportTuning { max_idle_timeout_ms: Some(300), ..TransportTuning::default() };
        let ended = one_session(idle, |connection| async move {
            let (control, _recv) = open_control(&connection).await;
            // Held open past the timeout: dropping it would finish it, which is a goodbye.
            tokio::time::sleep(Duration::from_secs(1)).await;
            drop(control);
        })
        .await;
        assert!(ended.is_err(), "a timed-out session ended cleanly");
    }

    /// A client that finishes its control stream between messages has said goodbye too.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_client_that_finishes_its_control_stream_ends_its_session_cleanly() {
        let ended = one_session(TransportTuning::default(), |connection| async move {
            let (mut control, _recv) = open_control(&connection).await;
            control.finish().await.expect("finish");
        })
        .await;
        assert!(ended.is_ok(), "a FIN between messages ended the session as {ended:?}");
    }

    /// A client that dials and goes before opening its control stream has said goodbye too: a
    /// close during session setup is classified like one during serving.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_client_that_closes_right_after_the_accept_ends_cleanly() {
        let ended = one_session(TransportTuning::default(), |connection| async move {
            connection.close(0u32.into(), b"gone");
        })
        .await;
        assert!(ended.is_ok(), "a close during setup ended the session as {ended:?}");
    }

    /// A native client that closes before its control stream ends its raw QUIC session cleanly,
    /// as a browser's does: the close arrives as quinn's error, not wtransport's.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_raw_session_closed_before_its_control_stream_ends_cleanly() {
        let fx = Fixture::new(1);
        let (config, sessions) = (ServeConfig { raw_quic: true, ..fx.config() }, plain_sessions(&fx.series));
        let identity = Identity::load_pemfiles(&config.cert_pem, &config.key_pem).await.expect("identity");
        let (endpoint, _) = build_endpoint(&config, &identity).expect("endpoint");
        let port = endpoint.local_addr().expect("bound").port();
        let server = tokio::spawn(async move { handle_incoming(endpoint.accept().await.expect("incoming"), sessions).await });
        let connection = dial_raw(&fx, port).await.expect("raw QUIC");
        connection.close(0u32.into(), b"gone");
        let ended = tokio::time::timeout(Duration::from_secs(10), server).await.expect("never ended").expect("task");
        assert!(ended.is_ok(), "a close before the control stream ended the raw session as {ended:?}");
    }

    /// **Under `--root` a raw QUIC session, which names no series, is closed as a bad series name**,
    /// with the code and reason a WebTransport session gets for one.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn under_root_a_raw_session_is_refused_as_a_bad_series_name() {
        let fx = Fixture::new(1);
        let (port, server) = serving(ServeConfig { raw_quic: true, ..fx.rooted() }).await;
        against(server, async {
            let connection = dial_raw(&fx, port).await.expect("raw QUIC");
            let closed = tokio::time::timeout(Duration::from_secs(5), connection.closed()).await.expect("never closed");
            let (code, reason) = (REFUSED[0].1, REFUSED[0].2);
            assert!(
                matches!(&closed, quinn::ConnectionError::ApplicationClosed(close)
                    if close.error_code == quinn::VarInt::from_u32(code) && &close.reason[..] == reason.as_bytes()),
                "the raw client saw {closed:?}"
            );
        })
        .await;
    }

    /// **The default server does not offer `wt-pacs/1`**: a client offering only it is refused in the
    /// handshake with `no_application_protocol`, 0x178, as for any ALPN the server does not speak.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn the_default_server_refuses_the_native_alpn() {
        let fx = Fixture::new(1);
        let (port, server) = serving(fx.config()).await;
        against(server, async {
            let refused = tokio::time::timeout(Duration::from_secs(5), dial_raw(&fx, port)).await.expect("never answered");
            assert!(
                matches!(&refused, Err(quinn::ConnectionError::ConnectionClosed(close))
                    if u64::from(close.error_code) == 0x178),
                "the default server answered the native ALPN with {refused:?}"
            );
        })
        .await;
    }

    /// **`--port 0` is bound before it serves and its address read back**: the first dial of that address,
    /// a WebTransport session, is answered with no probe or retry, and under `--websocket` the TCP listener
    /// holds the same port.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_server_on_port_zero_is_dialled_at_the_address_it_reads_back() {
        let fx = Fixture::new(1);
        let config = ServeConfig { wt_port: 0, websocket: true, ..fx.config() };
        let bound = binding_again_while_taken(|| BoundServer::bind(config.clone())).await.expect("bound");
        let addr = bound.local_addr().expect("address");
        assert_ne!(addr.port(), 0, "the address read back is the asked one");
        let server = tokio::spawn(bound.serve(std::future::pending()));
        against(server, async {
            let endpoint = client(pinned(fx.cert_hash));
            let session = tokio::time::timeout(Duration::from_secs(5), endpoint.connect(format!("https://{addr}/")));
            session.await.expect("never answered").expect("the first dial was refused");
            let tcp = tokio::time::timeout(Duration::from_secs(5), tokio::net::TcpStream::connect(addr)).await;
            tcp.expect("never answered").expect("no TCP listener on the bound port");
        })
        .await;
    }

    /// A raw QUIC dial of the server on `port`, offering `wt-pacs/1` alone.
    async fn dial_raw(fx: &Fixture, port: u16) -> Result<quinn::Connection, quinn::ConnectionError> {
        let client = quinn::Endpoint::client("127.0.0.1:0".parse().unwrap()).expect("client");
        dial_raw_from(&client, fx, SocketAddr::from(([127, 0, 0, 1], port))).await
    }

    async fn dial_raw_from(client: &quinn::Endpoint, fx: &Fixture, server: SocketAddr) -> Result<quinn::Connection, quinn::ConnectionError> {
        use wtransport::tls::client::{build_default_tls_config, ServerHashVerification};
        let pin = ServerHashVerification::new([wtransport::tls::Sha256Digest::new(fx.cert_hash)]);
        let mut tls = build_default_tls_config(Arc::new(rustls::RootCertStore::empty()), Some(Arc::new(pin)));
        tls.alpn_protocols = vec![NATIVE_ALPN.to_vec()];
        let quic = quinn::ClientConfig::new(Arc::new(quinn::crypto::rustls::QuicClientConfig::try_from(tls).expect("tls")));
        client.connect_with(quic, server, "localhost").expect("dial").await
    }

    /// **An IPv4 client whose port alone changes keeps the server's congestion window**, as RFC 9000 §9.4 allows
    /// for a NAT rebinding: on an IPv4 socket, and on the dual-stack socket the server binds by default, where the
    /// client's address arrives IPv4-mapped. `docs/transport/evidence/port-only-change.md`.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn an_ipv4_clients_port_change_keeps_the_congestion_window() {
        for listener in [Listener::Ipv4, Listener::EmulatedDualStack] {
            assert_kept(listener, paths_across_a_move(listener, LOOPBACK_V4, LOOPBACK_V4).await);
        }
    }

    /// **An IPv4 client that moves to a new IP address gets a fresh congestion window**, on either socket: only a
    /// port-only change may keep it (RFC 9000 §9.4).
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn an_ipv4_clients_new_address_resets_the_congestion_window() {
        for listener in [Listener::Ipv4, Listener::EmulatedDualStack] {
            assert_reset(listener, paths_across_a_move(listener, LOOPBACK_V4, SECOND_V4).await);
        }
    }

    /// **On the real `[::]` socket the server binds by default, an IPv4 client's port-only change keeps the window**:
    /// the emulation's claim, held against the kernel's IPv4-mapped addresses.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    #[ignore = "needs IPv6: docs/transport/evidence/port-only-change.md"]
    async fn on_a_real_dual_stack_socket_an_ipv4_clients_port_change_keeps_the_window() {
        assert_kept(Listener::DualStack, paths_across_a_move(Listener::DualStack, LOOPBACK_V4, LOOPBACK_V4).await);
    }

    /// **On the real `[::]` socket, an IPv4 client's move to a new address resets the window.**
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    #[ignore = "needs IPv6: docs/transport/evidence/port-only-change.md"]
    async fn on_a_real_dual_stack_socket_an_ipv4_clients_new_address_resets_the_window() {
        assert_reset(Listener::DualStack, paths_across_a_move(Listener::DualStack, LOOPBACK_V4, SECOND_V4).await);
    }

    /// **An IPv6 client's port-only change resets the window**: quinn keeps path state across a port-only change
    /// for IPv4 peers alone, which RFC 9000 §9.4 allows. `docs/transport/evidence/port-only-change.md` §IPv6.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    #[ignore = "needs IPv6: docs/transport/evidence/port-only-change.md"]
    async fn an_ipv6_clients_port_change_resets_the_window() {
        assert_reset(Listener::DualStack, paths_across_a_move(Listener::DualStack, LOOPBACK_V6, LOOPBACK_V6).await);
    }

    /// **An IPv6 client that moves to a new IPv6 address gets a fresh window.**
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    #[ignore = "needs IPv6 and SECOND_V6 on lo: docs/transport/evidence/port-only-change.md"]
    async fn an_ipv6_clients_new_address_resets_the_window() {
        assert_reset(Listener::DualStack, paths_across_a_move(Listener::DualStack, LOOPBACK_V6, SECOND_V6).await);
    }

    /// **A connection's unsent stream bytes are those written and not yet sent once**: a write counts whole until
    /// the connection runs, and once the peer has read it all, nothing the stream holds counts, though the stream is
    /// still open. On one thread, so the connection sends nothing between the write and the reading.
    #[tokio::test(flavor = "current_thread")]
    async fn unsent_stream_bytes_are_those_written_and_not_yet_sent() {
        const WRITTEN: usize = 100_000;
        let fx = Fixture::new(1);
        let config = ServeConfig { raw_quic: true, ..fx.config() };
        let identity = fx.identity().await;
        let (endpoint, _) = build_endpoint(&config, &identity).expect("endpoint");
        let port = endpoint.local_addr().expect("bound").port();
        let (read_all, all_read) = tokio::sync::oneshot::channel();
        let server = tokio::spawn(async move {
            let connection = endpoint.accept().await.expect("incoming").await.expect("handshake");
            let mut uni = connection.accept_uni().await.expect("uni");
            let mut got = vec![0u8; WRITTEN];
            uni.read_exact(&mut got).await.expect("read");
            read_all.send(()).expect("signal");
            connection.closed().await;
        });
        let client = dial_raw(&fx, port).await.expect("dial");
        let mut uni = client.open_uni().await.expect("open uni");
        let before = client.unsent_stream_bytes();
        uni.write_all(&[7u8; WRITTEN]).await.expect("write");
        assert_eq!(client.unsent_stream_bytes() - before, WRITTEN as u64, "a write not yet sent was not counted whole");
        all_read.await.expect("the server never read the write");
        assert_eq!(client.unsent_stream_bytes(), 0, "bytes the peer has read still count as unsent");
        client.close(0u32.into(), b"done");
        drop(uni);
        server.await.expect("server task");
    }

    const LOOPBACK_V4: IpAddr = IpAddr::V4(Ipv4Addr::LOCALHOST);
    const SECOND_V4: IpAddr = IpAddr::V4(Ipv4Addr::new(127, 0, 0, 2));
    const LOOPBACK_V6: IpAddr = IpAddr::V6(Ipv6Addr::LOCALHOST);
    /// Not on `lo` by default: the IPv6 workflow adds it.
    const SECOND_V6: IpAddr = IpAddr::V6(Ipv6Addr::new(0xfd00, 0, 0, 0, 0, 0, 0, 2));

    /// The socket the server listens on in a move test.
    #[derive(Clone, Copy, Debug, PartialEq)]
    enum Listener {
        Ipv4,
        EmulatedDualStack,
        DualStack,
    }

    fn assert_kept(listener: Listener, [initial, before, after]: [quinn::PathStats; 3]) {
        eprintln!("{listener:?} port-only: cwnd initial {} before {} after {}", initial.cwnd, before.cwnd, after.cwnd);
        assert!(before.cwnd > initial.cwnd, "{listener:?}: the transfer never grew the window");
        assert!(after.cwnd >= before.cwnd, "{listener:?}: the port change reset the window from {} to {}", before.cwnd, after.cwnd);
    }

    fn assert_reset(listener: Listener, [initial, before, after]: [quinn::PathStats; 3]) {
        eprintln!("{listener:?} reset: cwnd initial {} before {} after {}", initial.cwnd, before.cwnd, after.cwnd);
        assert!(before.cwnd > initial.cwnd, "{listener:?}: the transfer never grew the window");
        assert_eq!(after.cwnd, initial.cwnd, "{listener:?}: the move kept the window");
    }

    /// The server's path at the handshake, after an 8 MiB transfer to a client on `from`, and after the client's
    /// endpoint moves to a new port on `to` with nothing in flight. Cubic, whose window only a loss shrinks, so a
    /// reset shows.
    async fn paths_across_a_move(listener: Listener, from: IpAddr, to: IpAddr) -> [quinn::PathStats; 3] {
        let fx = Fixture::new(1);
        let tuning = TransportTuning { congestion: crate::transport::Congestion::Cubic, ..TransportTuning::default() };
        let bind = if listener == Listener::DualStack { None } else { Some(LOOPBACK_V4) };
        let config = ServeConfig { raw_quic: true, tuning, bind, ..fx.config() };
        let identity = Identity::load_pemfiles(&config.cert_pem, &config.key_pem).await.expect("identity");
        let (endpoint, label) = build_endpoint(&config, &identity).expect("endpoint");
        if listener == Listener::DualStack {
            assert_eq!(label, "[::] dual-stack", "the server fell back from [::]");
        }
        if listener == Listener::EmulatedDualStack {
            let socket = quinn::Runtime::wrap_udp_socket(&quinn::TokioRuntime, std::net::UdpSocket::bind("127.0.0.1:0").expect("bind"));
            endpoint.rebind_abstract(Arc::new(DualStackView(socket.expect("socket")))).expect("rebind");
        }
        let port = endpoint.local_addr().expect("bound").port();
        let accepted = tokio::spawn(async move {
            let server = endpoint.accept().await.expect("incoming").await.expect("handshake");
            (endpoint, server)
        });
        let client = quinn::Endpoint::client(SocketAddr::new(from, 0)).expect("client");
        let server_ip = if from.is_ipv4() { LOOPBACK_V4 } else { LOOPBACK_V6 };
        let connection = dial_raw_from(&client, &fx, SocketAddr::new(server_ip, port)).await.expect("raw QUIC");
        let (_endpoint, server) = accepted.await.expect("accept task");
        assert_eq!(server.remote_address().is_ipv6(), listener != Listener::Ipv4, "the client arrived as {}", server.remote_address());
        let initial = server.stats().path;

        let sent = {
            let server = server.clone();
            tokio::spawn(async move {
                let mut send = server.open_uni().await.expect("open uni");
                send.write_all(&vec![0u8; 8 << 20]).await.expect("write");
                send.finish().expect("finish");
                send.stopped().await.expect("acknowledged");
            })
        };
        let mut recv = connection.accept_uni().await.expect("accept uni");
        recv.read_to_end(16 << 20).await.expect("read");
        sent.await.expect("send task");
        let before = server.stats().path;

        let old = server.remote_address();
        client.rebind(std::net::UdpSocket::bind((to, 0)).expect("new port")).expect("rebind");
        tokio::time::timeout(Duration::from_secs(5), async {
            while server.remote_address() == old {
                tokio::time::sleep(Duration::from_millis(10)).await;
            }
        })
        .await
        .expect("the server never saw the new port");
        eprintln!("{listener:?}: {old} -> {}", server.remote_address());
        tokio::time::sleep(Duration::from_millis(100)).await;
        let after = server.stats().path;
        connection.close(0u32.into(), b"done");
        [initial, before, after]
    }

    /// ACKs a quinn client sends while it receives 8 MiB from a `bbr` server built with `peer_ack_every`.
    async fn client_acks_over_8_mib(peer_ack_every: Option<u64>) -> u64 {
        let fx = Fixture::new(1);
        let congestion = crate::transport::Congestion::Bbr;
        let tuning = TransportTuning { peer_ack_every, congestion, ..TransportTuning::default() };
        let config = ServeConfig { raw_quic: true, tuning, bind: Some(LOOPBACK_V4), ..fx.config() };
        let identity = Identity::load_pemfiles(&config.cert_pem, &config.key_pem).await.expect("identity");
        let (endpoint, _) = build_endpoint(&config, &identity).expect("endpoint");
        let port = endpoint.local_addr().expect("bound").port();
        let sent = tokio::spawn(async move {
            let server = endpoint.accept().await.expect("incoming").await.expect("handshake");
            let mut send = server.open_uni().await.expect("open uni");
            send.write_all(&vec![0u8; 8 << 20]).await.expect("write");
            send.finish().expect("finish");
            send.stopped().await.expect("acknowledged");
            endpoint
        });
        let client = quinn::Endpoint::client(SocketAddr::new(LOOPBACK_V4, 0)).expect("client");
        let connection = dial_raw_from(&client, &fx, SocketAddr::new(LOOPBACK_V4, port)).await.expect("raw QUIC");
        let mut recv = connection.accept_uni().await.expect("accept uni");
        recv.read_to_end(16 << 20).await.expect("read");
        let _endpoint = sent.await.expect("send task");
        let acks = connection.stats().frame_tx.acks;
        connection.close(0u32.into(), b"done");
        acks
    }

    /// `peer_ack_every: 10` reaches a quinn peer as ACK_FREQUENCY: under a paced sender (`bbr`) it ACKs at most a
    /// third as often as at its default of one ACK in 2 (one in 10 would be a fifth). Under the default `cubic-restart`
    /// the client already ACKs about once in 10 on loopback, so the claim is not testable there.
    #[tokio::test]
    async fn peer_ack_every_ten_cuts_a_quinn_client_s_acks() {
        let (every_two, every_ten) = (client_acks_over_8_mib(None).await, client_acks_over_8_mib(Some(10)).await);
        eprintln!("client ACKs over 8 MiB: default {every_two}, peer_ack_every=10 {every_ten}");
        assert!(every_ten * 3 <= every_two, "default {every_two}, peer_ack_every=10 {every_ten}");
    }

    /// An IPv4 socket seen as a dual-stack IPv6 one, `[::]` with `IPV6_V6ONLY` off, for hosts without IPv6: every
    /// peer's address IPv4-mapped (ipv6(7)), which quinn-udp passes on unmapped.
    #[derive(Debug)]
    struct DualStackView(Arc<dyn quinn::AsyncUdpSocket>);

    impl quinn::AsyncUdpSocket for DualStackView {
        fn create_io_poller(self: Arc<Self>) -> std::pin::Pin<Box<dyn quinn::UdpPoller>> {
            self.0.clone().create_io_poller()
        }

        fn try_send(&self, transmit: &quinn::udp::Transmit) -> std::io::Result<()> {
            let ip = match transmit.destination.ip() {
                IpAddr::V6(ip) => ip.to_ipv4_mapped().expect("an IPv4 peer").into(),
                IpAddr::V4(_) => panic!("quinn sent to an unmapped IPv4 address from a dual-stack socket"),
            };
            self.0.try_send(&quinn::udp::Transmit { destination: SocketAddr::new(ip, transmit.destination.port()), ..transmit.clone() })
        }

        fn poll_recv(
            &self,
            cx: &mut std::task::Context,
            bufs: &mut [std::io::IoSliceMut<'_>],
            meta: &mut [quinn::udp::RecvMeta],
        ) -> std::task::Poll<std::io::Result<usize>> {
            let polled = self.0.poll_recv(cx, bufs, meta);
            if let std::task::Poll::Ready(Ok(n)) = polled {
                for m in &mut meta[..n] {
                    if let IpAddr::V4(ip) = m.addr.ip() {
                        m.addr = SocketAddr::new(ip.to_ipv6_mapped().into(), m.addr.port());
                    }
                }
            }
            polled
        }

        fn local_addr(&self) -> std::io::Result<SocketAddr> {
            Ok(SocketAddr::new(Ipv6Addr::UNSPECIFIED.into(), self.0.local_addr()?.port()))
        }

        fn max_transmit_segments(&self) -> usize {
            self.0.max_transmit_segments()
        }

        fn max_receive_segments(&self) -> usize {
            self.0.max_receive_segments()
        }

        fn may_fragment(&self) -> bool {
            self.0.may_fragment()
        }
    }

    /// A WebSocket client's Close is a goodbye too. `docs/WIRE.md` §The WebSocket mapping.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_websocket_close_ends_its_session_cleanly() {
        use futures_util::{SinkExt, StreamExt};
        use tokio_tungstenite::tungstenite::protocol::frame::coding::CloseCode;
        use tokio_tungstenite::tungstenite::protocol::CloseFrame;
        use tokio_tungstenite::tungstenite::Message;

        let ended = ws_session(|mut ws| async move {
            let ask = serde_json::to_string(&FodMsg::RequestFrame { frame: 1 }).unwrap();
            ws.send(Message::text(ask)).await.expect("ask");
            let (want, mut got) = (8 + pattern(1).len(), 0);
            while got < want {
                let msg = tokio::time::timeout(Duration::from_secs(10), ws.next())
                    .await
                    .expect("the frame stalled")
                    .expect("socket ended")
                    .expect("read");
                got += msg.into_data().len();
            }
            ws.close(Some(CloseFrame { code: CloseCode::Normal, reason: "".into() }))
                .await
                .expect("close");
        })
        .await;
        assert!(ended.is_ok(), "a WebSocket Close ended its session as {ended:?}");
    }

    /// A Close that lands mid-fill is read between two frames, not once the writer's budget of
    /// socket writes is spent (41 of these frames): no more than two start after it. One
    /// thread, so the order is the scheduler's alone. `docs/WIRE.md` §The WebSocket mapping.
    #[tokio::test(flavor = "current_thread")]
    async fn a_websocket_close_mid_fill_is_read_within_a_frame() {
        use futures_util::{SinkExt, StreamExt};
        use tokio_tungstenite::tungstenite::Message;

        const FRAMES: u32 = 120;
        const HEAD: usize = 8;
        const AT_MOST: usize = 2;
        use std::sync::atomic::{AtomicUsize, Ordering};
        let after_close = Arc::new(AtomicUsize::new(0));
        let counted = Arc::clone(&after_close);
        let ended = ws_session_over(FRAMES, |mut ws| async move {
            let fill = FodMsg::StreamFrames { from: 0, to: FRAMES - 1 };
            ws.send(Message::text(serde_json::to_string(&fill).unwrap())).await.expect("ask");
            let mut started = 0;
            while started < 4 {
                let msg = ws.next().await.expect("socket ended").expect("read");
                started += usize::from(msg.len() == HEAD);
            }
            ws.close(None).await.expect("close");
            while let Ok(Some(Ok(msg))) = tokio::time::timeout(Duration::from_secs(10), ws.next()).await {
                counted.fetch_add(usize::from(msg.is_binary() && msg.len() == HEAD), Ordering::Relaxed);
            }
        })
        .await;
        assert!(ended.is_ok(), "the Close ended its session as {ended:?}");
        let started_after_close = after_close.load(Ordering::Relaxed);
        assert!(started_after_close <= AT_MOST, "{started_after_close} of {FRAMES} frames started after the Close");
    }

    /// A session the server ends sends the client a Close frame, not a bare TCP teardown, so a
    /// client can tell an end from a broken link; here it ends on the retired `end_session`,
    /// refused by name. `docs/WIRE.md` §The WebSocket mapping.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_websocket_session_ends_with_a_close_frame() {
        use futures_util::{SinkExt, StreamExt};
        use tokio_tungstenite::tungstenite::Message;

        let ended = ws_session(|mut ws| async move {
            ws.send(Message::text(r#"{"op":"end_session"}"#)).await.expect("end_session");
            let last = tokio::time::timeout(Duration::from_secs(10), ws.next())
                .await
                .expect("the session never ended");
            assert!(
                matches!(last, Some(Ok(Message::Close(_)))),
                "the session ended without a Close frame: {last:?}"
            );
        })
        .await;
        let err = format!("{:#}", ended.expect_err("the retired end_session was taken"));
        assert!(err.contains("end_session"), "refused without its name: {err}");
    }

    /// A WebSocket frame announcing more than `MAX_FOD_LEN` ends the session at its header, before
    /// the server reserves room for its payload. `docs/WIRE.md` §The WebSocket mapping
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_websocket_frame_over_the_cap_is_refused_at_its_header() {
        use fod::MAX_FOD_LEN;
        use futures_util::StreamExt;
        use tokio::io::AsyncWriteExt;

        let ended = ws_session(|mut ws| async move {
            // A masked text frame's header with a 64-bit length; its payload is never sent.
            let mut head = vec![0x81, 0xFF];
            head.extend_from_slice(&(MAX_FOD_LEN as u64 + 1).to_be_bytes());
            head.extend_from_slice(&[0; 4]);
            ws.get_mut().write_all(&head).await.expect("header");
            ws.get_mut().flush().await.expect("flush");
            let answer = tokio::time::timeout(Duration::from_secs(3), ws.next()).await;
            assert!(answer.is_ok(), "the server waited for the payload of an over-long frame");
        })
        .await;
        assert!(ended.is_err(), "an over-long frame ended the session as {ended:?}");
    }

    /// One WebSocket session served by `websocket::connection` on a two-frame series; `client`
    /// gets the upgraded socket, and the result is what the session ended with.
    async fn ws_session<F, Fut>(client: F) -> Result<()>
    where
        F: FnOnce(Ws) -> Fut,
        Fut: Future<Output = ()>,
    {
        ws_session_over(2, client).await
    }

    async fn ws_session_over<F, Fut>(frames: u32, client: F) -> Result<()>
    where
        F: FnOnce(Ws) -> Fut,
        Fut: Future<Output = ()>,
    {
        let fx = Fixture::new(frames);
        let sessions = plain_sessions(&fx.series);
        let localhost = Some(IpAddr::V4(std::net::Ipv4Addr::LOCALHOST));
        let (listener, tls) =
            websocket::bind(localhost, 0, &fx.identity().await).expect("bind");
        let port = listener.local_addr().expect("addr").port();
        let server = tokio::spawn(async move {
            let (tcp, peer) = listener.accept().await.expect("accept");
            websocket::connection(tcp, peer.ip(), tls, sessions).await
        });
        client(ws_dial(port, &fx.cert_pem, "").await).await;
        tokio::time::timeout(Duration::from_secs(10), server)
            .await
            .expect("the session never ended")
            .expect("session task")
    }

    /// An opening ask is taken only whole and in range: each end of a fill is a frame number, the
    /// range is one the planner would serve, and anything else is ignored rather than widened.
    #[test]
    fn an_opening_ask_is_taken_only_whole_and_in_range() {
        for (path, want) in [
            ("/?ask=fill:0-3", Some("Fill { from: 0, to: 3 }")),
            ("/?x=1&ask=fill:2-2", Some("Fill { from: 2, to: 2 }")),
            ("/?ask=frame:2", None),
            ("/?ask=fill:abc-xyz", None),
            ("/?ask=fill:-", None),
            ("/?ask=fill:3-x", None),
            ("/?ask=fill:7-3", None),
            ("/?ask=fill:99-", None),
            ("/?ask=fill:3-6", None),
            ("/?ask=frame:6", None),
            ("/?ask=frame:x", None),
            ("/", None),
        ] {
            let got = parse_opening_ask(path, 6).map(|ask| format!("{ask:?}"));
            assert_eq!(got.as_deref(), want, "{path}");
        }
    }

    /// A series of `frames` frames, each a different length and pattern, so a batch served
    /// out of the wrong window or the wrong order cannot pass.
    fn write_series(dir: &Path, frames: u32) -> PathBuf {
        let bodies: Vec<Vec<u8>> = (0..frames).map(pattern).collect();
        let refs: Vec<&[u8]> = bodies.iter().map(|b| b.as_slice()).collect();
        let path = dir.join("batch.sbnd");
        series_bundle::write_bundle(
            &path,
            format!("{{\"frameCount\":{frames}}}").as_bytes(),
            &refs,
        )
        .expect("write series");
        path
    }

    /// Longer than `TEST_CHUNK`, so a frame assembled from misplaced chunks cannot match.
    fn pattern(idx: u32) -> Vec<u8> {
        let len = crate::media::frame_store::TEST_CHUNK as u32 + 1 + idx * 997;
        (0..len)
            .map(|b| (b.wrapping_mul(31).wrapping_add(idx.wrapping_mul(7)) % 251) as u8)
            .collect()
    }

    /// A cert the client can pin by hash, the way a browser does — P-256 and under two
    /// weeks, which is what `with_server_certificate_hashes` will accept.
    fn write_dev_cert(dir: &Path) -> (PathBuf, PathBuf, [u8; 32]) {
        use sha2::{Digest, Sha256};
        let now = time::OffsetDateTime::now_utc();
        let key = rcgen::KeyPair::generate_for(&rcgen::PKCS_ECDSA_P256_SHA256).expect("key");
        let mut params =
            rcgen::CertificateParams::new(vec!["localhost".to_string()]).expect("params");
        params.subject_alt_names = vec![
            rcgen::SanType::DnsName("localhost".try_into().unwrap()),
            rcgen::SanType::IpAddress(IpAddr::V4(std::net::Ipv4Addr::LOCALHOST)),
        ];
        params.not_before = now - time::Duration::hours(1);
        params.not_after = now + time::Duration::days(7);
        let cert = params.self_signed(&key).expect("self-signed");

        let (cert_path, key_path) = (dir.join("cert.pem"), dir.join("key.pem"));
        std::fs::File::create(&cert_path)
            .and_then(|mut f| f.write_all(cert.pem().as_bytes()))
            .expect("cert pem");
        std::fs::File::create(&key_path)
            .and_then(|mut f| f.write_all(key.serialize_pem().as_bytes()))
            .expect("key pem");
        (cert_path, key_path, Sha256::digest(cert.der()).into())
    }

    /// A client that pins the server's certificate by hash, the way a browser does.
    fn pinned(cert_hash: [u8; 32]) -> ClientConfig {
        ClientConfig::builder()
            .with_bind_config(IpBindConfig::InAddrAnyV4)
            .with_server_certificate_hashes([wtransport::tls::Sha256Digest::new(cert_hash)])
            .build()
    }

    /// As [`pinned`], with ALPN entries the server ignores pushing the ClientHello past one
    /// datagram, as Firefox's is.
    fn long_hello(cert_hash: [u8; 32]) -> ClientConfig {
        let mut tls = wtransport::tls::client::build_default_tls_config(
            Arc::new(rustls::RootCertStore::empty()),
            Some(Arc::new(wtransport::tls::client::ServerHashVerification::new([
                wtransport::tls::Sha256Digest::new(cert_hash),
            ]))),
        );
        tls.alpn_protocols.extend((0..6u8).map(|i| vec![b'x' + i; 250]));
        ClientConfig::builder().with_bind_config(IpBindConfig::InAddrAnyV4).with_custom_tls(tls).build()
    }

    fn client(config: ClientConfig) -> Endpoint<endpoint_side::Client> {
        Endpoint::client(config).expect("client endpoint")
    }

    /// A bare QUIC client, for a test that dials a relay by address; `initial_rtt` sets when it
    /// first repeats its Initial.
    fn quinn_client(config: &ClientConfig, initial_rtt: Option<Duration>) -> wtransport::quinn::Endpoint {
        let mut quic = config.quic_config().clone();
        if let Some(rtt) = initial_rtt {
            let mut transport = wtransport::quinn::TransportConfig::default();
            transport.initial_rtt(rtt);
            quic.transport_config(Arc::new(transport));
        }
        let mut endpoint = wtransport::quinn::Endpoint::client("127.0.0.1:0".parse().unwrap())
            .expect("quinn client");
        endpoint.set_default_client_config(quic);
        endpoint
    }

    /// A WebTransport session with the server bound on `port`, answered within five seconds;
    /// `query` rides the session URL.
    async fn dial(port: u16, cert_hash: [u8; 32], query: &str) -> wtransport::Connection {
        let endpoint = client(pinned(cert_hash));
        tokio::time::timeout(Duration::from_secs(5), endpoint.connect(format!("https://127.0.0.1:{port}/{query}"))).await.expect("never answered").expect("session refused")
    }

    /// A WebSocket upgraded over TLS that trusts `cert_pem`, to the server on `port`; `query` rides the upgrade's URL.
    async fn ws_dial(port: u16, cert_pem: &Path, query: &str) -> Ws {
        let (ws, _) = tokio_tungstenite::client_async(format!("wss://localhost:{port}/{query}"), ws_tls(port, cert_pem).await)
            .await
            .expect("WebSocket upgrade");
        ws
    }

    /// TLS that trusts `cert_pem`, to the server on `port`.
    async fn ws_tls(port: u16, cert_pem: &Path) -> tokio_rustls::client::TlsStream<tokio::net::TcpStream> {
        use rustls::pki_types::{pem::PemObject, CertificateDer, ServerName};
        let mut roots = rustls::RootCertStore::empty();
        for der in CertificateDer::pem_file_iter(cert_pem).expect("pem") {
            roots.add(der.expect("pem")).expect("trust the test cert");
        }
        let tls = tokio_rustls::TlsConnector::from(Arc::new(
            rustls::ClientConfig::builder()
                .with_root_certificates(roots)
                .with_no_client_auth(),
        ));
        let tcp = connect_tcp(port).await;
        let name = ServerName::try_from("localhost").expect("name");
        tls.connect(name, tcp).await.expect("TLS with the QUIC certificate")
    }

    /// A WebTransport session sending `origin`, against a server already bound on `port`.
    async fn dial_from(port: u16, cert_hash: [u8; 32], origin: &str) -> Result<wtransport::Connection, wtransport::error::ConnectingError> {
        let request = wtransport::endpoint::ConnectOptions::builder(format!("https://127.0.0.1:{port}/")).add_header("origin", origin);
        client(pinned(cert_hash)).connect(request).await
    }

    /// A WebSocket upgrade naming `reader` in `X-Real-IP`, as a proxy sends it: the socket, or the status it was refused with.
    async fn ws_naming(port: u16, cert_pem: &Path, reader: Option<&str>) -> Result<Ws, u16> {
        use tokio_tungstenite::tungstenite::{client::IntoClientRequest, Error};
        let mut request = format!("wss://localhost:{port}/").into_client_request().expect("request");
        if let Some(reader) = reader {
            request.headers_mut().insert("x-real-ip", reader.parse().expect("header"));
        }
        match tokio_tungstenite::client_async(request, ws_tls(port, cert_pem).await).await {
            Ok((ws, _)) => Ok(ws),
            Err(Error::Http(response)) => Err(response.status().as_u16()),
            Err(err) => panic!("the upgrade failed short of a status: {err}"),
        }
    }

    /// The status a WebSocket upgrade sending `origin` is answered with.
    async fn ws_status_from(port: u16, cert_pem: &Path, origin: &str) -> u16 {
        use tokio_tungstenite::tungstenite::{client::IntoClientRequest, Error};
        let mut request = format!("wss://127.0.0.1:{port}/").into_client_request().expect("request");
        request.headers_mut().insert("origin", origin.parse().expect("header"));
        match tokio_tungstenite::client_async(request, ws_tls(port, cert_pem).await).await {
            Ok((_, response)) => response.status().as_u16(),
            Err(Error::Http(response)) => response.status().as_u16(),
            Err(err) => panic!("the upgrade failed short of a status: {err}"),
        }
    }

    /// **A browser page on another host is refused on both wires; one on the dialled host is served**, and a
    /// listed origin replaces that default. 403 is the status a server answers a refused origin with:
    /// draft-ietf-webtrans-http3-17 §3.2 and RFC 6455 §4.2.2. docs/WIRE.md §Which pages may dial. The WebSocket
    /// status is checked; the WebTransport one is not, since `wtransport`'s `SessionRejected` carries no status.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_page_from_another_origin_is_refused_on_both_wires() {
        use wtransport::error::ConnectingError;
        for (listed, admitted, refused) in [
            (vec![], "http://127.0.0.1:8765", "https://evil.example"),
            (vec!["https://viewer.example.org".to_owned()], "https://viewer.example.org", "http://127.0.0.1:8765"),
        ] {
            let fx = Fixture::new(1);
            let (port, server) = serving(ServeConfig { websocket: true, allow_origins: listed.clone(), ..fx.config() }).await;
            against(server, async {
                let served = dial_from(port, fx.cert_hash, admitted).await;
                assert!(served.is_ok(), "{admitted} under {listed:?} was refused: {:?}", served.err());
                let turned = dial_from(port, fx.cert_hash, refused).await;
                assert!(matches!(turned, Err(ConnectingError::SessionRejected)), "{refused} under {listed:?} got {:?}", turned.map(|_| ()));
                assert_eq!(ws_status_from(port, &fx.cert_pem, admitted).await, 101, "{admitted} under {listed:?}");
                assert_eq!(ws_status_from(port, &fx.cert_pem, refused).await, 403, "{refused} under {listed:?}");
            })
            .await;
        }
    }

    /// `client` raced against `server`: a server that ends first fails the test with its own error.
    async fn against(mut server: tokio::task::JoinHandle<Result<()>>, client: impl Future<Output = ()>) {
        tokio::select! {
            ended = &mut server => panic!("the server ended: {ended:?}"),
            () = client => server.abort(),
        }
    }

    /// A TCP connection to the WebSocket listener bound on `port`.
    async fn connect_tcp(port: u16) -> tokio::net::TcpStream {
        tokio::net::TcpStream::connect(("127.0.0.1", port)).await.expect("no TCP listener")
    }

    /// A WebSocket server whose TCP port is taken fails the test with its own bind error, not a
    /// timeout of the client's.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_server_that_cannot_listen_fails_with_its_own_error() {
        let fx = Fixture::new(1);
        let held = std::net::TcpListener::bind("127.0.0.1:0").expect("hold a TCP port");
        let port = held.local_addr().expect("held").port();
        let server = tokio::spawn(run_server(ServeConfig { wt_port: port, websocket: true, ..fx.config() }));
        let client = async move {
            let _tcp = connect_tcp(port).await;
            std::future::pending::<()>().await;
        };
        let raced = tokio::spawn(against(server, client));
        let ended = tokio::time::timeout(Duration::from_secs(5), raced).await;
        drop(held);
        let panic = ended.expect("the race outlived the server's end").expect_err("the server's end passed");
        let why = panic.into_panic();
        let why = why.downcast_ref::<String>().cloned().unwrap_or_default();
        assert!(why.contains(&format!("WebSocket listener (TCP) on 127.0.0.1, port {port}")), "the test failed with {why:?}");
    }

    /// **A bind that finds its port taken binds again**: the first bind's WebSocket TCP port is held, as another
    /// test's socket may hold port 0's UDP number; the second, on port 0, serves, where one bind failed the test.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_bind_that_finds_its_port_taken_binds_again() {
        let fx = Fixture::new(1);
        let held = std::net::TcpListener::bind("127.0.0.1:0").expect("hold a TCP port");
        let port = held.local_addr().expect("held").port();
        let mut binds = 0;
        let bound = binding_again_while_taken(|| {
            binds += 1;
            BoundServer::bind(ServeConfig { wt_port: if binds == 1 { port } else { 0 }, websocket: true, ..fx.config() })
        })
        .await;
        let bound = bound.expect("the second bind failed too");
        assert_eq!(binds, 2, "bound on the first bind, with its port held");
        assert_ne!(bound.local_addr().expect("address").port(), port);
        drop(held);
    }

    /// **Both listeners serve the one certificate read at start**: the WebSocket's TLS presents the
    /// leaf whose hash QUIC's pinned handshake accepts.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn quic_and_the_websocket_present_one_certificate() {
        use sha2::{Digest, Sha256};
        let fx = Fixture::new(1);
        let (port, server) = serving(ServeConfig { websocket: true, ..fx.config() }).await;
        against(server, async {
            let quic = dial_from(port, fx.cert_hash, "http://127.0.0.1:8765").await;
            assert!(quic.is_ok(), "QUIC refused the pinned hash: {:?}", quic.err());
            let tls = ws_tls(port, &fx.cert_pem).await;
            let leaf = tls.get_ref().1.peer_certificates().and_then(|chain| chain.first()).expect("a leaf").clone();
            assert_eq!(<[u8; 32]>::from(Sha256::digest(leaf.as_ref())), fx.cert_hash);
        })
        .await;
    }

    /// **A key file with no key fails the start once, naming that file**, before any listener binds: on a
    /// port already held, a bind first would fail with the bind's error instead.
    #[tokio::test]
    async fn a_key_file_without_a_key_fails_the_start_naming_it() {
        let fx = Fixture::new(1);
        let key_pem = fx.dir.join("no-key.pem");
        std::fs::write(&key_pem, "").expect("empty key file");
        let held = std::net::UdpSocket::bind("127.0.0.1:0").expect("hold a UDP port");
        let wt_port = held.local_addr().expect("held").port();
        let ended = tokio::time::timeout(Duration::from_secs(5), run_server(ServeConfig { wt_port, websocket: true, key_pem: key_pem.clone(), ..fx.config() }))
            .await
            .expect("the start hung");
        let why = format!("{:#}", ended.expect_err("the start passed"));
        assert!(why.contains(&key_pem.display().to_string()), "{why}");
        assert_eq!(why.matches("no private key").count(), 1, "{why}");
    }

    /// **A stop closes every session with the server's code.** The server's runtime ends when
    /// `run_server` returns, as `main`'s does; the client learns of the stop from the close, not
    /// from its idle timeout.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_stopped_server_closes_its_sessions_with_its_code() {
        let fx = Fixture::new(1);
        let idle = TransportTuning { max_idle_timeout_ms: Some(2_000), ..TransportTuning::default() };
        let config = ServeConfig { tuning: idle, ..fx.config() };
        let (stop, stopped) = oneshot::channel::<()>();
        let (bound, port) = oneshot::channel();
        let server = std::thread::spawn(move || {
            let runtime = tokio::runtime::Runtime::new().expect("runtime");
            runtime.block_on(async {
                let server = binding_again_while_taken(|| BoundServer::bind(config.clone())).await?;
                bound.send(server.local_addr()?.port()).ok();
                server.serve(async { stopped.await.ok(); }).await
            })
        });
        let connection = dial(port.await.expect("the server never bound"), fx.cert_hash, "").await;
        let _control = open_control(&connection).await;
        stop.send(()).expect("stop");
        let closed = tokio::time::timeout(Duration::from_secs(5), connection.closed()).await.expect("never closed");
        assert!(
            matches!(&closed, wtransport::error::ConnectionError::ApplicationClosed(close) if close.code() == STOPPING),
            "the client saw {closed:?}, not the server's close"
        );
        server.join().expect("server thread").expect("server");
    }

    /// **One session past the bound is refused before its handshake, on either carrier**: with one
    /// place, a second WebTransport dial gets QUIC's `CONNECTION_REFUSED` and a WebSocket's TCP
    /// connection is closed before TLS; the place is taken again once the first session ends.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn one_session_past_the_bound_is_refused_on_either_carrier() {
        use tokio::io::AsyncReadExt;
        let fx = Fixture::new(1);
        let one = AdmissionLimits { max_sessions: 1, max_sessions_per_address: 1 };
        let (port, server) = serving(ServeConfig { admission: one, websocket: true, ..fx.config() }).await;
        against(server, async {
            let first = dial(port, fx.cert_hash, "").await;
            let endpoint = client(pinned(fx.cert_hash));
            let refused = endpoint.connect(format!("https://127.0.0.1:{}/", port));
            let refused = tokio::time::timeout(Duration::from_secs(5), refused).await.expect("no answer");
            assert!(
                matches!(&refused, Err(wtransport::error::ConnectingError::ConnectionError(
                    wtransport::error::ConnectionError::ConnectionClosed(close))) if close.to_string().contains("refused")),
                "a dial past the bound got {refused:?}"
            );
            let mut tcp = connect_tcp(port).await;
            let read = tokio::time::timeout(Duration::from_secs(5), tcp.read(&mut [0; 1])).await.expect("the TCP connection stayed open");
            assert!(matches!(read, Ok(0) | Err(_)), "a WebSocket past the bound read {read:?}");
            first.close(VarInt::from_u32(0), b"");
            dial(port, fx.cert_hash, "").await;
        })
        .await;
    }

    /// **One address is bounded only once half of the bound in all is taken, on either carrier**: left
    /// to its defaults a server opens 17 sessions from one address; with 32 places in all, 16 from one
    /// address take half of them and the 17th is refused.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn one_address_is_bounded_only_once_half_of_the_bound_in_all_is_taken() {
        use tokio::io::AsyncReadExt;
        let fx = Fixture::new(1);
        let half_taken_at_16 = AdmissionLimits { max_sessions: 32, ..AdmissionLimits::default() };
        for (limits, admitted) in [(AdmissionLimits::default(), true), (half_taken_at_16, false)] {
            let (port, server) = serving(ServeConfig { admission: limits, ..fx.config() }).await;
            against(server, async {
                let mut held = Vec::new();
                for _ in 0..16 {
                    held.push(dial(port, fx.cert_hash, "").await);
                }
                let endpoint = client(pinned(fx.cert_hash));
                let seventeenth = endpoint.connect(format!("https://127.0.0.1:{port}/"));
                let seventeenth = tokio::time::timeout(Duration::from_secs(5), seventeenth).await.expect("no answer");
                assert_eq!(seventeenth.is_ok(), admitted, "a 17th WebTransport session under {} places in all", limits.max_sessions);
            })
            .await;
            let (port, server) = serving(ServeConfig { admission: limits, websocket: true, ..fx.config() }).await;
            against(server, async {
                let mut held = Vec::new();
                for _ in 0..16 {
                    held.push(ws_dial(port, &fx.cert_pem, "").await);
                }
                if admitted {
                    held.push(ws_dial(port, &fx.cert_pem, "").await);
                } else {
                    let mut tcp = connect_tcp(port).await;
                    let read = tokio::time::timeout(Duration::from_secs(5), tcp.read(&mut [0; 1])).await.expect("the TCP connection stayed open");
                    assert!(matches!(read, Ok(0) | Err(_)), "a 17th WebSocket with half of 32 places taken read {read:?}");
                }
            })
            .await;
        }
    }

    /// **Behind a proxy each reader it names is bounded by its own address**: every dial comes from the
    /// proxy's one address, yet with four places in all and two a reader, a third from one named reader is refused (503)
    /// while another named reader is admitted, and a dial naming no reader is refused (400).
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn behind_a_proxy_each_named_reader_is_bounded_by_its_own_address() {
        let fx = Fixture::new(1);
        let two = AdmissionLimits { max_sessions: 4, max_sessions_per_address: 2 };
        let config = ServeConfig { admission: two, websocket: true, websocket_behind_proxy: true, ..fx.config() };
        let (port, server) = serving(config).await;
        against(server, async {
            let dial = |reader| ws_naming(port, &fx.cert_pem, reader);
            let held = [dial(Some("192.0.2.1")).await, dial(Some("192.0.2.1")).await];
            assert!(held.iter().all(Result::is_ok), "the bound refused a named reader under it");
            assert_eq!(dial(Some("192.0.2.1")).await.err(), Some(503), "a third session from one named reader was admitted");
            assert!(dial(Some("198.51.100.1")).await.is_ok(), "another named reader was refused for the first one's sessions");
            assert_eq!(dial(None).await.err(), Some(400), "a dial naming no reader was admitted");
        })
        .await;
    }

    /// **A reader named by a dial that is not behind a proxy is not believed**: without
    /// `--websocket-behind-proxy` the socket's address is counted, whatever `X-Real-IP` says.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_named_reader_is_ignored_unless_behind_a_proxy() {
        use tokio::io::AsyncReadExt;
        let fx = Fixture::new(1);
        let one = AdmissionLimits { max_sessions: 2, max_sessions_per_address: 1 };
        let (port, server) = serving(ServeConfig { admission: one, websocket: true, ..fx.config() }).await;
        against(server, async {
            let _held = ws_naming(port, &fx.cert_pem, Some("192.0.2.1")).await.expect("under the bound");
            let mut tcp = connect_tcp(port).await;
            let read = tokio::time::timeout(Duration::from_secs(5), tcp.read(&mut [0; 1])).await.expect("the TCP connection stayed open");
            assert!(matches!(read, Ok(0) | Err(_)), "a second dial from one socket address, naming another reader, read {read:?}");
        })
        .await;
    }

    /// **A named reader takes no place unless behind a proxy**: without `--websocket-behind-proxy`,
    /// two places in all hold two dials that both name one reader, each taking only its socket's place.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_named_reader_takes_no_place_unless_behind_a_proxy() {
        let fx = Fixture::new(1);
        let two = AdmissionLimits { max_sessions: 2, max_sessions_per_address: 10 };
        let (port, server) = serving(ServeConfig { admission: two, websocket: true, ..fx.config() }).await;
        against(server, async {
            let held = [ws_naming(port, &fx.cert_pem, Some("192.0.2.1")).await, ws_naming(port, &fx.cert_pem, Some("192.0.2.1")).await];
            assert!(held.iter().all(Result::is_ok), "a dial's named reader took a place of the two without the flag");
        })
        .await;
    }

    /// **Initials from addresses nobody has proved cannot lock out an honest dial**: four silent
    /// dials, each one Initial forwarded from its own address and nothing after, fill a bound of
    /// four places while their handshakes wait out the idle timeout; an honest dial still opens.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn silent_initials_do_not_lock_out_an_honest_dial() {
        let fx = Fixture::new(1);
        let places = 4;
        let limits = AdmissionLimits { max_sessions: places, max_sessions_per_address: 64 };
        let hold = TransportTuning { max_idle_timeout_ms: Some(10_000), ..TransportTuning::default() };
        let (port, server) = serving(ServeConfig { admission: limits, tuning: hold, ..fx.config() }).await;
        against(server, async {
            drop(dial(port, fx.cert_hash, "").await);
            let server: SocketAddr = format!("127.0.0.1:{}", port).parse().expect("address");
            let mut silent = Vec::new();
            for k in 0..places {
                let relay = tokio::net::UdpSocket::bind(format!("127.0.0.{}:0", 10 + k)).await.expect("relay");
                let quic = quinn_client(&pinned(fx.cert_hash), None);
                let dialling = quic.connect(relay.local_addr().expect("relay address"), "localhost").expect("connect");
                let mut initial = vec![0u8; 2048];
                let (n, _) = relay.recv_from(&mut initial).await.expect("the client's Initial");
                relay.send_to(&initial[..n], server).await.expect("forward");
                silent.push((relay, quic, dialling));
            }
            tokio::time::sleep(Duration::from_millis(200)).await;
            let endpoint = client(pinned(fx.cert_hash));
            let honest = endpoint.connect(format!("https://127.0.0.1:{}/", port));
            let honest = tokio::time::timeout(Duration::from_secs(5), honest).await.expect("no answer");
            assert!(honest.is_ok(), "silent Initials locked out an honest dial: {:?}", honest.err());
        })
        .await;
    }

    /// **Under `--root` a session is served the series its URL names, or accepted and closed with
    /// the refusal's code and reason**, which a page can read and an HTTP status is not.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn under_root_a_session_gets_its_named_series_or_a_close_saying_why() {
        let fx = Fixture::new(2);
        let (port, server) = serving(fx.rooted()).await;
        against(server, async {
            dial(port, fx.cert_hash, "TOMG/TOMG").await;
            for (url, code, reason) in REFUSED {
                let endpoint = client(pinned(fx.cert_hash));
                let dialled = endpoint.connect(format!("https://127.0.0.1:{}/{url}", port));
                let closed = match tokio::time::timeout(Duration::from_secs(5), dialled).await.expect("no answer") {
                    Ok(connection) => tokio::time::timeout(Duration::from_secs(5), connection.closed()).await.expect("never closed"),
                    Err(wtransport::error::ConnectingError::ConnectionError(closed)) => closed,
                    Err(err) => panic!("{url}: the dial failed with {err:?}"),
                };
                assert!(
                    matches!(&closed, wtransport::error::ConnectionError::ApplicationClosed(close)
                        if close.code() == VarInt::from_u32(code) && close.reason() == reason.as_bytes()),
                    "{url}: the client saw {closed:?}"
                );
            }
            let connection = dial(port, fx.cert_hash, "TOMG/TOMG?ask=fill:1-1").await;
            let mut media = connection.accept_uni().await.expect("media");
            let (idx, body) = tokio::time::timeout(Duration::from_secs(5), read_envelope(&mut media)).await.expect("no frame");
            assert_eq!((idx, body), (1, pattern(1)), "the named series was not the one served");
        })
        .await;
    }

    /// The same refusals over a WebSocket: a Close with 4000 + the code, and the reason.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn under_root_a_websocket_refusal_is_a_close_with_its_code() {
        use futures_util::StreamExt;
        let fx = Fixture::new(2);
        let (port, server) = serving(ServeConfig { websocket: true, ..fx.rooted() }).await;
        against(server, async {
            for (url, code, reason) in REFUSED {
                let mut ws = ws_dial(port, &fx.cert_pem, url).await;
                let close = match tokio::time::timeout(Duration::from_secs(5), ws.next()).await.expect("never closed") {
                    Some(Ok(tungstenite::Message::Close(Some(close)))) => close,
                    other => panic!("{url}: {other:?}, not a Close"),
                };
                assert_eq!((u16::from(close.code), close.reason.as_str()), (4000 + code as u16, reason), "{url}");
            }
        })
        .await;
    }

    /// **No name outside `<root>` is opened.** Every URL the grammar refuses is refused before
    /// the tree opens anything, though `<root>/../x.sbnd` is there to be served.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_refused_name_opens_nothing() {
        let fx = Fixture::new(1);
        let root = fx.root();
        std::fs::copy(&fx.series, fx.dir.join("x.sbnd")).expect("a series outside the root");
        let tree = Arc::new(SeriesTree::new(root));
        let sessions = Sessions { series: Series::Tree(Arc::clone(&tree)), ..plain_sessions(&fx.series) };
        for url in ["/../x", "/TOMG/../../x", "/TOMG/%2e%2e%2fx", "/TOMG/1.2.3", "/TOMG/TO/MG", "/..", "/x"] {
            assert_eq!(sessions.store_for(url).await.err(), Some(SeriesRefusal::BadName), "{url}");
        }
        assert_eq!(tree.opens(), 0, "a refused name reached the disk");
        assert!(sessions.store_for("/TOMG/TOMG").await.is_ok());
    }

    /// Read one length-prefixed envelope off the shared media stream.
    async fn read_envelope(recv: &mut RecvStream) -> (u32, Vec<u8>) {
        let mut head = [0u8; 4];
        read_exact(recv, &mut head).await;
        let mut body = vec![0u8; u32::from_be_bytes(head) as usize];
        read_exact(recv, &mut body).await;
        let (idx, codestream) = unwrap(&body).expect("envelope");
        (idx, codestream.to_vec())
    }

    async fn read_exact(recv: &mut RecvStream, out: &mut [u8]) {
        let mut done = 0;
        while done < out.len() {
            let n = recv
                .read(&mut out[done..])
                .await
                .expect("read")
                .expect("stream ended early");
            done += n;
        }
    }

    /// Pipelined `RequestFrame`s reach the loop as `current` + `upcoming`, not one-at-a-time.
    /// `docs/adr/frame-framing-and-loop-shape.md` §6d.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn pipelined_single_asks_arrive_whole() {
        let frames = 6u32;
        wire_test(frames, |mut control, mut media| async move {
            let asked: Vec<u32> = (0..frames).collect();
            for &frame in &asked {
                control
                    .write_all(&fod::encode_fod_msg(&FodMsg::RequestFrame { frame }).unwrap())
                    .await
                    .expect("ask");
            }
            assert_eq!(media.whole(frames).await, asked, "an ask went unanswered");
        })
        .await;
    }

    /// The ask in the session URL is served without the client ever writing to the control
    /// stream, an out-of-range one is ignored rather than taken, and a refusal in such a session
    /// waits for the control stream instead of being dropped. `docs/ARCHITECTURE.md`.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn an_opening_ask_is_served_behind_the_accept() {
        for (query, want) in [("?ask=fill:3-3", Some(3u32)), ("?ask=fill:99-99", None)] {
            let fx = Fixture::new(6);
            let (port, server) = serving(fx.config()).await;
            let connection = dial(port, fx.cert_hash, query).await;

            // No control stream is opened: the frame must arrive on the URL ask alone.
            let media = tokio::time::timeout(
                Duration::from_secs(5),
                connection.accept_uni(),
            )
            .await;
            match want {
                Some(frame) => {
                    let mut media = media.expect("no media uni").expect("accept media uni");
                    let (idx, codestream) = read_envelope(&mut media).await;
                    assert_eq!(idx, frame, "the URL ask served the wrong frame");
                    assert_eq!(codestream, pattern(frame), "frame {frame} came back wrong");

                    let (mut send, mut recv) =
                        connection.open_bi().await.expect("open control").await.expect("control");
                    write_fod_msg(&mut send, &FodMsg::RequestFrame { frame: 99 })
                        .await
                        .expect("ask out of range");
                    let refusal = tokio::time::timeout(
                        Duration::from_secs(5),
                        read_fod_msg(&mut recv),
                    )
                    .await
                    .expect("no refusal on the control stream")
                    .expect("refusal");
                    assert!(
                        matches!(refusal, Some(FodMsg::FrameError { frame_index: 99, .. })),
                        "the refusal was {refusal:?}, not a frame_error for 99",
                    );
                }
                None => assert!(
                    media.is_err(),
                    "an out-of-range opening ask opened a media stream",
                ),
            }
            server.abort();
        }
    }

    /// Over the WebSocket the ask in the upgrade's URL is served without the client ever sending
    /// a message, and an out-of-range one is ignored rather than taken. `docs/WIRE.md` §The
    /// WebSocket mapping.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn an_opening_ask_rides_the_websocket_upgrade() {
        use futures_util::StreamExt;
        use tokio_tungstenite::tungstenite::Message;
        for (query, want) in [("?ask=fill:3-3", Some(3u32)), ("?ask=fill:99-99", None)] {
            let fx = Fixture::new(6);
            let (port, server) = serving(ServeConfig {
                websocket: true,
                ..fx.config()
            }).await;
            against(server, async {
                let mut socket = ws_dial(port, &fx.cert_pem, query).await;

                // Nothing is sent: the frame must arrive on the URL ask alone.
                let mut bytes = Vec::new();
                let whole = |b: &[u8]| {
                    b.len() >= 4 && b.len() >= 4 + u32::from_be_bytes(b[..4].try_into().unwrap()) as usize
                };
                let read = tokio::time::timeout(Duration::from_secs(3), async {
                    while let Some(Ok(Message::Binary(chunk))) = socket.next().await {
                        bytes.extend_from_slice(&chunk);
                        if whole(&bytes) {
                            return;
                        }
                    }
                })
                .await;
                match want {
                    Some(frame) => {
                        read.expect("no frame on the URL ask");
                        let index = u32::from_be_bytes(bytes[4..8].try_into().unwrap());
                        assert_eq!(index, frame, "the URL ask served the wrong frame");
                        assert_eq!(bytes[8..], pattern(frame), "frame {frame} came back wrong");
                    }
                    None => assert!(bytes.is_empty(), "an out-of-range opening ask was served"),
                }
            })
            .await;
        }
    }

    /// A TCP peer that never starts its TLS handshake is let go at the handshake deadline,
    /// instead of holding a task and a descriptor for ever.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_silent_websocket_peer_is_dropped_at_the_handshake_deadline() {
        use tokio::io::AsyncReadExt;
        let fx = Fixture::new(1);
        let (port, server) = serving(ServeConfig { websocket: true, ..fx.config() }).await;
        against(server, async {
            let mut tcp = connect_tcp(port).await;
            let mut byte = [0u8; 1];
            let closed = tokio::time::timeout(
                websocket::HANDSHAKE + Duration::from_secs(3),
                tcp.read(&mut byte),
            )
            .await;
            assert!(
                matches!(closed, Ok(Ok(0) | Err(_))),
                "the silent peer was still held past the handshake deadline: {closed:?}"
            );
        })
        .await;
    }

    /// **An accept that keeps failing is retried at a pace, not in a spin.** A listener shut for
    /// reading fails every accept at once, as one out of descriptors does; each failure is a WARN.
    #[tokio::test]
    async fn a_failing_websocket_accept_is_retried_at_a_pace() {
        let fx = Fixture::new(1);
        let localhost = Some(IpAddr::V4(std::net::Ipv4Addr::LOCALHOST));
        let (listener, tls) = websocket::bind(localhost, 0, &fx.identity().await).expect("bind");
        socket2::SockRef::from(&listener).shutdown(std::net::Shutdown::Read).expect("shut the listener");
        let warned = Arc::new(std::sync::atomic::AtomicUsize::new(0));
        let lines = Arc::clone(&warned);
        let log = tracing_subscriber::fmt().with_writer(move || LineCount(Arc::clone(&lines))).finish();
        let _log = tracing::subscriber::set_default(log);
        let serving = tokio::spawn(websocket::serve(listener, tls, plain_sessions(&fx.series)));
        tokio::time::sleep(Duration::from_millis(500)).await;
        serving.abort();
        let warned = warned.load(std::sync::atomic::Ordering::Relaxed);
        assert!((1..=6).contains(&warned), "{warned} failed accepts in 500 ms");
    }

    /// **A WebSocket session's socket gives up on a silent peer after 30 s, QUIC's idle timeout.**
    /// Set on the listener, it is carried by the socket the kernel accepts.
    #[tokio::test]
    async fn an_accepted_websocket_socket_carries_the_user_timeout() {
        let fx = Fixture::new(1);
        let localhost = Some(IpAddr::V4(std::net::Ipv4Addr::LOCALHOST));
        let (listener, _tls) = websocket::bind(localhost, 0, &fx.identity().await).expect("bind");
        let _client = tokio::net::TcpStream::connect(listener.local_addr().expect("addr")).await.expect("connect");
        let (tcp, _) = listener.accept().await.expect("accept");
        let thirty = Some(Duration::from_secs(30));
        assert_eq!(socket2::SockRef::from(&tcp).tcp_user_timeout().expect("TCP_USER_TIMEOUT"), thirty);
    }

    /// Counts the lines a log subscriber writes.
    struct LineCount(Arc<std::sync::atomic::AtomicUsize>);

    impl std::io::Write for LineCount {
        fn write(&mut self, buf: &[u8]) -> std::io::Result<usize> {
            let lines = buf.iter().filter(|&&b| b == b'\n').count();
            self.0.fetch_add(lines, std::sync::atomic::Ordering::Relaxed);
            Ok(buf.len())
        }

        fn flush(&mut self) -> std::io::Result<()> {
            Ok(())
        }
    }

    /// A session opened on its URL ask is recorded like any other: an opening fill of three
    /// frames leaves three `server_frame` rows and a session row.
    #[cfg(feature = "telemetry")]
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn an_opening_fill_is_recorded_like_any_other_session() {
        use crate::record::tap::{Live, Record, Tap};
        let fx = Fixture::new(4);
        let (tx, rows) = std::sync::mpsc::sync_channel(64);
        let sessions = Sessions {
            series: Series::One(Arc::new(FrameStore::open(&fx.series).expect("open store"))),
            admission: Admission::new(AdmissionLimits::default()),
            read_mode: ReadMode::Auto,
            origins: Origins::SameHost,
            reports: None,
            websocket_behind_proxy: false,
            list_default: false,
            #[cfg(feature = "lab-levers")]
            lab: SessionLevers::default(),
            taps: Arc::new(move || Some(Tap::new(1, Some(tx.clone()), &Live::default()))),
        };
        let config = fx.config();
        let identity = Identity::load_pemfiles(&config.cert_pem, &config.key_pem)
            .await
            .expect("identity");
        let (endpoint, _) = build_endpoint(&config, &identity).expect("endpoint");
        let port = endpoint.local_addr().expect("bound").port();
        let server = tokio::spawn(async move {
            handle_incoming(endpoint.accept().await.expect("incoming"), sessions).await
        });
        let connection = dial(port, fx.cert_hash, "?ask=fill:0-2").await;
        assert_eq!(Frames(connection.clone()).whole(3).await, [0, 1, 2], "the opening fill served the wrong frames");
        connection.close(0u32.into(), b"done");
        tokio::time::timeout(Duration::from_secs(10), server)
            .await
            .expect("the session never ended")
            .expect("session task")
            .ok();
        let records: Vec<Record> = rows.try_iter().flatten().collect();
        let frames: Vec<u32> = records
            .iter()
            .filter_map(|r| match r {
                Record::Frame(f) => Some(f.frame_index),
                Record::Session(_) => None,
            })
            .collect();
        assert_eq!(frames, vec![0, 1, 2], "the opening fill left no rows, or the wrong ones");
        assert!(
            matches!(records.last(), Some(Record::Session(_))),
            "the session row is missing"
        );
    }

    /// **The server's path rows follow the client's address**: a client whose port changes mid-session leaves rows at
    /// its first port, then rows at its new one, in one session, under one address number and with no address written.
    #[cfg(feature = "telemetry")]
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn path_rows_carry_the_address_the_client_moved_to() {
        use crate::record::path::{sample_until_closed, PathSampler};
        let fx = Fixture::new(1);
        let config = ServeConfig { raw_quic: true, ..fx.config() };
        let identity = Identity::load_pemfiles(&config.cert_pem, &config.key_pem).await.expect("identity");
        let (endpoint, _) = build_endpoint(&config, &identity).expect("endpoint");
        let port = endpoint.local_addr().expect("bound").port();
        let accepted = tokio::spawn(async move {
            let server = endpoint.accept().await.expect("incoming").await.expect("handshake");
            (endpoint, server)
        });
        let client = quinn::Endpoint::client("127.0.0.1:0".parse().unwrap()).expect("client");
        let connection = dial_raw_from(&client, &fx, SocketAddr::from(([127, 0, 0, 1], port))).await.expect("raw QUIC");
        let (_endpoint, server) = accepted.await.expect("accept task");
        let rows_path = fx.series.with_extension("path.jsonl");
        let path = rows_path.to_string_lossy().into_owned();
        let quic = server.clone();
        let sampler = tokio::spawn(async move { sample_until_closed(quic, PathSampler::new(0), Duration::from_millis(50), &path).await });
        tokio::time::sleep(Duration::from_millis(200)).await;

        let first = server.remote_address();
        client.rebind(std::net::UdpSocket::bind("127.0.0.1:0").expect("new port")).expect("rebind");
        tokio::time::timeout(Duration::from_secs(5), async {
            while server.remote_address() == first {
                tokio::time::sleep(Duration::from_millis(10)).await;
            }
        })
        .await
        .expect("the server never saw the new port");
        let moved = server.remote_address();
        tokio::time::sleep(Duration::from_millis(200)).await;
        connection.close(0u32.into(), b"done");
        tokio::time::timeout(Duration::from_secs(10), sampler).await.expect("the sampler never ended").expect("sampler");

        let text = std::fs::read_to_string(&rows_path).expect("no rows written");
        assert!(!text.contains("127.0.0.1"), "a row holds the client's address: {text}");
        let clients: Vec<(u64, u64, u64)> = text
            .lines()
            .map(|l| serde_json::from_str::<serde_json::Value>(l).expect("JSON"))
            .map(|r| (r["client_address"].as_u64().unwrap(), r["client_port"].as_u64().unwrap(), r["client_family"].as_u64().unwrap()))
            .collect();
        let (address, _, family) = clients[0];
        assert!(clients.iter().all(|c| (c.0, c.2) == (address, family)), "the address's number changed: {clients:?}");
        assert_eq!(clients.first().map(|c| c.1), Some(first.port() as u64), "the first row is not at the first port: {clients:?}");
        assert_eq!(clients.last().map(|c| c.1), Some(moved.port() as u64), "the last row is not at the new port: {clients:?}");
    }

    /// The path sampler, on a session shorter than its interval: one row still, taken at the close, holding the
    /// connection's final totals but for the close packet this side sends itself, which may leave after the row.
    #[cfg(feature = "telemetry")]
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_session_shorter_than_the_interval_leaves_its_totals() {
        let (rows, last) = path_rows_of_a_fill(Duration::from_secs(60)).await;
        assert_eq!(rows.len(), 1, "one row, the closing one: {rows:?}");
        let row = &rows[0];
        assert_eq!(row["closed"], true, "the row was not marked as the close: {row}");
        let (bytes, packets) = (row["sent_bytes"].as_u64().expect("sent_bytes"), row["sent_packets"].as_u64().expect("sent_packets"));
        let mtu = row["current_mtu"].as_u64().expect("current_mtu");
        assert!(bytes <= last.udp_tx.bytes && last.udp_tx.bytes - bytes <= mtu, "not the session's sent bytes, {}: {row}", last.udp_tx.bytes);
        assert!(packets <= last.path.sent_packets && last.path.sent_packets - packets <= 1, "not the session's packets, {}: {row}", last.path.sent_packets);
        assert!(row["rtt_us"].as_u64() > Some(0), "no round trip: {row}");
    }

    /// Sampled faster than the session lasts, every row but the last is periodic and the last is the close.
    #[cfg(feature = "telemetry")]
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn the_close_is_the_last_row_and_the_only_closed_one() {
        let (rows, _) = path_rows_of_a_fill(Duration::from_millis(50)).await;
        let closed: Vec<bool> = rows.iter().map(|r| r["closed"] == true).collect();
        assert!(closed.len() >= 3, "too few rows to tell periodic from closing: {rows:?}");
        assert_eq!(closed.iter().filter(|c| **c).count(), 1, "not one closing row: {rows:?}");
        assert_eq!(closed.last(), Some(&true), "the closing row is not the last: {rows:?}");
        let sent: Vec<u64> = rows.iter().map(|r| r["sent_bytes"].as_u64().expect("sent_bytes")).collect();
        assert!(sent.windows(2).all(|w| w[0] <= w[1]), "cumulative bytes went backwards: {sent:?}");
    }

    /// A three-frame opening fill held open 300 ms past its last frame, then closed, its connection sampled every
    /// `interval` from the dialling side (the server's sessions are sampled by `record::path::run`, env-switched):
    /// the rows written and the connection's stats after the sampler ended.
    #[cfg(feature = "telemetry")]
    async fn path_rows_of_a_fill(interval: Duration) -> (Vec<serde_json::Value>, wtransport::quinn::ConnectionStats) {
        use crate::record::path::{sample_until_closed, PathSampler};
        let fx = Fixture::new(4);
        let rows_path = fx.series.with_extension("path.jsonl");
        let sessions = Sessions {
            series: Series::One(Arc::new(FrameStore::open(&fx.series).expect("open store"))),
            admission: Admission::new(AdmissionLimits::default()),
            read_mode: ReadMode::Auto,
            origins: Origins::SameHost,
            reports: None,
            websocket_behind_proxy: false,
            list_default: false,
            #[cfg(feature = "lab-levers")]
            lab: SessionLevers::default(),
            taps: Arc::new(|| None),
        };
        let config = fx.config();
        let identity = Identity::load_pemfiles(&config.cert_pem, &config.key_pem).await.expect("identity");
        let (endpoint, _) = build_endpoint(&config, &identity).expect("endpoint");
        let port = endpoint.local_addr().expect("bound").port();
        let server = tokio::spawn(async move { handle_incoming(endpoint.accept().await.expect("incoming"), sessions).await });
        let connection = dial(port, fx.cert_hash, "?ask=fill:0-2").await;
        let quic = connection.quic_connection().clone();
        let path = rows_path.to_string_lossy().into_owned();
        let sampler = tokio::spawn(async move { sample_until_closed(quic, PathSampler::new(0), interval, &path).await });
        let mut frames = Frames(connection.clone());
        for _ in 0..3 {
            tokio::time::timeout(Duration::from_secs(10), frames.next()).await.expect("frame never arrived");
        }
        tokio::time::sleep(Duration::from_millis(300)).await;
        connection.close(0u32.into(), b"done");
        tokio::time::timeout(Duration::from_secs(10), sampler).await.expect("the sampler never ended").expect("sampler");
        let _ = tokio::time::timeout(Duration::from_secs(10), server).await;
        let text = std::fs::read_to_string(&rows_path).expect("no rows written");
        (text.lines().map(|l| serde_json::from_str(l).expect("a row is JSON")).collect(), connection.quic_connection().stats())
    }

    /// With `hold_sessions` the client's dial neither completes nor fails: the handshake is done,
    /// the CONNECT is taken, and nothing answers it — the dial a client needs its own deadline
    /// for. `docs/ARCHITECTURE.md` §A dial that never settles.
    #[cfg(feature = "lab-levers")]
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_held_dial_neither_connects_nor_fails() {
        let fx = Fixture::new(1);
        let lab = LabLevers { hold_sessions: true, ..LabLevers::default() };
        let (port, server) = serving(ServeConfig { lab, ..fx.config() }).await;
        let endpoint = client(pinned(fx.cert_hash));
        let dialled = tokio::time::timeout(Duration::from_secs(2), endpoint.connect(format!("https://127.0.0.1:{port}/"))).await;
        assert!(dialled.is_err(), "a held session request was answered: {:?}", dialled.map(|d| d.map(|_| ())));
        server.abort();
    }

    /// `--segmentation-offload` reaches the transport tuning the endpoint is built from, either way.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn lab_lever_segmentation_offload_reaches_the_tuning() {
        let fx = Fixture::new(1);
        for segmentation_offload in [false, true] {
            let lab = LabLevers { segmentation_offload, ..LabLevers::default() };
            let applied = lab_levers::apply(ServeConfig { lab, ..fx.config() });
            assert_eq!(applied.tuning.segmentation_offload, segmentation_offload);
        }
    }

    /// `--send-window-bytes`, `--initial-rtt-ms` and `--peer-ack-every` reach the transport tuning the endpoint is built
    /// from, and its banner.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn lab_lever_send_window_initial_rtt_and_peer_ack_every_reach_the_tuning() {
        let fx = Fixture::new(1);
        let lab = LabLevers {
            send_window_bytes: Some(2_000_000), initial_rtt_ms: Some(100), peer_ack_every: Some(10), ..LabLevers::default()
        };
        let applied = lab_levers::apply(ServeConfig { lab, ..fx.config() });
        let t = &applied.tuning;
        assert_eq!((t.send_window, t.initial_rtt_ms, t.peer_ack_every), (Some(2_000_000), Some(100), Some(10)));
        let banner = t.describe();
        assert!(banner.contains("send_window=2000000") && banner.contains("initial_rtt_ms=100"), "{banner}");
        assert!(banner.contains("peer_ack_every=10"), "{banner}");
        let unset = lab_levers::apply(fx.config()).tuning;
        assert_eq!((unset.send_window, unset.initial_rtt_ms, unset.peer_ack_every), (None, None, None));
    }

    /// `--packet-threshold` and `--time-threshold` reach quinn's loss detection, and are left at quinn's own when unset.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn lab_lever_loss_thresholds_reach_quinn() {
        let fx = Fixture::new(1);
        let lab = LabLevers { packet_threshold: Some(6), time_threshold: Some(1.25), ..LabLevers::default() };
        let quinn = |config: ServeConfig| format!("{:?}", config.tuning.to_transport_config().expect("builds"));
        let set = quinn(lab_levers::apply(ServeConfig { lab, ..fx.config() }));
        assert!(set.contains("packet_threshold: 6") && set.contains("time_threshold: 1.25"), "{set}");
        let unset = quinn(lab_levers::apply(fx.config()));
        assert!(unset.contains("packet_threshold: 3") && unset.contains("time_threshold: 1.125"), "{unset}");
    }

    /// `--force-pool-reads` makes the store the server serves read every frame as a miss, where the
    /// same series unforced reads it from the page cache it was just written into.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn lab_lever_force_pool_reads_makes_every_read_a_miss() {
        let fx = Fixture::new(1);
        let open = || FrameStore::open(&fx.series).expect("open");
        let span = open().frame_span(0);
        let read = |store: FrameStore| store.read_at_nowait(&mut vec![0u8; span.len as usize], span.offset).expect("read");
        let whole = span.len as usize;
        if read(open()) != whole {
            eprintln!("SKIPPED: lab_lever_force_pool_reads_makes_every_read_a_miss: no RWF_NOWAIT hit on this mount");
            return;
        }
        for (force_pool_reads, want) in [(false, whole), (true, 0)] {
            let lab = LabLevers { force_pool_reads, ..LabLevers::default() };
            assert_eq!(read(lab.forcing_misses(open())), want, "force_pool_reads={force_pool_reads}");
        }
    }

    /// Under `--root`, `--send-window-follows-cwnd` gives each session two of its own series' largest frames, the bytes
    /// `--series` gives the same series; without the lever no session gets any.
    #[cfg(feature = "lab-levers")]
    #[tokio::test]
    async fn lab_lever_send_window_follows_cwnd_sizes_itself_to_the_session_s_series_under_root() {
        let fx = Fixture::new(3);
        let largest = {
            let store = FrameStore::open(&fx.series).expect("open");
            (0..store.frame_count()).map(|i| u64::from(store.frame_span(i).len)).max().expect("frames")
        };
        let root = || ServeConfig { series_path: None, root: Some(fx.root()), ..fx.config() };
        for (on, want) in [(false, None), (true, Some(2 * largest))] {
            let lab = LabLevers { send_window_follows_cwnd: on, ..LabLevers::default() };
            let tree = Sessions::new(&ServeConfig { lab: lab.clone(), ..root() }, Series::Tree(Arc::new(SeriesTree::new(fx.root()))));
            let store = tree.store_for("/TOMG/TOMG").await.expect("the root's series");
            assert_eq!(tree.lab.cwnd_ahead(&store), want, "--root, lever {on}");
            let one = Sessions::new(&ServeConfig { lab, ..fx.config() }, Series::One(Arc::clone(&store)));
            assert_eq!(one.lab.cwnd_ahead(&store), want, "--series, lever {on}");
        }
    }

    /// With `send_window_follows_cwnd` an ask during a fill waits behind what the window allows —
    /// cwnd, two frames, and the frame the window cut — not behind the 1.25 MB the client's
    /// credit lets the server queue. The server hears no ACK while the client asks, so nothing
    /// written leaves the window. `docs/transport/link-conditions.md` §ASKAHEAD.
    #[cfg(feature = "lab-levers")]
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn an_ask_during_a_fill_waits_behind_no_more_than_the_send_window() {
        const CWND_ALLOWANCE: usize = 64 * 1024;
        let frames = 32u32;
        let fx = Fixture::new(frames);
        // The allowance is sized for Cubic's 12 000-byte start; BBR starts at 240 000.
        let tuning = TransportTuning { congestion: crate::transport::tuning::Congestion::CubicRestart, ..TransportTuning::default() };
        let lab = LabLevers { send_window_follows_cwnd: true, ..LabLevers::default() };
        let (port, server) = serving(ServeConfig { lab, tuning, ..fx.config() }).await;

        // The server's datagrams are dropped while `dark`; the client's always pass.
        let front = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        let relay = front.local_addr().expect("relay addr");
        let back = tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay");
        back.connect(("127.0.0.1", port)).await.expect("relay upstream");
        let dark = Arc::new(std::sync::atomic::AtomicBool::new(false));
        let darkened = dark.clone();
        let relaying = tokio::spawn(async move {
            let (mut up, mut down) = (vec![0u8; 65536], vec![0u8; 65536]);
            let mut client = None;
            loop {
                tokio::select! {
                    Ok((n, from)) = front.recv_from(&mut up) => {
                        client = Some(from);
                        back.send(&up[..n]).await.ok();
                    }
                    Ok(n) = back.recv(&mut down) => {
                        if let (false, Some(to)) = (darkened.load(std::sync::atomic::Ordering::Relaxed), client) {
                            front.send_to(&down[..n], to).await.ok();
                        }
                    }
                }
            }
        });

        let connection = client(pinned(fx.cert_hash))
            .connect(format!("https://{relay}/"))
            .await
            .expect("session");
        let (mut control, _recv) = open_control(&connection).await;
        dark.store(true, std::sync::atomic::Ordering::Relaxed);
        write_fod_msg(&mut control, &FodMsg::StreamFrames { from: 0, to: frames - 1 }).await.expect("fill");
        tokio::time::sleep(Duration::from_millis(300)).await;
        write_fod_msg(&mut control, &FodMsg::RequestFrame { frame: frames - 1 }).await.expect("ask");
        tokio::time::sleep(Duration::from_millis(300)).await;
        dark.store(false, std::sync::atomic::Ordering::Relaxed);

        let mut media = Frames(connection.clone());
        let mut ahead = 0;
        loop {
            let (idx, codestream) = tokio::time::timeout(Duration::from_secs(10), media.next())
                .await
                .expect("the ask never arrived");
            if idx == frames - 1 {
                break;
            }
            ahead += 8 + codestream.len();
        }
        let window = CWND_ALLOWANCE + 3 * (8 + pattern(frames - 1).len());
        assert!(ahead > 0, "the fill wrote nothing before the ask: the test bounded nothing");
        assert!(ahead <= window, "the ask waited behind {ahead} bytes, more than the window's {window}");
        relaying.abort();
        server.abort();
    }

    /// With an exact file, an exact ask's write does not hold the session: with the exact frame's write held by a
    /// client that never reads its stream, a view ask made after it still arrives whole.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn with_an_exact_file_a_view_ask_arrives_while_an_exact_write_is_held() {
        let fx = Fixture::new(4);
        let (port, server) = serving(fx.paired(4)).await;
        let mut config = pinned(fx.cert_hash);
        let mut transport = wtransport::quinn::TransportConfig::default();
        transport.stream_receive_window(wtransport::quinn::VarInt::from_u32(16 * 1024));
        config.quic_config_mut().transport_config(Arc::new(transport));
        let connection = client(config).connect(format!("https://127.0.0.1:{}/{PAIRED}", port)).await.expect("session");
        let (mut control, _recv) = open_control(&connection).await;

        write_fod_msg(&mut control, &FodMsg::RequestFrame { frame: 5 }).await.expect("exact ask");
        let _held = tokio::time::timeout(Duration::from_secs(5), connection.accept_uni()).await.expect("no stream").expect("uni");
        write_fod_msg(&mut control, &FodMsg::RequestFrame { frame: 1 }).await.expect("view ask");
        let mut view = tokio::time::timeout(Duration::from_secs(5), connection.accept_uni())
            .await
            .expect("the view ask's stream never opened: the exact write held the session")
            .expect("uni");
        let (idx, body) = tokio::time::timeout(Duration::from_secs(5), read_envelope(&mut view)).await.expect("the view ask never ended");
        assert_eq!((idx, body == pattern(1)), (1, true), "the second stream is not the view ask, whole");
        server.abort();
    }

    /// With an exact file, a view ask made while exact frames wait unsent in quinn ends before the last of them: its stream's
    /// header, queued at 0 before its rank is set, is not held under the exact band. The server's datagrams are dropped
    /// while the asks are made, so the exact frames are still queued when the view ask is read.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn with_an_exact_file_a_view_ask_is_not_held_behind_exact_frames_queued() {
        let (view, exact) = (1u32, 8u32..16);
        let fx = Fixture::new(8);
        let (port, server) = serving(fx.paired(8)).await;

        let front = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        let relay = front.local_addr().expect("relay addr");
        let back = tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay");
        back.connect(("127.0.0.1", port)).await.expect("relay upstream");
        let dark = Arc::new(std::sync::atomic::AtomicBool::new(false));
        let darkened = dark.clone();
        let relaying = tokio::spawn(async move {
            let (mut up, mut down) = (vec![0u8; 65536], vec![0u8; 65536]);
            let mut client = None;
            loop {
                tokio::select! {
                    Ok((n, from)) = front.recv_from(&mut up) => {
                        client = Some(from);
                        back.send(&up[..n]).await.ok();
                    }
                    Ok(n) = back.recv(&mut down) => {
                        if let (false, Some(to)) = (darkened.load(std::sync::atomic::Ordering::Relaxed), client) {
                            front.send_to(&down[..n], to).await.ok();
                        }
                    }
                }
            }
        });

        let connection = client(pinned(fx.cert_hash)).connect(format!("https://{relay}/{PAIRED}")).await.expect("session");
        let (mut control, _recv) = open_control(&connection).await;
        dark.store(true, std::sync::atomic::Ordering::Relaxed);
        for frame in exact.clone() {
            write_fod_msg(&mut control, &FodMsg::RequestFrame { frame }).await.expect("exact ask");
        }
        tokio::time::sleep(Duration::from_millis(300)).await;
        write_fod_msg(&mut control, &FodMsg::RequestFrame { frame: view }).await.expect("view ask");
        tokio::time::sleep(Duration::from_millis(300)).await;
        dark.store(false, std::sync::atomic::Ordering::Relaxed);

        let (done, mut ended) = tokio::sync::mpsc::unbounded_channel();
        for _ in 0..=exact.len() {
            let mut uni = tokio::time::timeout(Duration::from_secs(10), connection.accept_uni()).await.expect("a frame never came").expect("uni");
            let done = done.clone();
            tokio::spawn(async move { done.send(read_envelope(&mut uni).await.0).ok() });
        }
        let mut order = Vec::new();
        while order.len() <= exact.len() {
            order.push(tokio::time::timeout(Duration::from_secs(10), ended.recv()).await.expect("a frame never ended").expect("frame"));
        }
        assert!(order.iter().any(|&i| i == view), "the view ask never arrived: {order:?}");
        assert_ne!(order.last(), Some(&view), "the view ask ended after every exact frame queued before it: {order:?}");
        relaying.abort();
        server.abort();
    }

    /// **An ask `≥ N` reads the exact file at `i − N`, and an ask under `N` the view's**: entry `N + i` comes back as the
    /// exact file's entry `i`, so a session served from two files sees the indexes one bundle would give it.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn with_an_exact_file_an_exact_ask_reads_the_exact_file() {
        let fx = Fixture::new(4);
        let (port, server) = serving(fx.paired(3)).await;
        against(server, async {
            let connection = dial(port, fx.cert_hash, PAIRED).await;
            let (mut control, _recv) = open_control(&connection).await;
            for frame in [6, 1, 4] {
                write_fod_msg(&mut control, &FodMsg::RequestFrame { frame }).await.expect("ask");
                let mut media = tokio::time::timeout(Duration::from_secs(5), connection.accept_uni()).await.expect("no stream").expect("uni");
                let (idx, body) = tokio::time::timeout(Duration::from_secs(5), read_envelope(&mut media)).await.expect("no frame");
                assert_eq!((idx, body == pattern(frame)), (frame, true), "entry {frame} did not come from its file");
            }
        })
        .await;
    }

    /// **An exact file named but missing serves the view and refuses each ask `≥ N`**, as out of range.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn an_exact_file_missing_serves_the_view_and_refuses_exact_asks() {
        let fx = Fixture::new(4);
        let (port, server) = serving(fx.paired(4)).await;
        against(server, async {
            let connection = dial(port, fx.cert_hash, "TOMG/TOMG?exact=NONE").await;
            let (mut control, mut recv) = open_control(&connection).await;
            write_fod_msg(&mut control, &FodMsg::RequestFrame { frame: 2 }).await.expect("view ask");
            let mut media = tokio::time::timeout(Duration::from_secs(5), connection.accept_uni()).await.expect("no stream").expect("uni");
            let (idx, body) = tokio::time::timeout(Duration::from_secs(5), read_envelope(&mut media)).await.expect("no frame");
            assert_eq!((idx, body == pattern(2)), (2, true), "the view was not served");
            write_fod_msg(&mut control, &FodMsg::RequestFrame { frame: 4 }).await.expect("exact ask");
            let refusal = tokio::time::timeout(Duration::from_secs(5), read_fod_msg(&mut recv)).await.expect("no refusal").expect("refusal");
            assert!(matches!(refusal, Some(FodMsg::FrameError { frame_index: 4, .. })), "the exact ask got {refusal:?}");
        })
        .await;
    }

    /// **A WebSocket session of a paired view serves an ask `≥ N`** from the exact file, as its WebTransport one does.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_websocket_session_of_a_paired_view_reads_the_exact_file() {
        use futures_util::{SinkExt, StreamExt};
        use tokio_tungstenite::tungstenite::Message;
        let fx = Fixture::new(4);
        let (port, server) = serving(ServeConfig { websocket: true, ..fx.paired(3) }).await;
        against(server, async {
            let mut ws = ws_dial(port, &fx.cert_pem, PAIRED).await;
            let ask = serde_json::to_string(&FodMsg::RequestFrame { frame: 6 }).unwrap();
            ws.send(Message::text(ask)).await.expect("exact ask");
            let mut wire = Vec::new();
            while wire.len() < 4 || wire.len() < 4 + u32::from_be_bytes(wire[..4].try_into().unwrap()) as usize {
                match tokio::time::timeout(Duration::from_secs(5), ws.next()).await.expect("no frame") {
                    Some(Ok(Message::Binary(chunk))) => wire.extend_from_slice(&chunk),
                    other => panic!("the exact ask got {other:?}"),
                }
            }
            let (idx, body) = unwrap(&wire[4..]).expect("envelope");
            assert_eq!((idx, body == &pattern(6)[..]), (6, true), "entry 6 did not come from the exact file");
        })
        .await;
    }

    /// The server's SETTINGS leave with its handshake flight: a client that loses everything it
    /// sends after its first flight — so the server's handshake can never complete — still
    /// receives the HTTP/3 control stream, opening with SETTINGS. Without
    /// `patches/wtransport-0.7.2-settings-in-handshake.patch` it never does.
    /// `docs/ARCHITECTURE.md` §Early SETTINGS.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn settings_ride_the_handshake_flight() {
        let fx = Fixture::new(1);
        let (port, server) = serving(fx.config()).await;
        assert_settings_before_the_handshake(port, fx.cert_hash).await;
        server.abort();
    }

    /// The same holds for a server that accepts its own QUIC connections and hands each to the
    /// library through `IncomingSessionFuture::with_quic_connecting`: its SETTINGS leave with its
    /// handshake flight too. Without the patch's `with_quic_connecting` change they never do.
    /// `docs/ARCHITECTURE.md` §Early SETTINGS.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn settings_ride_the_handshake_flight_from_a_quic_connecting() {
        let fx = Fixture::new(1);
        let identity = Identity::load_pemfiles(&fx.cert_pem, &fx.key_pem).await.expect("identity");
        let config = ServerConfig::builder()
            .with_bind_address("127.0.0.1:0".parse().unwrap())
            .with_identity(identity)
            .build();
        let endpoint = wtransport::quinn::Endpoint::server(
            config.quic_config().clone(),
            "127.0.0.1:0".parse().unwrap(),
        )
        .expect("quinn server");
        let port = endpoint.local_addr().expect("server addr").port();
        let server = tokio::spawn(async move {
            let incoming = endpoint.accept().await.expect("an incoming connection");
            let connecting = incoming.accept().expect("connecting");
            let _ = wtransport::endpoint::IncomingSessionFuture::with_quic_connecting(connecting)
                .await;
        });
        assert_settings_before_the_handshake(port, fx.cert_hash).await;
        server.abort();
    }

    /// Dials the server on `port` through a relay that stops forwarding the client's datagrams
    /// once the server has answered, and asserts the server's control stream arrives anyway.
    async fn assert_settings_before_the_handshake(port: u16, cert_hash: [u8; 32]) {
        let front = tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay");
        let relay = front.local_addr().expect("relay addr");
        let back = tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay");
        back.connect(("127.0.0.1", port)).await.expect("relay upstream");
        tokio::spawn(async move {
            let (mut up, mut down) = (vec![0u8; 65536], vec![0u8; 65536]);
            let (mut client, mut answered) = (None, false);
            loop {
                tokio::select! {
                    Ok((n, from)) = front.recv_from(&mut up) => {
                        client = Some(from);
                        if !answered {
                            back.send(&up[..n]).await.ok();
                        }
                    }
                    Ok(n) = back.recv(&mut down) => {
                        answered = true;
                        if let Some(to) = client {
                            front.send_to(&down[..n], to).await.ok();
                        }
                    }
                }
            }
        });

        let endpoint = quinn_client(&pinned(cert_hash), None);
        let connection = endpoint
            .connect(relay, "localhost")
            .expect("connect")
            .await
            .expect("client side of the handshake");
        let mut control = tokio::time::timeout(Duration::from_secs(3), connection.accept_uni())
            .await
            .expect("no server stream before the server's handshake completed")
            .expect("accept uni");
        let mut head = [0u8; 2];
        control.read_exact(&mut head).await.expect("control stream head");
        assert_eq!(head, [0x00, 0x04], "not a control stream opening with SETTINGS");
    }

    /// A server whose whole first flight is lost probes every space it sent in, so its handshake
    /// flight rides the ServerHello's probe and its 0.5-RTT SETTINGS reach the client one round
    /// trip after the client's handshake completes — when an unpatched server's would. Without
    /// `patches/quinn-proto-0.11.19-probe-every-space.patch` they wait for the ACK of
    /// HANDSHAKE_DONE to be declared lost: two round trips. `docs/ARCHITECTURE.md` §What early SETTINGS cost.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_lost_first_flight_is_repeated_whole() {
        const ONE_WAY: Duration = Duration::from_millis(50);
        let fx = Fixture::new(1);
        let (port, server) = serving(fx.config()).await;

        // Every datagram is delayed ONE_WAY; the server's burst in the first ONE_WAY after its
        // first datagram — its first flight — is dropped.
        let front = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        let relay = front.local_addr().expect("relay addr");
        let back = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        back.connect(("127.0.0.1", port)).await.expect("relay upstream");
        let swallowed = Arc::new(std::sync::atomic::AtomicUsize::new(0));
        let dropped = swallowed.clone();
        tokio::spawn(async move {
            let (mut up, mut down) = (vec![0u8; 65536], vec![0u8; 65536]);
            let mut client = None;
            let mut first_answer: Option<tokio::time::Instant> = None;
            loop {
                tokio::select! {
                    Ok((n, from)) = front.recv_from(&mut up) => {
                        client = Some(from);
                        let (back, d) = (back.clone(), up[..n].to_vec());
                        tokio::spawn(async move {
                            tokio::time::sleep(ONE_WAY).await;
                            back.send(&d).await.ok();
                        });
                    }
                    Ok(n) = back.recv(&mut down) => {
                        let now = tokio::time::Instant::now();
                        if now - *first_answer.get_or_insert(now) < ONE_WAY {
                            dropped.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                            continue;
                        }
                        let (front, d, to) = (front.clone(), down[..n].to_vec(), client);
                        tokio::spawn(async move {
                            tokio::time::sleep(ONE_WAY).await;
                            if let Some(to) = to {
                                front.send_to(&d, to).await.ok();
                            }
                        });
                    }
                }
            }
        });

        // The client's own Initial retransmit would land beside the server's probe, both ~1 s;
        // racing them is not this test's claim, so the client waits 3 s before it repeats.
        let endpoint = quinn_client(&pinned(fx.cert_hash), Some(Duration::from_secs(1)));
        let connection = endpoint
            .connect(relay, "localhost")
            .expect("connect")
            .await
            .expect("client side of the handshake");
        let handshake_done = std::time::Instant::now();
        let _control = tokio::time::timeout(Duration::from_secs(5), connection.accept_uni())
            .await
            .expect("no control stream in 5 s")
            .expect("accept uni");
        let late = handshake_done.elapsed();
        assert!(
            swallowed.load(std::sync::atomic::Ordering::Relaxed) > 0,
            "the relay dropped nothing: the test did not lose the first flight"
        );
        assert!(
            late < ONE_WAY * 3,
            "the control stream came {late:?} after the handshake: the lost SETTINGS waited on HANDSHAKE_DONE"
        );
        server.abort();
    }

    /// A client whose ClientHello spans two datagrams, the second arriving after the server has
    /// answered the first, still gets a session: the stream budget the client's transport
    /// parameters grant is there when it opens. Opened from the first datagram, as
    /// `patches/wtransport-0.7.2-settings-in-handshake.patch` did until it waited for the whole
    /// ClientHello, the server never sends SETTINGS. `docs/ARCHITECTURE.md` §Early SETTINGS.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_client_hello_in_two_datagrams_still_gets_its_session() {
        let fx = Fixture::new(1);
        let (port, server) = serving(fx.config()).await;

        // The client's second datagram is held 100 ms; every other passes at once.
        let front = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        let relay = front.local_addr().expect("relay addr");
        let back = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        back.connect(("127.0.0.1", port)).await.expect("relay upstream");
        tokio::spawn(async move {
            let (mut up, mut down) = (vec![0u8; 65536], vec![0u8; 65536]);
            let (mut client, mut sent) = (None, 0);
            loop {
                tokio::select! {
                    Ok((n, from)) = front.recv_from(&mut up) => {
                        client = Some(from);
                        sent += 1;
                        let (back, d) = (back.clone(), up[..n].to_vec());
                        let hold = if sent == 2 { Duration::from_millis(100) } else { Duration::ZERO };
                        tokio::spawn(async move {
                            tokio::time::sleep(hold).await;
                            back.send(&d).await.ok();
                        });
                    }
                    Ok(n) = back.recv(&mut down) => {
                        if let Some(to) = client {
                            front.send_to(&down[..n], to).await.ok();
                        }
                    }
                }
            }
        });

        let endpoint = client(long_hello(fx.cert_hash));
        tokio::time::timeout(Duration::from_secs(3), endpoint.connect(format!("https://{relay}/")))
            .await
            .expect("no session in 3 s: the server's SETTINGS never left")
            .expect("session");
        server.abort();
    }

    /// The server's half-RTT flight is at most two datagrams, its NEW_CONNECTION_IDs and the
    /// control stream in one packet, inside the four Firefox keeps before it can decrypt them
    /// (neqo's `SavedDatagrams::CAPACITY`). Written in pieces, the control stream left in up to
    /// four packets whenever quinn's driver ran beside the writer; Firefox dropped the fifth, and
    /// its loss held the fill near the initial window for seconds.
    /// docs/transport/transport-conclusions.md §3, Firefox's 6 s stall.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn the_half_rtt_flight_fits_what_a_client_keeps_undecrypted() {
        const DIALS: usize = 40;
        let fx = Fixture::new(1);
        // Each relayed dial's session is held to the idle timeout; crowded, the server would answer with a Retry.
        let uncrowded = AdmissionLimits { max_sessions_per_address: 4 * DIALS, ..AdmissionLimits::default() };
        let (port, server) = serving(ServeConfig { admission: uncrowded, ..fx.config() }).await;
        let mut flights = Vec::new();
        for _ in 0..DIALS {
            flights.push(half_rtt_datagrams(port, fx.cert_hash).await);
        }
        server.abort();
        let worst = flights.iter().max().copied().unwrap_or(0);
        assert!(flights.iter().all(|&n| n > 0), "a dial saw no 1-RTT datagram in the first flight: {flights:?}");
        assert!(worst <= 2, "a half-RTT flight of {worst} datagrams carrying 1-RTT packets: {flights:?}");
    }

    /// One dial through a relay that holds the server's datagrams 50 ms, so nothing the server
    /// sends in that span answers the client: the datagrams of its first flight that carry a
    /// 1-RTT packet. Only those addressed to this dial's connection count: an earlier dial's
    /// session is still open, and the server's datagrams for it reach this relay whenever its
    /// socket is given the port that dial's relay had.
    async fn half_rtt_datagrams(port: u16, cert_hash: [u8; 32]) -> usize {
        const HOLD: Duration = Duration::from_millis(50);
        // Firefox's ClientHello spans two datagrams, the second 3.4 ms behind the first here.
        const HELLO_GAP: Duration = Duration::from_micros(3400);
        let front = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        let relay = front.local_addr().expect("relay addr");
        let back = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        back.connect(("127.0.0.1", port)).await.expect("relay upstream");
        let seen = Arc::new(std::sync::Mutex::new(Vec::new()));
        let log = seen.clone();
        let relaying = tokio::spawn(async move {
            let (mut up, mut down) = (vec![0u8; 65536], vec![0u8; 65536]);
            let (mut client, mut sent, mut own) = (None, 0, None);
            loop {
                tokio::select! {
                    Ok((n, from)) = front.recv_from(&mut up) => {
                        client = Some(from);
                        sent += 1;
                        if sent == 1 {
                            own = Some(source_cid(&up[..n]).to_vec());
                        }
                        if sent == 2 {
                            tokio::time::sleep(HELLO_GAP).await;
                        }
                        back.send(&up[..n]).await.ok();
                    }
                    Ok(n) = back.recv(&mut down) => {
                        if own.as_deref().is_some_and(|cid| addressed_to(&down[..n], cid)) {
                            log.lock().unwrap().push((tokio::time::Instant::now(), carries_one_rtt(&down[..n])));
                        }
                        let (front, d, to) = (front.clone(), down[..n].to_vec(), client);
                        tokio::spawn(async move {
                            tokio::time::sleep(HOLD).await;
                            if let Some(to) = to {
                                front.send_to(&d, to).await.ok();
                            }
                        });
                    }
                }
            }
        });
        let endpoint = quinn_client(&long_hello(cert_hash), None);
        let connection = tokio::time::timeout(Duration::from_secs(5), endpoint.connect(relay, "localhost").expect("connect"))
            .await
            .expect("no handshake in 5 s")
            .expect("client side of the handshake");
        tokio::time::sleep(HOLD).await;
        connection.close(0u32.into(), b"");
        relaying.abort();
        let seen = seen.lock().unwrap().clone();
        let first = seen.first().map(|(at, _)| *at).expect("the server answered nothing");
        seen.iter().filter(|(at, one_rtt)| *at < first + HOLD && *one_rtt).count()
    }

    /// RFC 9000 §17: a datagram's packets in turn, long headers skipped by their Length, until a
    /// short header — always the last.
    /// RFC 9000 §17.2: a long header's Source Connection ID, after the version and the Destination's.
    fn source_cid(datagram: &[u8]) -> &[u8] {
        let length = 6 + usize::from(datagram[5]);
        &datagram[length + 1..length + 1 + usize::from(datagram[length])]
    }

    /// RFC 9000 §17: whether a datagram's first packet is addressed to `cid`.
    fn addressed_to(datagram: &[u8], cid: &[u8]) -> bool {
        let destination = if datagram[0] & 0x80 == 0 {
            datagram.get(1..1 + cid.len())
        } else {
            datagram.get(6..6 + usize::from(datagram[5]))
        };
        destination == Some(cid)
    }

    fn carries_one_rtt(mut datagram: &[u8]) -> bool {
        fn varint(b: &[u8]) -> (usize, usize) {
            let len = 1 << (b[0] >> 6);
            (b[1..len].iter().fold(usize::from(b[0] & 0x3f), |v, &x| v << 8 | usize::from(x)), len)
        }
        while let Some(&first) = datagram.first() {
            if first & 0x80 == 0 {
                return true;
            }
            let mut at = 5;
            at += 1 + usize::from(datagram[at]);
            at += 1 + usize::from(datagram[at]);
            if first & 0x30 == 0 {
                let (token, n) = varint(&datagram[at..]);
                at += n + token;
            }
            let (length, n) = varint(&datagram[at..]);
            datagram = &datagram[(at + n + length).min(datagram.len())..];
        }
        false
    }

    /// A session's frames, one a stream, as their streams are accepted: not always the order
    /// the server opened them, whose ranks `link.rs`'s tests check.
    struct Frames(wtransport::Connection);

    impl Frames {
        async fn next(&mut self) -> (u32, Vec<u8>) {
            let mut uni = self.0.accept_uni().await.expect("accept a frame's uni");
            read_envelope(&mut uni).await
        }

        /// The indices of the next `n` frames, sorted, each checked whole.
        async fn whole(&mut self, n: u32) -> Vec<u32> {
            let mut got = Vec::new();
            for _ in 0..n {
                let (idx, codestream) = tokio::time::timeout(Duration::from_secs(10), self.next())
                    .await
                    .expect("frame never arrived");
                assert_eq!(codestream, pattern(idx), "frame {idx} came back wrong");
                got.push(idx);
            }
            got.sort_unstable();
            got
        }
    }

    /// A server on a series of `frames` frames, and one session on it: `body` gets its control
    /// stream and its frames.
    async fn wire_test<F, Fut>(frames: u32, body: F)
    where
        F: FnOnce(SendStream, Frames) -> Fut,
        Fut: Future<Output = ()>,
    {
        let fx = Fixture::new(frames);
        let (port, server) = serving(fx.config()).await;
        let connection = dial(port, fx.cert_hash, "").await;
        let (control, _control_recv) = open_control(&connection).await;
        body(control, Frames(connection.clone())).await;
        server.abort();
    }

    /// A client that asks every frame and says goodbye at once still gets every frame:
    /// the session's end waits for its frames' streams to be acknowledged. Raw QUIC, whose client
    /// keeps the streams it received past the close; a WebTransport client library may not.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_goodbye_right_after_the_asks_still_gets_every_frame() {
        let frames = 24u32;
        let fx = Fixture::new(frames);
        let (port, server) = serving(ServeConfig { raw_quic: true, ..fx.config() }).await;
        let connection = dial_raw(&fx, port).await.expect("raw QUIC");
        let (mut control, _recv) = connection.open_bi().await.expect("control");
        for frame in 0..frames {
            control.write_all(&fod::encode_fod_msg(&FodMsg::RequestFrame { frame }).unwrap()).await.expect("ask");
        }
        control.finish().expect("finish");
        let mut got = Vec::new();
        for _ in 0..frames {
            let mut uni = tokio::time::timeout(Duration::from_secs(10), connection.accept_uni())
                .await
                .expect("frame never arrived")
                .expect("a frame was lost at the goodbye");
            let bytes = uni.read_to_end(usize::MAX).await.expect("a frame cut at the goodbye");
            let (idx, codestream) = unwrap(&bytes[4..]).expect("envelope");
            assert_eq!(codestream, pattern(idx), "frame {idx} came back wrong");
            got.push(idx);
        }
        got.sort_unstable();
        assert_eq!(got, (0..frames).collect::<Vec<_>>(), "a frame was lost at the goodbye");
        server.abort();
    }

    /// `StreamFrames { from, to }` recites that range, nothing outside it.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn stream_frames_range_arrives_whole_and_alone() {
        wire_test(6, |mut control, mut media| async move {
            control
                .write_all(
                    &fod::encode_fod_msg(&FodMsg::StreamFrames { from: 1, to: 3 })
                    .unwrap(),
                )
                .await
                .expect("ask");
            assert_eq!(media.whole(3).await, [1, 2, 3], "the fill sent other frames than its range");
            let extra =
                tokio::time::timeout(Duration::from_millis(200), media.next()).await;
            assert!(extra.is_err(), "fill sent a frame past `to`");
        })
        .await;
    }

    /// `EndStream` after the fill has started stops it before the series ends.
    /// Does not pin the last frame delivered — QUIC may already hold one.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn end_stream_stops_a_fill_on_the_wire() {
        // Past the client's 100 concurrent streams, so the fill cannot be all written before `EndStream`.
        let frames = 160u32;
        wire_test(frames, |mut control, mut media| async move {
            control
                .write_all(
                    &fod::encode_fod_msg(&FodMsg::StreamFrames { from: 0, to: frames - 1 })
                    .unwrap(),
                )
                .await
                .expect("ask");
            tokio::time::timeout(Duration::from_secs(10), media.next())
                .await
                .expect("at least one frame arrived");
            control
                .write_all(&fod::encode_fod_msg(&FodMsg::EndStream).unwrap())
                .await
                .expect("end");
            let mut got = 1u32;
            while tokio::time::timeout(Duration::from_millis(400), media.next())
                .await
                .is_ok()
            {
                got += 1;
            }
            assert!(
                got < frames,
                "EndStream let the fill run to the end ({got}/{frames})"
            );
        })
        .await;
    }

    /// A FIN on the control stream mid-fill ends the fill at its next frame: what the fill had let
    /// onto the wire arrives, nothing after. `docs/WIRE.md` §A goodbye is not an error.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_fin_mid_fill_ends_the_fill_at_its_next_frame() {
        // Past the client's 100 concurrent streams, so the fill waits on the client while the FIN lands.
        let frames = 200u32;
        wire_test(frames, |mut control, mut media| async move {
            let ask = fod::encode_fod_msg(&FodMsg::StreamFrames { from: 0, to: frames - 1 }).unwrap();
            control.write_all(&ask).await.expect("ask");
            tokio::time::sleep(Duration::from_millis(300)).await;
            control.finish().await.expect("finish");
            tokio::time::sleep(Duration::from_millis(300)).await;
            let mut got = 0u32;
            while let Ok(Ok(mut uni)) = tokio::time::timeout(Duration::from_millis(400), media.0.accept_uni()).await {
                read_envelope(&mut uni).await;
                got += 1;
            }
            assert!(got <= 100 + 1, "the fill ran on after the FIN: {got} of {frames} frames");
        })
        .await;
    }

    /// **An ask is not queued behind the fill.** With the whole fill written and the server's
    /// datagrams lost while the ask comes, a fresh ask for the fill's last frame arrives whole in the
    /// server's first datagrams after the loss, which carry under half the fill and not that frame's
    /// own copy. `docs/adr/stream-shape.md` §Asks first.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn an_ask_finishes_ahead_of_the_fill_queued_before_it() {
        let (frames, asked) = (64u32, 63u32);
        let fx = Fixture::new(frames);
        let tuning = TransportTuning { send_window: Some(64 << 20), ..TransportTuning::default() };
        let (port, server) = serving(ServeConfig { tuning, raw_quic: true, ..fx.config() }).await;

        // The client's datagrams always pass; the server's, as many as the last count sent on `light`.
        let front = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        let relay = front.local_addr().expect("relay addr");
        let back = tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay");
        back.connect(("127.0.0.1", port)).await.expect("relay upstream");
        let mut written = crate::transport::link::written::watch(back.local_addr().expect("relay upstream addr"));
        let mut until_written = async |frame: u32, ask: bool| {
            let seen = async { while written.recv().await.expect("watched") != (frame, ask) {} };
            tokio::time::timeout(Duration::from_secs(10), seen).await.expect("the server never wrote it");
        };
        let (light, mut lights) = tokio::sync::mpsc::unbounded_channel();
        let relaying = tokio::spawn(async move {
            let (mut up, mut down) = (vec![0u8; 65536], vec![0u8; 65536]);
            let (mut client, mut passing) = (None, u32::MAX);
            loop {
                tokio::select! {
                    biased;
                    Some(count) = lights.recv() => {
                        // What the server sent before the count is dropped, however late the relay reads it.
                        while back.try_recv(&mut down).is_ok() {}
                        passing = count;
                    }
                    Ok((n, from)) = front.recv_from(&mut up) => {
                        client = Some(from);
                        back.send(&up[..n]).await.ok();
                    }
                    Ok(n) = back.recv(&mut down) => {
                        if let (1.., Some(to)) = (passing, client) {
                            passing -= 1;
                            front.send_to(&down[..n], to).await.ok();
                        }
                    }
                }
            }
        });

        // Raw QUIC, so no WebTransport client library stands between the arrival of a frame's stream and the test.
        let endpoint = quinn::Endpoint::client("127.0.0.1:0".parse().unwrap()).expect("client");
        let connection = dial_raw_from(&endpoint, &fx, relay).await.expect("raw QUIC");
        let (mut control, _recv) = connection.open_bi().await.expect("control");
        let ask = |msg| fod::encode_fod_msg(&msg).unwrap();
        light.send(0).expect("dark");
        control.write_all(&ask(FodMsg::StreamFrames { from: 0, to: frames - 1 })).await.expect("fill");
        until_written(frames - 1, false).await;
        control.write_all(&ask(FodMsg::RequestFrame { frame: asked })).await.expect("ask");
        until_written(asked, true).await;
        // About five times the asked frame's datagrams, a tenth of the fill's.
        light.send(600).expect("light");

        let (done, mut finished) = tokio::sync::mpsc::unbounded_channel();
        let accepting = tokio::spawn(async move {
            while let Ok(mut uni) = connection.accept_uni().await {
                let done = done.clone();
                tokio::spawn(async move {
                    let bytes = uni.read_to_end(usize::MAX).await.expect("a frame's stream");
                    done.send(unwrap(&bytes[4..]).expect("envelope").0).ok()
                });
            }
        });
        let mut whole = Vec::new();
        while let Ok(Some(idx)) = tokio::time::timeout(Duration::from_secs(3), finished.recv()).await {
            whole.push(idx);
        }
        assert!(whole.contains(&asked), "frame {asked} was not among the frames the first datagrams carried: {whole:?}");
        assert!(whole.len() <= frames as usize / 2, "the first datagrams carried most of the fill: {whole:?}");
        accepting.abort();
        relaying.abort();
        server.abort();
    }

    /// **A stream ranked after its first bytes are queued is sent at its rank**, as `Media::send` ranks a frame's
    /// stream after wtransport has queued its header at quinn's default: with the server's datagrams lost while 48
    /// fill streams and then an ask are queued, the ask arrives whole before most fill streams have a byte, through
    /// a relay that forwards the server's datagrams at a fixed rate, as a path's bottleneck does.
    /// `docs/transport/evidence/ask-behind-fill-headers.md`.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_stream_ranked_after_its_header_is_queued_is_sent_at_its_rank() {
        let fills = 48usize;
        let fx = Fixture::new(1);
        let tuning = TransportTuning { send_window: Some(64 << 20), ..TransportTuning::default() };
        let config = ServeConfig { raw_quic: true, tuning, ..fx.config() };
        let identity = Identity::load_pemfiles(&config.cert_pem, &config.key_pem).await.expect("identity");
        let (endpoint, _) = build_endpoint(&config, &identity).expect("endpoint");
        let port = endpoint.local_addr().expect("bound").port();
        let accepted = tokio::spawn(async move {
            let server = endpoint.accept().await.expect("incoming").await.expect("handshake");
            (endpoint, server)
        });

        // The server's datagrams are dropped while `dark`; the client's always pass.
        let front = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        let relay = front.local_addr().expect("relay addr");
        let back = tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay");
        back.connect(("127.0.0.1", port)).await.expect("relay upstream");
        let dark = Arc::new(std::sync::atomic::AtomicBool::new(false));
        let darkened = dark.clone();
        let (queue, mut queued) = tokio::sync::mpsc::unbounded_channel::<(Vec<u8>, SocketAddr)>();
        let bottleneck = front.clone();
        // One datagram per 20 µs; unpaced, the window behind the ask lands with it. docs/transport/evidence/ask-behind-fill-headers.md.
        let pacing = tokio::spawn(async move {
            let mut next = tokio::time::Instant::now();
            while let Some((datagram, to)) = queued.recv().await {
                next = next.max(tokio::time::Instant::now());
                tokio::time::sleep_until(next).await;
                next += Duration::from_micros(20);
                bottleneck.send_to(&datagram, to).await.ok();
            }
        });
        let relaying = tokio::spawn(async move {
            let (mut up, mut down) = (vec![0u8; 65536], vec![0u8; 65536]);
            let mut client = None;
            loop {
                tokio::select! {
                    Ok((n, from)) = front.recv_from(&mut up) => {
                        client = Some(from);
                        back.send(&up[..n]).await.ok();
                    }
                    Ok(n) = back.recv(&mut down) => {
                        if let (false, Some(to)) = (darkened.load(std::sync::atomic::Ordering::Relaxed), client) {
                            queue.send((down[..n].to_vec(), to)).ok();
                        }
                    }
                }
            }
        });

        let client = quinn::Endpoint::client("127.0.0.1:0".parse().unwrap()).expect("client");
        let connection = dial_raw_from(&client, &fx, relay).await.expect("raw QUIC");
        let (_endpoint, server) = accepted.await.expect("accept task");
        dark.store(true, std::sync::atomic::Ordering::Relaxed);
        let header = [0x54u8, 0, 0];
        let mut streams = Vec::new();
        for (rank, body) in (0..fills).map(|k| (-(k as i32), 64 << 10)).chain([(i32::MAX, 64 << 10)]) {
            let mut uni = server.open_uni().await.expect("open");
            uni.write_all(&header).await.expect("header");
            uni.set_priority(rank).expect("rank");
            uni.write_all(&vec![1u8; body]).await.expect("body");
            uni.finish().expect("finish");
            streams.push(uni);
        }
        tokio::time::sleep(Duration::from_millis(300)).await;
        dark.store(false, std::sync::atomic::Ordering::Relaxed);

        let mut fill = Vec::new();
        for _ in 0..fills {
            fill.push(connection.accept_uni().await.expect("fill stream"));
        }
        let mut ask = connection.accept_uni().await.expect("ask stream");
        tokio::time::timeout(Duration::from_secs(10), ask.read_to_end(1 << 20))
            .await
            .expect("the ask arrived")
            .expect("read");
        let mut begun = 0;
        for stream in &mut fill {
            if let Ok(Ok(Some(_))) = tokio::time::timeout(Duration::ZERO, stream.read_chunk(usize::MAX, true)).await {
                begun += 1;
            }
        }
        assert!(begun < fills / 4, "{begun} of {fills} fill streams had bytes when the ask ended");
        drop(streams);
        relaying.abort();
        pacing.abort();
    }

    /// A data request during a fill ends the fill and is then served.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn request_frame_during_fill_switches_to_on_demand() {
        wire_test(6, |mut control, mut media| async move {
            let mut bytes = fod::encode_fod_msg(&FodMsg::StreamFrames { from: 0, to: 5 })
            .unwrap();
            bytes.extend(fod::encode_fod_msg(&FodMsg::RequestFrame { frame: 5 }).unwrap());
            control.write_all(&bytes).await.expect("fill+switch");

            let (first, _) =
                tokio::time::timeout(Duration::from_secs(10), media.next())
                    .await
                    .expect("a frame");
            assert!(
                first == 0 || first == 5,
                "first frame after a switch should be the fill head or the ask, not {first}"
            );
            if first == 0 {
                let (second, body) =
                    tokio::time::timeout(Duration::from_secs(10), media.next())
                        .await
                        .expect("on-demand frame");
                assert_eq!(second, 5, "fill kept reciting after the mode switch");
                assert_eq!(body, pattern(5));
            } else {
                assert_eq!(first, 5);
            }
        })
        .await;
    }

    /// A relay to the server on `port` that drops the server's datagrams while `lit` holds false, and a watch on the frames
    /// the server writes to it.
    async fn dimmable_relay(
        port: u16,
    ) -> (
        SocketAddr,
        tokio::sync::mpsc::UnboundedReceiver<(u32, bool)>,
        tokio::sync::watch::Sender<bool>,
    ) {
        let front = tokio::net::UdpSocket::bind("127.0.0.1:0")
            .await
            .expect("relay");
        let relay = front.local_addr().expect("relay addr");
        let back = tokio::net::UdpSocket::bind("127.0.0.1:0")
            .await
            .expect("relay");
        back.connect(("127.0.0.1", port))
            .await
            .expect("relay upstream");
        let written =
            crate::transport::link::written::watch(back.local_addr().expect("relay upstream addr"));
        let (lit, light) = tokio::sync::watch::channel(true);
        tokio::spawn(async move {
            let (mut up, mut down, mut client) = (vec![0u8; 65536], vec![0u8; 65536], None);
            loop {
                tokio::select! {
                    Ok((n, from)) = front.recv_from(&mut up) => {
                        client = Some(from);
                        back.send(&up[..n]).await.ok();
                    }
                    Ok(n) = back.recv(&mut down) => {
                        let on = *light.borrow();
                        if let (true, Some(to)) = (on, client) {
                            front.send_to(&down[..n], to).await.ok();
                        }
                    }
                }
            }
        });
        (relay, written, lit)
    }

    /// Frames as they arrive whole, each checked against the fixture, until none comes for `quiet`; in order of index.
    async fn whole_frames(connection: &quinn::Connection, quiet: Duration) -> Vec<u32> {
        let mut got = whole_frames_each(connection, quiet).await;
        got.sort_unstable();
        got
    }

    /// As `whole_frames`, each counted as often as it arrived, in the order they arrived.
    async fn whole_frames_each(connection: &quinn::Connection, quiet: Duration) -> Vec<u32> {
        let mut got = Vec::new();
        while let Ok(Ok(mut uni)) = tokio::time::timeout(quiet, connection.accept_uni()).await {
            let bytes = tokio::time::timeout(Duration::from_secs(10), uni.read_to_end(usize::MAX))
                .await
                .expect("a frame's stream never ended")
                .expect("a frame's stream");
            let (idx, codestream) = unwrap(&bytes[4..]).expect("envelope");
            assert_eq!(
                codestream,
                &pattern(idx)[..],
                "frame {idx} came back cut or wrong"
            );
            got.push(idx);
        }
        got
    }

    /// A frame a want names again while its stream is written and unacknowledged is not written again, and the frames
    /// the next want drops before the bound let them begin are never written. Mutant: the walk's open and delivered
    /// frames not passed over (frame 0 arrives twice).
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn with_want_skips_open_an_open_frame_is_written_once_and_arrives_whole() {
        let fx = Fixture::new(32);
        let (port, server) = serving(ServeConfig { raw_quic: true, ..fx.config() }).await;
        let (relay, mut written, lit) = dimmable_relay(port).await;
        let endpoint = quinn::Endpoint::client("127.0.0.1:0".parse().unwrap()).expect("client");
        let connection = dial_raw_from(&endpoint, &fx, relay)
            .await
            .expect("raw QUIC");
        let (mut control, _recv) = connection.open_bi().await.expect("control");
        let want = |order: Vec<[u32; 2]>| fod::encode_fod_msg(&FodMsg::Want { order }).unwrap();
        async fn until_written(
            written: &mut tokio::sync::mpsc::UnboundedReceiver<(u32, bool)>,
            frame: u32,
        ) {
            let seen = async { while written.recv().await.expect("watched").0 != frame {} };
            tokio::time::timeout(Duration::from_secs(10), seen)
                .await
                .expect("the server never wrote it");
        }

        lit.send(false).expect("dark");
        control.write_all(&want(vec![[0, 7]])).await.expect("want");
        until_written(&mut written, 0).await;
        control.write_all(&want(vec![[0, 1]])).await.expect("a want naming the open frame again");
        tokio::time::sleep(Duration::from_millis(300)).await;
        lit.send(true).expect("light");
        assert_eq!(whole_frames_each(&connection, Duration::from_secs(3)).await, [0, 1]);
        server.abort();
    }

    /// Under the list, on a link that delivers nothing the server stops beginning frames once its unsent
    /// bytes reach cwnd, far short of quinn's 10 MB window. And a session whose client closes while the bound holds
    /// still ends, freeing its place.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn under_cwnd_a_dark_link_stops_the_begins_and_a_closed_session_still_ends() {
        let fx = Fixture::new(40);
        let one = AdmissionLimits { max_sessions: 1, max_sessions_per_address: 1 };
        let (port, server) = serving(ServeConfig { admission: one, raw_quic: true, ..fx.config() }).await;
        let (relay, mut written, lit) = dimmable_relay(port).await;
        let endpoint = quinn::Endpoint::client("127.0.0.1:0".parse().unwrap()).expect("client");
        let connection = dial_raw_from(&endpoint, &fx, relay).await.expect("raw QUIC");
        let (mut control, _recv) = connection.open_bi().await.expect("control");
        lit.send(false).expect("dark");
        let want = fod::encode_fod_msg(&FodMsg::Want { order: vec![[0, 39]] }).unwrap();
        control.write_all(&want).await.expect("want");
        tokio::time::timeout(Duration::from_secs(5), written.recv()).await.expect("nothing written").expect("watched");
        tokio::time::sleep(Duration::from_millis(500)).await;
        let begun = 1 + std::iter::from_fn(|| written.try_recv().ok()).count();
        tokio::time::sleep(Duration::from_millis(500)).await;
        assert!(written.try_recv().is_err(), "a frame was begun on a dark link after the begins had stopped");
        assert!(begun < 20, "{begun} of 40 frames (64 KiB and up) begun on a dark link: no bound under quinn's window");
        connection.close(quinn::VarInt::from_u32(0), b"");
        tokio::time::sleep(Duration::from_millis(300)).await;
        let again = tokio::time::timeout(Duration::from_secs(5), dial_raw_from(&endpoint, &fx, ([127, 0, 0, 1], port).into())).await;
        assert!(matches!(again, Ok(Ok(_))), "the closed session kept its place: {again:?}");
        server.abort();
    }

    /// Under `--bound-asks` a page that only asks is bounded as a list is: on a dark link a fill stops beginning frames
    /// once its unsent bytes reach cwnd; without the lever the same fill begins every frame. Mutant: the lever not read.
    #[cfg(feature = "lab-levers")]
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn under_bound_asks_a_fill_on_a_dark_link_stops_its_begins() {
        async fn begun_on_a_dark_link(bound_asks: bool) -> usize {
            let fx = Fixture::new(40);
            let lab = LabLevers { bound_asks, ..LabLevers::default() };
            let (port, server) = serving(ServeConfig { raw_quic: true, lab, ..fx.config() }).await;
            let (relay, mut written, lit) = dimmable_relay(port).await;
            let endpoint = quinn::Endpoint::client("127.0.0.1:0".parse().unwrap()).expect("client");
            let connection = dial_raw_from(&endpoint, &fx, relay).await.expect("raw QUIC");
            let (mut control, _recv) = connection.open_bi().await.expect("control");
            lit.send(false).expect("dark");
            let fill = fod::encode_fod_msg(&FodMsg::StreamFrames { from: 0, to: 39 }).unwrap();
            control.write_all(&fill).await.expect("fill");
            tokio::time::timeout(Duration::from_secs(5), written.recv()).await.expect("nothing written").expect("watched");
            tokio::time::sleep(Duration::from_millis(1000)).await;
            let begun = 1 + std::iter::from_fn(|| written.try_recv().ok()).count();
            server.abort();
            begun
        }
        let bounded = begun_on_a_dark_link(true).await;
        assert!(bounded < 20, "{bounded} of 40 frames begun on a dark link under --bound-asks");
        assert_eq!(begun_on_a_dark_link(false).await, 40, "without the lever a fill begins every frame");
    }

    /// A frame acknowledged whole is closed: a want that names it again has it written again.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn with_want_skips_open_an_acknowledged_frame_named_again_is_written_again() {
        let fx = Fixture::new(8);
        let (port, server) = serving(ServeConfig { raw_quic: true, ..fx.config() }).await;
        let connection = dial_raw(&fx, port).await.expect("raw QUIC");
        let (mut control, _recv) = connection.open_bi().await.expect("control");
        let want = fod::encode_fod_msg(&FodMsg::Want {
            order: vec![[0, 3]],
        })
        .unwrap();
        control.write_all(&want).await.expect("want");
        assert_eq!(
            whole_frames(&connection, Duration::from_millis(500)).await,
            [0, 1, 2, 3]
        );
        control.write_all(&want).await.expect("the same want");
        assert_eq!(
            whole_frames(&connection, Duration::from_millis(500)).await,
            [0, 1, 2, 3]
        );
        server.abort();
    }

    /// A frame whose stream the page stops mid-write is closed: a want that names it again
    /// has it written again, whole.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn with_want_skips_open_a_stopped_frame_named_again_is_written_again() {
        let mut fx = Fixture::new(1);
        let big = vec![7u8; 8 << 20];
        fx.series = fx.dir.join("big.sbnd");
        series_bundle::write_bundle(&fx.series, br#"{"frameCount":1}"#, &[&big[..]]).expect("write series");
        let (port, server) = serving(ServeConfig { raw_quic: true, ..fx.config() }).await;
        let connection = dial_raw(&fx, port).await.expect("raw QUIC");
        let (mut control, _recv) = connection.open_bi().await.expect("control");
        let want = fod::encode_fod_msg(&FodMsg::Want { order: vec![[0, 0]] }).unwrap();
        control.write_all(&want).await.expect("want");
        let mut first = connection.accept_uni().await.expect("frame 0's stream");
        let mut head = [0u8; 8];
        first.read_exact(&mut head).await.expect("frame 0's head");
        first.stop(0u32.into()).expect("stop frame 0");
        let again = async {
            loop {
                control.write_all(&want).await.expect("the want again");
                if let Ok(Ok(mut uni)) = tokio::time::timeout(Duration::from_millis(300), connection.accept_uni()).await {
                    return uni.read_to_end(usize::MAX).await.expect("frame 0 again");
                }
            }
        };
        let bytes = tokio::time::timeout(Duration::from_secs(10), again)
            .await
            .expect("the stopped frame was never written again");
        let (idx, codestream) = unwrap(&bytes[4..]).expect("envelope");
        assert_eq!((idx, codestream.len()), (0, big.len()));
        server.abort();
    }

    /// A relay to the server on `port` that holds every datagram, each way, for `delay`.
    async fn delaying_relay(port: u16, delay: Duration) -> SocketAddr {
        let front = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        let back = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        back.connect(("127.0.0.1", port)).await.expect("relay upstream");
        let relay = front.local_addr().expect("relay addr");
        tokio::spawn(async move {
            let (mut up, mut down, mut client) = (vec![0u8; 65536], vec![0u8; 65536], None);
            loop {
                tokio::select! {
                    Ok((n, from)) = front.recv_from(&mut up) => {
                        client = Some(from);
                        let (back, datagram) = (back.clone(), up[..n].to_vec());
                        tokio::spawn(async move { tokio::time::sleep(delay).await; back.send(&datagram).await.ok() });
                    }
                    Ok(n) = back.recv(&mut down) => {
                        let Some(to) = client else { continue };
                        let (front, datagram) = (front.clone(), down[..n].to_vec());
                        tokio::spawn(async move { tokio::time::sleep(delay).await; front.send_to(&datagram, to).await.ok() });
                    }
                }
            }
        });
        relay
    }

    /// Under the list a frame the page stops while the server is still writing it is a stop, not a delivery: a want sent
    /// right behind the stop has it written again, on a link whose round trip outlasts the gap between them. Mutant: the
    /// stop during the write recorded as delivered (the want passes over it, as one that crossed a delivery).
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_frame_stopped_during_its_write_is_written_again_for_the_next_want() {
        let mut fx = Fixture::new(1);
        let big = vec![7u8; 2 << 20];
        fx.series = fx.dir.join("big.sbnd");
        series_bundle::write_bundle(&fx.series, br#"{"frameCount":1}"#, &[&big[..]]).expect("write series");
        let (port, server) = serving(ServeConfig { raw_quic: true, ..fx.config() }).await;
        let relay = delaying_relay(port, Duration::from_millis(50)).await;
        let client = quinn::Endpoint::client("127.0.0.1:0".parse().unwrap()).expect("client");
        let connection = dial_raw_from(&client, &fx, relay).await.expect("raw QUIC");
        let (mut control, _recv) = connection.open_bi().await.expect("control");
        let want = fod::encode_fod_msg(&FodMsg::Want { order: vec![[0, 0]] }).unwrap();
        control.write_all(&want).await.expect("want");
        let mut first = connection.accept_uni().await.expect("frame 0's stream");
        let mut head = [0u8; 8];
        first.read_exact(&mut head).await.expect("frame 0's head");
        first.stop(0u32.into()).expect("stop frame 0");
        control.write_all(&want).await.expect("the want again");
        let mut again = tokio::time::timeout(Duration::from_secs(10), connection.accept_uni())
            .await
            .expect("the stopped frame was not written again")
            .expect("frame 0's second stream");
        let bytes = tokio::time::timeout(Duration::from_secs(20), again.read_to_end(usize::MAX)).await.expect("slow").expect("frame 0 again");
        let (idx, codestream) = unwrap(&bytes[4..]).expect("envelope");
        assert_eq!((idx, codestream.len()), (0, big.len()));
        server.abort();
    }

    /// **The 200 outranks the session's streams.** Streams ranked above 0 written behind the accept, on a link that loses
    /// the server's first sends after the CONNECT, do not hold the resent 200: the dial still ends within 2 s. No product
    /// path ranks a frame above 0 before `ready` (the opening is a fill, at or under 0), so a bare wtransport server
    /// makes them. Mutant: `response-first` left out of `scripts/patch_crate.sh` (the dial waits behind the frames).
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn under_ranked_frames_the_session_is_answered_first() {
        let fx = Fixture::new(1);
        let identity = Identity::load_pemfiles(&fx.cert_pem, &fx.key_pem).await.expect("identity");
        let config = ServerConfig::builder().with_bind_address("127.0.0.1:0".parse().unwrap()).with_identity(identity).build();
        let endpoint = Endpoint::server(config).expect("server");
        let port = endpoint.local_addr().expect("server addr").port();
        let server = tokio::spawn(async move {
            loop {
                let request = endpoint.accept().await.await.expect("session request");
                let connection = request.accept().await.expect("accept");
                tokio::spawn(async move {
                    for _ in 0..16 {
                        let Ok(opening) = connection.open_uni().await else { return };
                        let Ok(mut uni) = opening.await else { return };
                        uni.quic_stream_mut().set_priority(1_000).ok();
                        tokio::spawn(async move { uni.write_all(&[7u8; 1 << 20]).await.ok() });
                    }
                    connection.closed().await;
                });
            }
        });
        let client = client(pinned(fx.cert_hash));
        for dial in 0..3 {
            let relay = dark_after_connect(port).await;
            let session = tokio::time::timeout(Duration::from_secs(2), client.connect(format!("https://{relay}/"))).await;
            let session = session.unwrap_or_else(|_| panic!("dial {dial}: the 200 waited behind the frames"));
            session.expect("session refused").close(VarInt::from_u32(0), b"");
        }
        server.abort();
    }

    /// A relay to the server on `port` at 2 Mbit/s towards the client, that drops the server's datagrams for 50 ms from
    /// the client's first datagram with no Initial first in it (its handshake's end and the CONNECT).
    async fn dark_after_connect(port: u16) -> SocketAddr {
        let front = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        let relay = front.local_addr().expect("relay addr");
        let back = tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay");
        back.connect(("127.0.0.1", port)).await.expect("relay upstream");
        let (down_tx, mut down_rx) = tokio::sync::mpsc::unbounded_channel::<(Vec<u8>, SocketAddr)>();
        let sender = front.clone();
        tokio::spawn(async move {
            while let Some((datagram, to)) = down_rx.recv().await {
                // 4 µs a byte: 2 Mbit/s.
                tokio::time::sleep(Duration::from_micros(datagram.len() as u64 * 4)).await;
                sender.send_to(&datagram, to).await.ok();
            }
        });
        tokio::spawn(async move {
            let (mut up, mut down, mut client, mut lit_at) = (vec![0u8; 65536], vec![0u8; 65536], None, None);
            loop {
                tokio::select! {
                    Ok((n, from)) = front.recv_from(&mut up) => {
                        client = Some(from);
                        // A long header's type bits 0b00 are an Initial (RFC 9000 §17.2).
                        if lit_at.is_none() && up[0] & 0x30 != 0 {
                            lit_at = Some(tokio::time::Instant::now() + Duration::from_millis(50));
                        }
                        back.send(&up[..n]).await.ok();
                    }
                    Ok(n) = back.recv(&mut down) => {
                        let lit = lit_at.is_none_or(|at| tokio::time::Instant::now() >= at);
                        if let (true, Some(to)) = (lit, client) {
                            down_tx.send((down[..n].to_vec(), to)).ok();
                        }
                    }
                }
            }
        });
        relay
    }


    /// **An older page under `--list-default`.** A dial without `list=`, as every page before the list makes, with an
    /// opening ask and without, gets as its first control message one the base's `FodMsg` (`1a5f52324`, no `list` op)
    /// decodes: the WASM client's control reader stops at a message it cannot decode. Mutant: `--list-default` telling
    /// every session (the old decoder fails on `{"op":"list"}`).
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn an_older_pages_first_control_message_decodes_under_list_default() {
        use crate::transport::wire::QuicStream;
        #[derive(Debug, serde::Deserialize)]
        #[serde(tag = "op", rename_all = "snake_case")]
        #[allow(dead_code)]
        enum BaseFodMsg {
            RequestFrame { frame: u32 },
            StreamFrames { from: u32, to: u32 },
            EndStream,
            FrameError { frame_index: u32, #[serde(default)] reason: String },
        }
        for query in ["", "?ask=fill:0-1"] {
            let fx = Fixture::new(6);
            let (port, server) = serving(ServeConfig { list_default: true, ..fx.config() }).await;
            let connection = dial(port, fx.cert_hash, query).await;
            let (mut send, mut recv) = connection.open_bi().await.expect("open control").await.expect("control");
            write_fod_msg(&mut send, &FodMsg::RequestFrame { frame: 99 }).await.expect("ask out of range");
            let first = tokio::time::timeout(Duration::from_secs(5), async {
                let mut len = [0u8; 4];
                recv.quic().read_exact(&mut len).await.expect("length");
                let mut body = vec![0u8; u32::from_le_bytes(len) as usize];
                recv.quic().read_exact(&mut body).await.expect("body");
                serde_json::from_slice::<BaseFodMsg>(&body).map_err(|e| format!("{e}: {}", String::from_utf8_lossy(&body)))
            })
            .await
            .expect("no message");
            assert!(matches!(first, Ok(BaseFodMsg::FrameError { frame_index: 99, .. })), "dial {query:?}: {first:?}");
            server.abort();
        }
    }

    /// **The accept's word.** A session dialled with `list=1`, or with `list=default` under `--list-default`, is told
    /// first on its control stream that the server takes the list, and a `want` then walks; any other is told nothing,
    /// its first control message today's; the same behind an opening ask, whose frame 0 is not the want's. Mutants: the
    /// dial's `list=1` not read (the first case fails); `list=default` told without `--list-default`; `list` not said on
    /// the opening ask's path.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn the_accept_says_list_only_when_offered_or_by_default() {
        let cases = [
            ("?list=1", false, true),
            ("?list=default", true, true),
            ("?list=default", false, false),
            ("", false, false),
            ("?list=0", true, false),
            ("?ask=fill:0-0&list=1", false, true),
            ("?ask=fill:0-0&list=default", true, true),
            ("?ask=fill:0-0", true, false),
        ];
        for (query, list_default, told) in cases {
            let fx = Fixture::new(6);
            let (port, server) = serving(ServeConfig { list_default, ..fx.config() }).await;
            let connection = dial(port, fx.cert_hash, query).await;
            let (mut send, mut recv) = connection.open_bi().await.expect("open control").await.expect("control");
            write_fod_msg(&mut send, &FodMsg::RequestFrame { frame: 99 }).await.expect("ask out of range");
            let first = tokio::time::timeout(Duration::from_secs(5), read_fod_msg(&mut recv)).await.expect("no message").expect("message");
            if told {
                assert_eq!(first, Some(FodMsg::List), "{query} under default {list_default}");
                write_fod_msg(&mut send, &FodMsg::Want { order: vec![[2, 1]] }).await.expect("want");
                let mut walked = Vec::new();
                while walked.len() < 2 {
                    let mut media = tokio::time::timeout(Duration::from_secs(5), connection.accept_uni()).await.expect("no frame").expect("uni");
                    walked.extend(Some(read_envelope(&mut media).await.0).filter(|&f| f != 0));
                }
                assert_eq!(walked, [2, 1], "{query}: the want was not walked in its order");
            } else {
                assert!(matches!(first, Some(FodMsg::FrameError { frame_index: 99, .. })), "{query} was told {first:?}");
            }
            server.abort();
        }
    }

    /// **The WebSocket path.** Binary messages, joined, are the shared uni stream's bytes — each
    /// frame whole, in fill order, its codestream split across messages so a client sees it move —
    /// and a refusal comes back as a text message holding FoD's JSON. `docs/ARCHITECTURE.md`.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_websocket_carries_the_same_envelopes_and_refusals() {
        use futures_util::{SinkExt, StreamExt};
        use tokio_tungstenite::tungstenite::Message;

        let frames = 3u32;
        let fx = Fixture::new(frames);
        let (port, server) = serving(ServeConfig { websocket: true, ..fx.config() }).await;
        against(server, async {
            let mut ws = ws_dial(port, &fx.cert_pem, "").await;

            let ask = |msg: FodMsg| Message::text(serde_json::to_string(&msg).unwrap());
            ws.send(ask(FodMsg::StreamFrames { from: 0, to: frames - 1 }))
                .await
                .expect("fill");
            let (mut wire, mut messages) = (Vec::new(), 0);
            let want: usize = (0..frames).map(|f| 8 + pattern(f).len()).sum();
            while wire.len() < want {
                let msg = tokio::time::timeout(Duration::from_secs(10), ws.next())
                    .await
                    .expect("the fill stalled")
                    .expect("socket ended")
                    .expect("read");
                let Message::Binary(bytes) = msg else { panic!("a fill frame came as {msg:?}") };
                wire.extend_from_slice(&bytes);
                messages += 1;
            }
            let mut at = 0;
            for f in 0..frames {
                let len = u32::from_be_bytes(wire[at..at + 4].try_into().unwrap()) as usize;
                let (idx, codestream) = unwrap(&wire[at + 4..at + 4 + len]).expect("envelope");
                assert_eq!(idx, f, "frames arrived out of fill order");
                assert_eq!(codestream, &pattern(f)[..], "frame {f} came back wrong");
                at += 4 + len;
            }
            assert!(
                messages > 2 * frames as usize,
                "{messages} messages for {frames} frames: a codestream was not split"
            );

            ws.send(ask(FodMsg::RequestFrame { frame: 99 })).await.expect("ask out of range");
            let refusal = tokio::time::timeout(Duration::from_secs(5), ws.next())
                .await
                .expect("no refusal")
                .expect("socket ended")
                .expect("read");
            let Message::Text(json) = refusal else { panic!("the refusal came as {refusal:?}") };
            assert!(
                matches!(fod::decode_fod_body(json.as_bytes()), Ok(FodMsg::FrameError { frame_index: 99, .. })),
                "the refusal was {json}, not a frame_error for 99"
            );
        })
        .await;
    }

    /// The status a `POST` of `body` to the listener on `port` is answered with, `headers` added; read to the
    /// connection's end, so an answer that leaves it open fails the test.
    async fn post(port: u16, cert_pem: &Path, headers: &str, body: &[u8]) -> u16 {
        use tokio::io::{AsyncReadExt, AsyncWriteExt};
        let mut tls = ws_tls(port, cert_pem).await;
        let head = format!(
            "POST /id/visit-report HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nContent-Type: text/plain;charset=UTF-8\r\nContent-Length: {}\r\n{headers}\r\n",
            body.len()
        );
        tls.write_all(head.as_bytes()).await.expect("write the head");
        let _ = tls.write_all(body).await;
        let mut answer = Vec::new();
        let read = tokio::time::timeout(Duration::from_secs(5), tls.read_to_end(&mut answer)).await;
        assert!(read.is_ok(), "the connection stayed open after its answer");
        String::from_utf8_lossy(&answer).get(9..12).and_then(|s| s.parse().ok()).expect("a status line")
    }

    /// The lines of every day's file in `dir` once there are `want`, within five seconds.
    async fn kept_lines(dir: &Path, want: usize) -> Vec<String> {
        for _ in 0..100 {
            let mut lines = Vec::new();
            for entry in std::fs::read_dir(dir).expect("reports dir") {
                let text = std::fs::read_to_string(entry.expect("entry").path()).expect("a day's file");
                lines.extend(text.lines().map(str::to_owned));
            }
            if lines.len() >= want {
                return lines;
            }
            tokio::time::sleep(Duration::from_millis(50)).await;
        }
        panic!("{} never held {want} lines", dir.display());
    }

    fn reports_dir(fx: &Fixture) -> PathBuf {
        let dir = fx.dir.join("reports");
        std::fs::create_dir_all(&dir).expect("reports dir");
        dir
    }

    /// **Under `--reports` a visit report `POST`ed to the WebSocket's listener is kept and answered 204**, sent
    /// to its own address or through nginx's tunnel (`Connection: upgrade` and no `Upgrade`), and the answer
    /// closes its connection; the WebSocket is upgraded on the same listener. With no `--reports` the `POST`
    /// is answered 404 and nothing else changes. docs/adr/telemetry-in-production.md §10
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_report_is_kept_on_the_websockets_listener_only_under_reports() {
        let page = "http://127.0.0.1:8765";
        let fx = Fixture::new(1);
        let dir = reports_dir(&fx);
        let (port, server) = serving(ServeConfig { websocket: true, reports: Some(dir.clone()), ..fx.config() }).await;
        against(server, async {
            let own = post(port, &fx.cert_pem, &format!("Origin: {page}\r\n"), br#"{"schema":4,"from":"user"}"#).await;
            assert_eq!(own, 204, "a report to the server's own address");
            let tunnelled = post(port, &fx.cert_pem, "Connection: upgrade\r\n", br#"{"from":"team","schema":4}"#).await;
            assert_eq!(tunnelled, 204, "a report through nginx's tunnel");
            let lines = kept_lines(&dir, 2).await;
            let reports: Vec<String> = lines.iter().map(|l| serde_json::from_str::<serde_json::Value>(l).expect("JSON")["report"].as_str().expect("a string").to_owned()).collect();
            assert_eq!(reports, [r#"{"schema":4,"from":"user"}"#, r#"{"from":"team","schema":4}"#]);
            assert_eq!(ws_status_from(port, &fx.cert_pem, page).await, 101, "the WebSocket beside the reports");
        })
        .await;
        let fx = Fixture::new(1);
        let (port, server) = serving(ServeConfig { websocket: true, ..fx.config() }).await;
        against(server, async {
            assert_eq!(post(port, &fx.cert_pem, &format!("Origin: {page}\r\n"), br#"{"schema":4}"#).await, 404);
            assert_eq!(ws_status_from(port, &fx.cert_pem, page).await, 101, "the WebSocket with no reports");
        })
        .await;
    }

    /// **A report from another site's page is refused 403, one over 16 KiB 413, and one address's sixth at once
    /// 429**; an automated visit's is answered 204 and not kept, so the day's file holds only the three others.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_report_is_refused_from_another_site_past_its_size_and_past_its_rate() {
        let fx = Fixture::new(1);
        let dir = reports_dir(&fx);
        let (port, server) = serving(ServeConfig { websocket: true, reports: Some(dir.clone()), ..fx.config() }).await;
        against(server, async {
            let foreign = post(port, &fx.cert_pem, "Origin: https://evil.example\r\n", br#"{"schema":4}"#).await;
            assert_eq!(foreign, 403, "another site's report");
            let mut big = br#"{"schema":4,"pad":""#.to_vec();
            big.resize(16 * 1024 + 1 - 2, b'x');
            big.extend_from_slice(br#""}"#);
            assert_eq!(post(port, &fx.cert_pem, "", &big).await, 413, "a report over 16 KiB");
            for body in [&br#"{"schema":4,"from":"automated"}"#[..], br#"{"schema":4,"n":1}"#, br#"{"schema":4,"n":2}"#, br#"{"schema":4,"n":3}"#] {
                assert_eq!(post(port, &fx.cert_pem, "", body).await, 204, "{}", String::from_utf8_lossy(body));
            }
            assert_eq!(post(port, &fx.cert_pem, "", br#"{"schema":4,"n":4}"#).await, 429, "the sixth at once");
            tokio::time::sleep(Duration::from_millis(200)).await;
            let lines = kept_lines(&dir, 3).await;
            assert_eq!(lines.len(), 3, "kept: {lines:?}");
            assert!(lines.iter().all(|l| !l.contains("automated") && !l.contains("pad")), "kept: {lines:?}");
        })
        .await;
    }

    /// **Behind a proxy each reader's reports are counted at the address it names**: every `POST` comes from the
    /// proxy's one address, yet a reader's sixth at once is refused 429 while another named reader's first is
    /// kept, and a report naming no reader is refused 400, as a dial is. docs/adr/telemetry-in-production.md §10
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn behind_a_proxy_each_named_readers_reports_are_counted_apart() {
        let fx = Fixture::new(1);
        let dir = reports_dir(&fx);
        let config = ServeConfig { websocket: true, websocket_behind_proxy: true, reports: Some(dir.clone()), ..fx.config() };
        let (port, server) = serving(config).await;
        against(server, async {
            let (first, second) = ("X-Real-IP: 192.0.2.1\r\n", "X-Real-IP: 198.51.100.1\r\n");
            for n in 0..5 {
                assert_eq!(post(port, &fx.cert_pem, first, format!(r#"{{"schema":4,"n":{n}}}"#).as_bytes()).await, 204, "report {n}");
            }
            assert_eq!(post(port, &fx.cert_pem, first, br#"{"schema":4,"n":5}"#).await, 429, "one reader's sixth at once");
            assert_eq!(post(port, &fx.cert_pem, second, br#"{"schema":4,"other":1}"#).await, 204, "another reader's first");
            assert_eq!(post(port, &fx.cert_pem, "", br#"{"schema":4}"#).await, 400, "a report naming no reader");
            let lines = kept_lines(&dir, 6).await;
            assert!(lines.iter().any(|l| l.contains("other")), "kept: {lines:?}");
        })
        .await;
    }

    /// Whether the listener on `port` lets go of a connection that sent `sent` and then stopped, by the handshake
    /// deadline and a margin.
    async fn let_go_after(port: u16, cert_pem: &Path, sent: &str) -> bool {
        use tokio::io::{AsyncReadExt, AsyncWriteExt};
        let mut tls = ws_tls(port, cert_pem).await;
        tls.write_all(sent.as_bytes()).await.expect("write");
        let mut answer = Vec::new();
        tokio::time::timeout(websocket::HANDSHAKE + Duration::from_secs(3), tls.read_to_end(&mut answer)).await.is_ok()
    }

    /// **A report whose head or whose body stops short is let go at the handshake deadline**, as a silent peer is.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_report_cut_short_is_let_go_at_the_handshake_deadline() {
        let fx = Fixture::new(1);
        let (port, server) = serving(ServeConfig { websocket: true, reports: Some(reports_dir(&fx)), ..fx.config() }).await;
        against(server, async {
            let head = format!("POST /id/visit-report HTTP/1.1\r\nHost: 127.0.0.1:{}\r\n", port);
            let body = format!("{head}Content-Length: 100\r\n\r\n{{\"schema\":4");
            let (head_cut, body_cut) = tokio::join!(let_go_after(port, &fx.cert_pem, &head), let_go_after(port, &fx.cert_pem, &body));
            assert!(head_cut, "a head cut short was held past the deadline");
            assert!(body_cut, "a body cut short was held past the deadline");
        })
        .await;
    }

    /// **Past the day's cap a report is answered 503**, its file as it was.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_report_past_the_days_cap_is_answered_503() {
        let fx = Fixture::new(1);
        let dir = reports_dir(&fx);
        let now = time::OffsetDateTime::now_utc();
        let today = dir.join(format!("visits-{:04}-{:02}-{:02}.log", now.year(), u8::from(now.month()), now.day()));
        std::fs::File::create(&today).and_then(|f| f.set_len(crate::transport::reports::DAY_CAP)).expect("a full day's file");
        let (port, server) = serving(ServeConfig { websocket: true, reports: Some(dir), ..fx.config() }).await;
        against(server, async {
            assert_eq!(post(port, &fx.cert_pem, "", br#"{"schema":4}"#).await, 503);
        })
        .await;
        assert_eq!(std::fs::metadata(&today).expect("the day's file").len(), crate::transport::reports::DAY_CAP);
    }
}
