//! The same envelopes and FoD messages over one WebSocket on TCP, beside QUIC, for a client UDP
//! cannot reach. Binary messages, joined, are the shared uni stream's bytes; a text message is one
//! FoD message's JSON. `docs/WIRE.md` §The WebSocket mapping.

use crate::transport::admission::{Admission, Admitted};
use crate::transport::link::Link;
use crate::transport::reports::{self, Answer, Reports};
use crate::transport::server::{
    bind_any, forward, log_origin_refusal, log_series_refusal, parse_opening_ask, unbound_socket,
    Sessions,
};
use anyhow::{bail, Context, Result};
use bytes::Bytes;
use fod::MAX_FOD_LEN;
use fod::{decode_fod_body, FodMsg};
use futures_util::stream::{SplitSink, SplitStream};
use futures_util::{SinkExt, StreamExt};
use hyper::body::{Body, Incoming};
use hyper::header::{HeaderValue, CONNECTION, UPGRADE};
use hyper::server::conn::http1;
use hyper::service::service_fn;
use hyper::upgrade::{OnUpgrade, Upgraded};
use hyper::{Method, Request, Response, StatusCode};
use hyper_util::rt::{TokioIo, TokioTimer};
use rustls::pki_types::{CertificateDer, PrivateKeyDer};
use socket2::{SockRef, TcpKeepalive, Type};
use std::convert::Infallible;
use std::net::{IpAddr, SocketAddr};
use std::pin::Pin;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::sync::Mutex;
use std::time::Duration;
use std::time::SystemTime;
use tokio::net::{TcpListener, TcpStream};
use tokio::time::{timeout_at, Instant};
use tokio_rustls::TlsAcceptor;
use tokio_tungstenite::tungstenite::handshake::server::create_response_with_body;
use tokio_tungstenite::tungstenite::protocol::{CloseFrame, Role, WebSocketConfig};
use tokio_tungstenite::tungstenite::{self, Message};
use tokio_tungstenite::WebSocketStream;
use tracing::{info, warn};
use wtransport::Identity;

type Socket = WebSocketStream<TokioIo<Upgraded>>;

/// Codestream bytes per binary message. A browser hands a message over only whole, so this is
/// the grain at which the client sees a frame's bytes move.
const CHUNK: usize = 64 * 1024;

/// TLS and the upgrade together; a peer silent past this holds a task and a descriptor for nothing.
pub(crate) const HANDSHAKE: Duration = Duration::from_secs(10);

/// Probes after 20 s idle, 5 s apart, so `USER_TIMEOUT` also reaches a peer the server is not writing to. docs/WIRE.md
const KEEPALIVE: TcpKeepalive = TcpKeepalive::new()
    .with_time(Duration::from_secs(20))
    .with_interval(Duration::from_secs(5));

/// A peer silent this long, written to or probed, ends its session: QUIC's idle timeout. docs/WIRE.md
const USER_TIMEOUT: Duration = Duration::from_secs(30);

/// An accept that fails, as on `EMFILE`, fails again at once: this pause is what keeps the loop off a core.
const ACCEPT_RETRY: Duration = Duration::from_millis(100);

/// A session's one writer, for its frames and its refusals alike; every write is on the session task.
pub(crate) struct WsWriter(SplitSink<Socket, Message>);

impl WsWriter {
    pub(crate) async fn send_frame(&mut self, head: Bytes, body: Bytes) -> Result<()> {
        let sink = &mut self.0;
        sink.feed(Message::Binary(head))
            .await
            .context("write frame")?;
        for at in (0..body.len()).step_by(CHUNK) {
            let chunk = body.slice(at..body.len().min(at + CHUNK));
            sink.feed(Message::Binary(chunk))
                .await
                .context("write frame")?;
        }
        sink.flush().await.context("write frame")?;
        // The reader shares the socket's lock and can wait behind this task: a turn lets a Close in. docs/WIRE.md
        tokio::task::yield_now().await;
        Ok(())
    }

    pub(crate) async fn send_fod(&mut self, msg: &FodMsg) -> Result<()> {
        let json = serde_json::to_string(msg).context("serialize FodMsg")?;
        self.0.send(Message::text(json)).await.context("write FoD")
    }

    pub(crate) async fn close(&mut self) {
        let _ = self.0.close().await;
    }
}

/// Binds TCP on the QUIC endpoint's port number, so a client derives one URL from the other.
pub(crate) fn bind(
    ip: Option<IpAddr>,
    port: u16,
    identity: &Identity,
) -> Result<(TcpListener, TlsAcceptor)> {
    let (listener, _) = bind_any(ip, port, "WebSocket listener (TCP)", |addr, dual_stack| {
        let socket = unbound_socket(addr, dual_stack, Type::STREAM)?;
        socket.set_reuse_address(true)?;
        socket.bind(&addr.into())?;
        socket.listen(1024)?;
        socket.set_nonblocking(true)?;
        TcpListener::from_std(socket.into())
    })?;
    // Every accepted socket inherits it: docs/WIRE.md §The WebSocket mapping.
    SockRef::from(&listener)
        .set_tcp_user_timeout(Some(USER_TIMEOUT))
        .context("TCP_USER_TIMEOUT")?;
    Ok((listener, tls_acceptor(identity)?))
}

fn tls_acceptor(identity: &Identity) -> Result<TlsAcceptor> {
    let chain = identity
        .certificate_chain()
        .as_slice()
        .iter()
        .map(|cert| CertificateDer::from(cert.der().to_vec()))
        .collect();
    let key = PrivateKeyDer::try_from(identity.private_key().secret_der().to_vec())
        .map_err(anyhow::Error::msg)?;
    let mut config = rustls::ServerConfig::builder()
        .with_no_client_auth()
        .with_single_cert(chain, key)
        .context("TLS config for the WebSocket listener")?;
    config.alpn_protocols = vec![b"http/1.1".to_vec()];
    Ok(TlsAcceptor::from(Arc::new(config)))
}

pub(super) async fn serve(listener: TcpListener, tls: TlsAcceptor, sessions: Sessions) {
    loop {
        let (tcp, peer) = match accept(&listener).await {
            Ok(accepted) => accepted,
            Err(err) => {
                warn!(%err, "WebSocket accept failed");
                tokio::time::sleep(ACCEPT_RETRY).await;
                continue;
            }
        };
        let admitted = if sessions.websocket_behind_proxy {
            None
        } else {
            let Some(admitted) = sessions.admission.admit(peer.ip()) else {
                info!(%peer, "WebSocket session refused: the admission bound is reached");
                continue;
            };
            Some(admitted)
        };
        let (tls, sessions) = (tls.clone(), sessions.clone());
        tokio::spawn(async move {
            let _admitted = admitted;
            if let Err(err) = connection(tcp, peer.ip(), tls, sessions).await {
                warn!(err = %format_args!("{err:#}"), "WebSocket session ended");
            }
        });
    }
}

async fn accept(listener: &TcpListener) -> std::io::Result<(TcpStream, SocketAddr)> {
    let (tcp, peer) = listener.accept().await?;
    tcp.set_nodelay(true)?;
    SockRef::from(&tcp).set_tcp_keepalive(&KEEPALIVE)?;
    Ok((tcp, peer))
}

/// A refusal's code on a Close: the private range, `docs/WIRE.md` §Refusing a series.
const SERIES_REFUSAL_BASE: u16 = 4000;

/// One TCP connection: an upgrade to a series' WebSocket, or a visit report's `POST`, one request either way.
pub(super) async fn connection(
    tcp: TcpStream,
    peer: IpAddr,
    tls: TlsAcceptor,
    sessions: Sessions,
) -> Result<()> {
    let deadline = Instant::now() + HANDSHAKE;
    let tls = timeout_at(deadline, tls.accept(tcp))
        .await
        .context("WebSocket handshake deadline")?
        .context("TLS handshake")?;
    let upgrade = Arc::new(Mutex::new(None));
    let service = service_fn(|request| {
        let (sessions, upgrade) = (sessions.clone(), Arc::clone(&upgrade));
        async move { Ok::<_, Infallible>(answer(request, peer, deadline, &sessions, &upgrade).await) }
    });
    http1::Builder::new()
        .timer(TokioTimer::new())
        .header_read_timeout(deadline.saturating_duration_since(Instant::now()))
        .serve_connection(TokioIo::new(tls), service)
        .with_upgrades()
        .await
        .context("WebSocket upgrade")?;
    let Some((upgraded, url, _reader_place)) = upgrade.lock().expect("upgrade lock").take() else {
        return Ok(());
    };
    let io = timeout_at(deadline, upgraded)
        .await
        .context("WebSocket handshake deadline")?
        .context("WebSocket upgrade")?;
    let config = WebSocketConfig::default()
        .max_message_size(Some(MAX_FOD_LEN))
        .max_frame_size(Some(MAX_FOD_LEN));
    let socket =
        WebSocketStream::from_raw_socket(TokioIo::new(io), Role::Server, Some(config)).await;
    session(socket, &url, sessions).await
}

/// The upgrade, its URL, and behind a proxy the place its named reader holds for the session.
type Upgrade = Mutex<Option<(OnUpgrade, String, Option<Admitted>)>>;

async fn answer(
    mut request: Request<Incoming>,
    peer: IpAddr,
    deadline: Instant,
    sessions: &Sessions,
    upgrade: &Upgrade,
) -> Response<String> {
    let header = |name| request.headers().get(name).and_then(|v| v.to_str().ok());
    let reader = if sessions.websocket_behind_proxy {
        let Some(reader) = named_reader(header("x-real-ip")) else {
            return status(StatusCode::BAD_REQUEST);
        };
        reader
    } else {
        peer
    };
    let (origin, host) = (header("origin"), header("host").unwrap_or_default());
    if !sessions.origins.admit(origin, host) {
        log_origin_refusal(origin, host);
        return status(StatusCode::FORBIDDEN);
    }
    if request.headers().contains_key(UPGRADE) {
        let Ok(switching) = create_response_with_body(&request, String::new) else {
            return status(StatusCode::BAD_REQUEST);
        };
        let place = if sessions.websocket_behind_proxy {
            let Some(place) = admit(reader, &sessions.admission) else {
                return status(StatusCode::SERVICE_UNAVAILABLE);
            };
            Some(place)
        } else {
            None
        };
        let url = request.uri().to_string();
        *upgrade.lock().expect("upgrade lock") =
            Some((hyper::upgrade::on(&mut request), url, place));
        return switching;
    }
    match (&sessions.reports, request.method()) {
        (Some(reports), &Method::POST) => status(report(request, reader, deadline, reports).await),
        _ => status(StatusCode::NOT_FOUND),
    }
}

/// The reader a proxy names in `X-Real-IP`, the address admission and a report's rate count behind it.
fn named_reader(named: Option<&str>) -> Option<IpAddr> {
    let reader = named.and_then(|ip| ip.parse().ok());
    if reader.is_none() {
        info!(
            named,
            "WebSocket request refused: the proxy named no reader"
        );
    }
    reader
}

fn admit(reader: IpAddr, admission: &Admission) -> Option<Admitted> {
    let place = admission.admit(reader);
    if place.is_none() {
        info!(%reader, "WebSocket session refused: the admission bound is reached");
    }
    place
}

/// The page reads no answer: a report not kept is answered as one kept. docs/adr/telemetry-in-production.md §10
async fn report(
    request: Request<Incoming>,
    reader: IpAddr,
    deadline: Instant,
    reports: &Reports,
) -> StatusCode {
    if !reports.in_rate(reader, std::time::Instant::now()) {
        return StatusCode::TOO_MANY_REQUESTS;
    }
    let body = match timeout_at(deadline, body_of(request.into_body())).await {
        Ok(Some(body)) => body,
        Ok(None) => return StatusCode::PAYLOAD_TOO_LARGE,
        Err(_) => return StatusCode::REQUEST_TIMEOUT,
    };
    match reports.take(&body, SystemTime::now()) {
        Answer::Kept | Answer::NotKept => StatusCode::NO_CONTENT,
        Answer::Full => StatusCode::SERVICE_UNAVAILABLE,
    }
}

/// The body whole, or `None` past `MOST_BYTES` or cut short.
async fn body_of(mut body: Incoming) -> Option<Vec<u8>> {
    let mut whole = Vec::new();
    while let Some(frame) = std::future::poll_fn(|cx| Pin::new(&mut body).poll_frame(cx)).await {
        if let Ok(data) = frame.ok()?.into_data() {
            whole.extend_from_slice(&data);
            if whole.len() > reports::MOST_BYTES {
                return None;
            }
        }
    }
    Some(whole)
}

/// An answer that closes its connection, so a report holds its admission place no longer than its request.
fn status(code: StatusCode) -> Response<String> {
    let mut response = Response::new(String::new());
    *response.status_mut() = code;
    response
        .headers_mut()
        .insert(CONNECTION, HeaderValue::from_static("close"));
    response
}

async fn session(socket: Socket, url: &str, sessions: Sessions) -> Result<()> {
    let (mut sink, mut stream) = socket.split();
    let store = match sessions.store_for(url).await {
        Ok(store) => store,
        Err(refusal) => {
            log_series_refusal(refusal, url);
            let close = CloseFrame {
                code: (SERIES_REFUSAL_BASE + refusal.code() as u16).into(),
                reason: refusal.reason().into(),
            };
            let _ = sink.send(Message::Close(Some(close))).await;
            return Ok(());
        }
    };
    let opening = sessions
        .opening_ask
        .then(|| parse_opening_ask(url, store.frame_count()))
        .flatten();
    let product = sessions.pipeline(store, Link::WebSocket(WsWriter(sink)));
    let closed = Arc::new(AtomicBool::new(false));
    let saw_close = Arc::clone(&closed);
    let read = |tx| async move {
        loop {
            let msg = next_fod(&mut stream).await;
            saw_close.store(matches!(msg, Ok(None)), Ordering::Relaxed);
            if forward(msg, &tx).await.is_break() {
                break;
            }
        }
    };
    // Served right behind the 101, a round trip before the client's first message could land.
    match sessions.serve(product, opening, read).await {
        Err(err) if closed.load(Ordering::Relaxed) && on_the_socket(&err) => {
            info!(err = %format_args!("{err:#}"), "WebSocket session closed by peer");
            Ok(())
        }
        result => result,
    }
}

/// A client's Close can only explain a failure on the socket, never a read from disk.
fn on_the_socket(err: &anyhow::Error) -> bool {
    err.chain()
        .any(|e| e.downcast_ref::<tungstenite::Error>().is_some())
}

/// `None` once the client has closed the socket.
async fn next_fod(stream: &mut SplitStream<Socket>) -> Result<Option<FodMsg>> {
    loop {
        match stream.next().await {
            Some(Ok(Message::Text(json))) => return decode_fod_body(json.as_bytes()).map(Some),
            // The library answers a ping itself.
            Some(Ok(Message::Ping(_) | Message::Pong(_))) => continue,
            Some(Ok(Message::Close(_))) | None => return Ok(None),
            Some(Ok(_)) => bail!("a binary message from the client: FoD travels as text"),
            Some(Err(err)) => return Err(err).context("read the WebSocket"),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A Close the client sent, or its echo of the server's, excuses a failed write to the socket
    /// but not a failed read from disk, which stays the session's error.
    #[test]
    fn only_a_failure_on_the_socket_is_the_clients_close() {
        let write = anyhow::Error::new(tungstenite::Error::ConnectionClosed).context("write frame");
        let read = anyhow::anyhow!("io_uring read hit EOF").context("read frame 1");
        assert!(
            on_the_socket(&write),
            "a write to a closed socket was not the client's close"
        );
        assert!(
            !on_the_socket(&read),
            "a failed read from disk was taken for the client's close"
        );
    }

    /// Every accepted socket probes a silent peer on `KEEPALIVE`'s schedule, with Nagle off.
    #[tokio::test]
    async fn an_accepted_socket_probes_a_silent_peer() {
        let listener = TcpListener::bind("127.0.0.1:0").await.expect("bind");
        let _client = TcpStream::connect(listener.local_addr().expect("addr"))
            .await
            .expect("connect");
        let (tcp, _) = accept(&listener).await.expect("accept");
        let socket = SockRef::from(&tcp);
        assert!(
            socket.keepalive().expect("SO_KEEPALIVE"),
            "keep-alive is off"
        );
        assert_eq!(
            socket.tcp_keepalive_time().expect("TCP_KEEPIDLE"),
            Duration::from_secs(20)
        );
        assert_eq!(
            socket.tcp_keepalive_interval().expect("TCP_KEEPINTVL"),
            Duration::from_secs(5)
        );
        assert!(tcp.nodelay().expect("TCP_NODELAY"), "Nagle is on");
    }
}
