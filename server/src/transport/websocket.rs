//! The same envelopes and FoD messages over one WebSocket on TCP, beside QUIC, for a client UDP
//! cannot reach. Binary messages, joined, are the shared uni stream's bytes; a text message is one
//! FoD message's JSON. `docs/WIRE.md` §The WebSocket mapping.

use crate::transport::link::Link;
use crate::transport::server::{forward, log_origin_refusal, log_series_refusal, parse_opening_ask, Sessions};
use fod::MAX_FOD_LEN;
use anyhow::{bail, Context, Result};
use bytes::Bytes;
use fod::{decode_fod_body, FodMsg};
use futures_util::stream::{SplitSink, SplitStream};
use futures_util::{SinkExt, StreamExt};
use rustls::pki_types::pem::PemObject;
use rustls::pki_types::{CertificateDer, PrivateKeyDer};
use socket2::{SockRef, TcpKeepalive};
use std::net::{IpAddr, Ipv6Addr, SocketAddr};
use std::path::Path;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::time::Duration;
use tokio::net::{TcpListener, TcpStream};
use tokio_rustls::server::TlsStream;
use tokio_rustls::TlsAcceptor;
use tokio_tungstenite::tungstenite::handshake::server::{ErrorResponse, Request, Response};
use tokio_tungstenite::tungstenite::http::StatusCode;
use tokio_tungstenite::tungstenite::protocol::{CloseFrame, WebSocketConfig};
use tokio_tungstenite::tungstenite::{self, Message};
use tokio_tungstenite::WebSocketStream;
use tracing::{info, warn};

type Socket = WebSocketStream<TlsStream<TcpStream>>;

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
        sink.feed(Message::Binary(head)).await.context("write frame")?;
        for at in (0..body.len()).step_by(CHUNK) {
            let chunk = body.slice(at..body.len().min(at + CHUNK));
            sink.feed(Message::Binary(chunk)).await.context("write frame")?;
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
pub(crate) async fn bind(
    ip: Option<IpAddr>,
    port: u16,
    cert_pem: &Path,
    key_pem: &Path,
) -> Result<(TcpListener, TlsAcceptor)> {
    let any = SocketAddr::new(ip.unwrap_or(IpAddr::V6(Ipv6Addr::UNSPECIFIED)), port);
    let listener = match TcpListener::bind(any).await {
        Err(_) if ip.is_none() => TcpListener::bind(("0.0.0.0", port)).await,
        bound => bound,
    }
    .with_context(|| format!("WebSocket listener on TCP port {port}"))?;
    // Every accepted socket inherits it: docs/WIRE.md §The WebSocket mapping.
    SockRef::from(&listener).set_tcp_user_timeout(Some(USER_TIMEOUT)).context("TCP_USER_TIMEOUT")?;
    Ok((listener, tls_acceptor(cert_pem, key_pem)?))
}

/// The timeout in force on the listener, for the banner.
pub(crate) fn user_timeout(listener: &TcpListener) -> Option<Duration> {
    SockRef::from(listener).tcp_user_timeout().ok().flatten()
}

fn tls_acceptor(cert_pem: &Path, key_pem: &Path) -> Result<TlsAcceptor> {
    let chain = CertificateDer::pem_file_iter(cert_pem)
        .and_then(|certs| certs.collect::<Result<Vec<_>, _>>())
        .with_context(|| format!("certificates from {}", cert_pem.display()))?;
    let key = PrivateKeyDer::from_pem_file(key_pem)
        .with_context(|| format!("private key from {}", key_pem.display()))?;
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
        let Some(admitted) = sessions.admission.admit(peer.ip()) else {
            info!(%peer, "WebSocket session refused: the admission bound is reached");
            continue;
        };
        let (tls, sessions) = (tls.clone(), sessions.clone());
        tokio::spawn(async move {
            let _admitted = admitted;
            if let Err(err) = session(tcp, tls, sessions).await {
                warn!(err = %format_args!("{err:#}"), "WebSocket session ended");
            }
        });
    }
}

/// Sets the kernel's TCP controller on the listener, which each accepted socket inherits; refused, the
/// host's default stays and the session goes on. Returns the one in force. docs/transport/design.md §Rules
pub(crate) fn set_congestion(listener: &TcpListener, name: &str) -> String {
    let socket = SockRef::from(listener);
    if let Err(err) = socket.set_tcp_congestion(name.as_bytes()) {
        warn!(%err, controller = name, "TCP_CONGESTION refused: WebSocket sessions run on the host's default");
    }
    congestion(socket)
}

fn congestion(socket: SockRef) -> String {
    let name = socket.tcp_congestion().unwrap_or_default();
    String::from_utf8_lossy(name.split(|&b| b == 0).next().unwrap_or_default()).into_owned()
}

async fn accept(listener: &TcpListener) -> std::io::Result<(TcpStream, SocketAddr)> {
    let (tcp, peer) = listener.accept().await?;
    tcp.set_nodelay(true)?;
    SockRef::from(&tcp).set_tcp_keepalive(&KEEPALIVE)?;
    Ok((tcp, peer))
}

/// A refusal's code on a Close: the private range, `docs/WIRE.md` §Refusing a series.
const SERIES_REFUSAL_BASE: u16 = 4000;

pub(super) async fn session(tcp: TcpStream, tls: TlsAcceptor, sessions: Sessions) -> Result<()> {
    let mut url = String::new();
    let read_url = |request: &Request, response: Response| {
        let header = |name| request.headers().get(name).and_then(|v| v.to_str().ok());
        let (origin, host) = (header("origin"), header("host").unwrap_or_default());
        if !sessions.origins.admit(origin, host) {
            log_origin_refusal(origin, host);
            let mut forbidden = ErrorResponse::new(None);
            *forbidden.status_mut() = StatusCode::FORBIDDEN;
            return Err(forbidden);
        }
        url = request.uri().to_string();
        Ok(response)
    };
    let handshake = async {
        let tls = tls.accept(tcp).await.context("TLS handshake")?;
        let config = WebSocketConfig::default()
            .max_message_size(Some(MAX_FOD_LEN))
            .max_frame_size(Some(MAX_FOD_LEN));
        tokio_tungstenite::accept_hdr_async_with_config(tls, read_url, Some(config))
            .await
            .context("WebSocket upgrade")
    };
    let socket = tokio::time::timeout(HANDSHAKE, handshake).await.context("WebSocket handshake deadline")??;
    let (mut sink, mut stream) = socket.split();
    let store = match sessions.store_for(&url).await {
        Ok(store) => store,
        Err(refusal) => {
            log_series_refusal(refusal, &url);
            let close = CloseFrame { code: (SERIES_REFUSAL_BASE + refusal.code() as u16).into(), reason: refusal.reason().into() };
            let _ = sink.send(Message::Close(Some(close))).await;
            return Ok(());
        }
    };
    let opening = sessions.opening_ask.then(|| parse_opening_ask(&url, store.frame_count())).flatten();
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
    err.chain().any(|e| e.downcast_ref::<tungstenite::Error>().is_some())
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
        assert!(on_the_socket(&write), "a write to a closed socket was not the client's close");
        assert!(!on_the_socket(&read), "a failed read from disk was taken for the client's close");
    }

    /// Every accepted socket probes a silent peer on `KEEPALIVE`'s schedule, with Nagle off.
    #[tokio::test]
    async fn an_accepted_socket_probes_a_silent_peer() {
        let listener = TcpListener::bind("127.0.0.1:0").await.expect("bind");
        let _client = TcpStream::connect(listener.local_addr().expect("addr")).await.expect("connect");
        let (tcp, _) = accept(&listener).await.expect("accept");
        let socket = SockRef::from(&tcp);
        assert!(socket.keepalive().expect("SO_KEEPALIVE"), "keep-alive is off");
        assert_eq!(socket.tcp_keepalive_time().expect("TCP_KEEPIDLE"), Duration::from_secs(20));
        assert_eq!(socket.tcp_keepalive_interval().expect("TCP_KEEPINTVL"), Duration::from_secs(5));
        assert!(tcp.nodelay().expect("TCP_NODELAY"), "Nagle is on");
    }

    /// A controller set on the listener is the one an accepted socket runs, read back from that socket.
    /// `reno` is never a stock host's default, so the default cannot pass for it.
    #[tokio::test]
    async fn an_accepted_socket_runs_the_controller_set_on_the_listener() {
        let listener = TcpListener::bind("127.0.0.1:0").await.expect("bind");
        assert_eq!(set_congestion(&listener, "reno"), "reno");
        let _client = TcpStream::connect(listener.local_addr().expect("addr")).await.expect("connect");
        let (tcp, _) = accept(&listener).await.expect("accept");
        assert_eq!(congestion(SockRef::from(&tcp)), "reno");
    }

    /// A controller the kernel refuses leaves the host's default on the listener and on what it
    /// accepts, and the name returned is that default, not the one asked for.
    #[tokio::test]
    async fn a_refused_controller_leaves_the_hosts_default() {
        let listener = TcpListener::bind("127.0.0.1:0").await.expect("bind");
        let default = congestion(SockRef::from(&listener));
        assert!(!default.is_empty(), "no controller read back");
        assert_eq!(set_congestion(&listener, "no-such-controller"), default);
        let _client = TcpStream::connect(listener.local_addr().expect("addr")).await.expect("connect");
        let (tcp, _) = accept(&listener).await.expect("accept");
        assert_eq!(congestion(SockRef::from(&tcp)), default);
    }
}
