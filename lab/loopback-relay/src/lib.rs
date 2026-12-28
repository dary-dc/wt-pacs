//! The page's WebSocket on loopback, each one relayed onto its own session to the server: raw QUIC, or the server's
//! own WebSocket where QUIC gives no answer within [`QUIC_DEADLINE`]. Both sides are `docs/WIRE.md`.
//! Why it exists and what it is checked by: `docs/app/evidence/page-whole-android.md`.

use anyhow::{Context, Result};
use frame_envelope::{envelope_len, FRAME_HEAD_LEN, INDEX_LEN};
use futures_util::{SinkExt, StreamExt};
use native_client::transport::ALPN;
use std::collections::HashSet;
use std::net::SocketAddr;
use std::sync::{Arc, Mutex};
use std::time::Duration;
use tokio::io::AsyncReadExt;
use tokio::net::{TcpListener, TcpStream};
use tokio::sync::{mpsc, watch};
use tokio_tungstenite::tungstenite::handshake::server::{ErrorResponse, Request, Response};
use tokio_tungstenite::tungstenite::{http, Message};
use tokio_tungstenite::WebSocketStream;
use wtransport::quinn;
use wtransport::tls::client::{build_default_tls_config, ServerHashVerification};
use wtransport::tls::rustls::{self, client::danger::ServerCertVerifier, RootCertStore};
use wtransport::tls::Sha256Digest;

/// The server's own split of a frame into WebSocket messages.
const MESSAGE_BYTES: usize = 64 * 1024;
const QUIC_DEADLINE: Duration = Duration::from_secs(1);
/// Chromium's ping of an idle connection with open streams; quinn sends none unless asked: page-whole-android.md §Results.
const KEEP_ALIVE: Duration = Duration::from_secs(15);

/// The relay on its own runtime: started once by the app, told of each new default network, stopped with the app.
pub struct Relay {
    runtime: tokio::runtime::Runtime,
    port: u16,
    shared: Arc<Shared>,
}

struct Shared {
    upstream: Upstream,
    key: String,
    endpoint: Mutex<quinn::Endpoint>,
    /// The default network as the system names it; 0 where it does not.
    network: watch::Sender<u64>,
    udp_dropped: Mutex<HashSet<u64>>,
}

struct Upstream {
    addr: SocketAddr,
    name: String,
    /// The certificate's SHA-256 for a lab server; `None`, the web's roots.
    pin: Option<[u8; 32]>,
}

impl Relay {
    /// The page's upgrade must carry `key=<key>` in its query; anything else is refused with 403.
    pub fn start(
        server: &str,
        pin: Option<[u8; 32]>,
        listen: &str,
        key: String,
        network: u64,
    ) -> Result<Relay> {
        let _ = rustls::crypto::ring::default_provider().install_default();
        let runtime = tokio::runtime::Builder::new_multi_thread()
            .enable_all()
            .build()?;
        let (listener, upstream, endpoint) = runtime.block_on(async {
            let authority = server.trim_start_matches("https://").trim_end_matches('/');
            let addr = tokio::net::lookup_host(authority)
                .await?
                .next()
                .context("no address for the server")?;
            let name = authority
                .rsplit_once(':')
                .map_or(authority, |(h, _)| h)
                .trim_matches(['[', ']']);
            let upstream = Upstream {
                addr,
                name: name.to_string(),
                pin,
            };
            let endpoint = native_client::transport::endpoint(addr)?;
            anyhow::Ok((TcpListener::bind(listen).await?, upstream, endpoint))
        })?;
        let port = listener.local_addr()?.port();
        let shared = Arc::new(Shared {
            upstream,
            key,
            endpoint: Mutex::new(endpoint),
            network: watch::Sender::new(network),
            udp_dropped: Mutex::default(),
        });
        runtime.spawn(accept(listener, shared.clone()));
        Ok(Relay {
            runtime,
            port,
            shared,
        })
    }

    pub fn port(&self) -> u16 {
        self.port
    }

    /// Every session ends, so the page re-dials and asks again what it is owed; the next dial leaves from a new socket.
    pub fn network_changed(&self, network: u64) {
        let _inside = self.runtime.enter();
        if let Ok(endpoint) = native_client::transport::endpoint(self.shared.upstream.addr) {
            *self.shared.endpoint.lock().unwrap() = endpoint;
        }
        self.shared
            .network
            .send_if_modified(|n| std::mem::replace(n, network) != network);
    }

    pub fn stop(self) {
        self.runtime.shutdown_background();
    }
}

/// One stderr line, stamped in Unix seconds, so a visit's lines can be told from its neighbours'.
fn note(session: u64, what: std::fmt::Arguments) {
    let now = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .unwrap_or_default();
    eprintln!("{:.3} session {session} {what}", now.as_secs_f64());
}

async fn accept(listener: TcpListener, shared: Arc<Shared>) {
    for session in 1.. {
        let Ok((tcp, _)) = listener.accept().await else {
            continue;
        };
        let shared = shared.clone();
        tokio::spawn(async move {
            match relay(session, tcp, &shared).await {
                Ok(how) => note(session, format_args!("ended: {how}")),
                Err(err) => note(session, format_args!("ended: {err:#}")),
            }
        });
    }
}

async fn relay(session: u64, tcp: TcpStream, shared: &Shared) -> Result<&'static str> {
    tcp.set_nodelay(true)?;
    let mut query = String::new();
    let page = tokio_tungstenite::accept_hdr_async(tcp, |request: &Request, response: Response| {
        query = request.uri().query().unwrap_or("").to_string();
        if query
            .split('&')
            .any(|f| f.strip_prefix("key=") == Some(&shared.key))
        {
            Ok(response)
        } else {
            Err(refused())
        }
    })
    .await
    .context("WebSocket upgrade")?;
    let ask = query
        .split('&')
        .find(|f| f.starts_with("ask="))
        .map(str::to_string);
    note(
        session,
        format_args!("opened, opening ask {}", ask.as_deref().unwrap_or("none")),
    );
    let mut changed = shared.network.subscribe();
    let network = *changed.borrow_and_update();
    let carried = async {
        if !shared.udp_dropped.lock().unwrap().contains(&network) {
            let endpoint = shared.endpoint.lock().unwrap().clone();
            let upstream = &shared.upstream;
            let dial =
                endpoint.connect_with(client_config(upstream)?, upstream.addr, &upstream.name)?;
            match tokio::time::timeout(QUIC_DEADLINE, dial).await {
                Ok(Ok(connection)) => return over_quic(session, page, connection, ask).await,
                Ok(Err(err)) => note(session, format_args!("QUIC refused: {err}")),
                Err(_) => {
                    shared.udp_dropped.lock().unwrap().insert(network);
                    note(
                        session,
                        format_args!(
                            "no QUIC answer in {QUIC_DEADLINE:?}: network {network} goes over TCP"
                        ),
                    );
                }
            }
        }
        over_websocket(session, page, &shared.upstream, ask).await
    };
    tokio::select! {
        carried = carried => carried.map(|()| "the page or the server closed"),
        _ = changed.changed() => Ok("the network changed"),
    }
}

fn refused() -> ErrorResponse {
    let mut response = ErrorResponse::new(None);
    *response.status_mut() = http::StatusCode::FORBIDDEN;
    response
}

fn tls(upstream: &Upstream, alpn: &[u8]) -> rustls::ClientConfig {
    let pinned = upstream.pin.map(|pin| {
        Arc::new(ServerHashVerification::new([Sha256Digest::new(pin)]))
            as Arc<dyn ServerCertVerifier>
    });
    let roots = RootCertStore {
        roots: webpki_roots::TLS_SERVER_ROOTS.to_vec(),
    };
    let mut tls = build_default_tls_config(Arc::new(roots), pinned);
    tls.alpn_protocols = vec![alpn.to_vec()];
    tls
}

/// The receive windows are native-client's, which are Chromium's: the same credit as the direct page.
fn client_config(upstream: &Upstream) -> Result<quinn::ClientConfig> {
    let windows = native_client::transport::Windows::default();
    let mut transport = quinn::TransportConfig::default();
    transport.stream_receive_window(quinn::VarInt::from_u64(windows.stream)?);
    transport.receive_window(quinn::VarInt::from_u64(windows.connection)?);
    transport.keep_alive_interval(Some(KEEP_ALIVE));
    let quic = quinn::crypto::rustls::QuicClientConfig::try_from(tls(upstream, ALPN))?;
    let mut config = quinn::ClientConfig::new(Arc::new(quic));
    config.transport_config(Arc::new(transport));
    Ok(config)
}

/// The server's WebSocket carries the page's messages as they are: both sides are `docs/WIRE.md` §The WebSocket mapping.
async fn over_websocket(
    session: u64,
    page: WebSocketStream<TcpStream>,
    upstream: &Upstream,
    ask: Option<String>,
) -> Result<()> {
    let tcp = TcpStream::connect(upstream.addr).await?;
    tcp.set_nodelay(true)?;
    let name = rustls::pki_types::ServerName::try_from(upstream.name.clone())?;
    let tls = tokio_rustls::TlsConnector::from(Arc::new(tls(upstream, b"http/1.1")));
    let tls = tls
        .connect(name, tcp)
        .await
        .context("the server's TLS over TCP")?;
    let url = format!(
        "wss://{}:{}/{}",
        upstream.name,
        upstream.addr.port(),
        ask.map_or(String::new(), |a| format!("?{a}"))
    );
    let (server, _) = tokio_tungstenite::client_async(url, tls)
        .await
        .context("the server's WebSocket")?;
    note(session, format_args!("over the server's WebSocket"));
    let ((to_server, from_server), (to_page, from_page)) = (server.split(), page.split());
    tokio::select! {
        r = from_server.forward(to_page) => r?,
        r = from_page.forward(to_server) => r?,
    }
    Ok(())
}

/// Closes the connection however the session ends, the tasks that read it included.
struct Closing(quinn::Connection);

impl Drop for Closing {
    fn drop(&mut self) {
        self.0.close(0u32.into(), b"done");
    }
}

async fn over_quic(
    session: u64,
    page: WebSocketStream<TcpStream>,
    connection: quinn::Connection,
    ask: Option<String>,
) -> Result<()> {
    let _closing = Closing(connection.clone());
    let (mut control_tx, control_rx) = connection.open_bi().await?;
    if let Some(json) = ask.as_deref().and_then(opening_ask) {
        control_tx.write_all(&fod_framed(&json)).await?;
    }
    let (ws_tx, mut ws_rx) = page.split();
    let (to_page, outbox) = mpsc::channel::<Outgoing>(64);

    tokio::spawn(server_fod(control_rx, to_page.clone()));
    tokio::spawn(media(session, connection.clone(), to_page));
    let writer = tokio::spawn(write_to_page(session, outbox, ws_tx));

    let from_page = async {
        while let Some(message) = ws_rx.next().await {
            match message? {
                Message::Text(json) => {
                    note(session, format_args!("from the page: {json}"));
                    control_tx.write_all(&fod_framed(&json)).await?
                }
                Message::Close(_) => break,
                _ => {}
            }
        }
        anyhow::Ok(())
    };
    // A connection lost while the page is quiet ends its session now, so its next ask dials instead of failing first.
    let ended = tokio::select! {
        ended = from_page => ended,
        lost = connection.closed() => Err(anyhow::anyhow!("connection lost: {lost}")),
    };
    writer.abort();
    ended
}

fn fod_framed(json: &str) -> Vec<u8> {
    let mut framed = (json.len() as u32).to_le_bytes().to_vec();
    framed.extend_from_slice(json.as_bytes());
    framed
}

/// The upgrade URL's `ask=` as the FoD message raw QUIC sends in its place: `docs/WIRE.md` §The raw QUIC mapping.
fn opening_ask(field: &str) -> Option<String> {
    let ask = field.strip_prefix("ask=")?;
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

/// One item of the page's outbox: the writer sends a frame's messages as they arrive, and all of them before the next item.
enum Outgoing {
    Fod(String),
    Frame {
        index: u32,
        envelope_len: usize,
        messages: mpsc::UnboundedReceiver<Message>,
    },
}

async fn write_to_page<S>(session: u64, mut outbox: mpsc::Receiver<Outgoing>, mut ws_tx: S)
where
    S: futures_util::Sink<Message> + Unpin,
{
    while let Some(item) = outbox.recv().await {
        match item {
            Outgoing::Fod(json) => {
                if ws_tx.send(Message::text(json.clone())).await.is_err() {
                    return note(session, format_args!("to the page failed: {json}"));
                }
                note(session, format_args!("to the page: {json}"));
            }
            Outgoing::Frame {
                index,
                envelope_len,
                mut messages,
            } => {
                let mut sent = 0;
                while let Some(message) = messages.recv().await {
                    sent += message.len();
                    if ws_tx.send(message).await.is_err() {
                        return note(session, format_args!("to the page failed: frame {index}"));
                    }
                }
                if sent < FRAME_HEAD_LEN + envelope_len - INDEX_LEN {
                    let _ = ws_tx.close().await;
                    return note(
                        session,
                        format_args!("frame {index} cut short, socket closed"),
                    );
                }
                note(session, format_args!("to the page: frame {index}"));
            }
        }
    }
}

/// `[4B LE len][JSON]` on the control stream, one text message each.
async fn server_fod(mut rx: quinn::RecvStream, to_page: mpsc::Sender<Outgoing>) -> Result<()> {
    loop {
        let mut len = [0u8; 4];
        rx.read_exact(&mut len).await?;
        let len = u32::from_le_bytes(len) as usize;
        fod::check_fod_len(len)?;
        let mut body = vec![0u8; len];
        rx.read_exact(&mut body).await?;
        to_page
            .send(Outgoing::Fod(String::from_utf8(body)?))
            .await?;
    }
}

async fn media(session: u64, connection: quinn::Connection, to_page: mpsc::Sender<Outgoing>) {
    while let Ok(uni) = connection.accept_uni().await {
        tokio::spawn(frames(session, uni, to_page.clone()));
    }
}

/// A frame queues at its head and its bytes follow as read; unbounded, so a queued frame still drains its stream
/// and frees the connection's window: `docs/app/evidence/scheme-check-stops-short.md` §The relay's rule.
async fn frames<R>(session: u64, mut uni: R, to_page: mpsc::Sender<Outgoing>)
where
    R: tokio::io::AsyncRead + Unpin,
{
    let mut head = [0u8; FRAME_HEAD_LEN];
    while uni.read_exact(&mut head).await.is_ok() {
        let Ok(envelope_len) = envelope_len(head[..4].try_into().unwrap_or_default()) else {
            return;
        };
        let index = u32::from_be_bytes(head[4..].try_into().unwrap_or_default());
        note(session, format_args!("head of frame {index}"));
        let (tx, messages) = mpsc::unbounded_channel();
        let frame = Outgoing::Frame {
            index,
            envelope_len,
            messages,
        };
        if to_page.send(frame).await.is_err() {
            return;
        }
        let _ = tx.send(Message::binary(head.to_vec()));
        let mut left = envelope_len - INDEX_LEN;
        while left > 0 {
            let mut chunk = vec![0u8; left.min(MESSAGE_BYTES)];
            if uni.read_exact(&mut chunk).await.is_err() {
                return;
            }
            left -= chunk.len();
            let _ = tx.send(Message::binary(chunk));
        }
        note(session, format_args!("from the server: frame {index}"));
    }
}

#[cfg(target_os = "android")]
mod android;

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Duration;
    use tokio::io::{duplex, AsyncWriteExt, DuplexStream};
    use tokio_tungstenite::{tungstenite::protocol::Role, WebSocketStream};

    /// The relay from its uni streams to the page's socket, as `relay` wires it.
    async fn relay_to_page(unis: Vec<DuplexStream>) -> WebSocketStream<DuplexStream> {
        let (page_end, relay_end) = duplex(1 << 20);
        let ws = WebSocketStream::from_raw_socket(relay_end, Role::Server, None).await;
        let (to_page, outbox) = mpsc::channel(64);
        tokio::spawn(write_to_page(0, outbox, ws.split().0));
        for uni in unis {
            tokio::spawn(frames(0, uni, to_page.clone()));
            tokio::time::sleep(Duration::from_millis(50)).await;
        }
        WebSocketStream::from_raw_socket(page_end, Role::Client, None).await
    }

    fn envelope(index: u32, codestream_len: usize) -> Vec<u8> {
        let mut e = frame_envelope::frame_head(index, codestream_len as u32).to_vec();
        e.extend((0..codestream_len).map(|i| (i as u32 ^ index) as u8));
        e
    }

    async fn page_reads(page: &mut WebSocketStream<DuplexStream>, bytes: usize) -> Option<Vec<u8>> {
        let mut got = Vec::new();
        while got.len() < bytes {
            let next = tokio::time::timeout(Duration::from_secs(2), page.next()).await;
            match next.ok()??.ok()? {
                Message::Binary(b) => got.extend_from_slice(&b),
                _ => return None,
            }
        }
        Some(got)
    }

    /// A frame whose second half the server has not sent yet already has its first half on the page's socket.
    #[tokio::test]
    async fn a_frame_reaches_the_page_before_it_is_whole() {
        let frame = envelope(3, 4 * MESSAGE_BYTES);
        let half = FRAME_HEAD_LEN + 2 * MESSAGE_BYTES;
        let (mut server, uni) = duplex(1 << 20);
        let mut page = relay_to_page(vec![uni]).await;
        server.write_all(&frame[..half]).await.unwrap();
        assert_eq!(
            page_reads(&mut page, half).await.as_deref(),
            Some(&frame[..half])
        );
        server.write_all(&frame[half..]).await.unwrap();
        assert_eq!(
            page_reads(&mut page, frame.len() - half).await.as_deref(),
            Some(&frame[half..])
        );
    }

    /// Two frames on two streams never interleave on the socket: the later one, though whole, waits for the earlier.
    #[tokio::test]
    async fn frames_never_interleave_on_the_socket() {
        let (first, second) = (envelope(1, 3 * MESSAGE_BYTES), envelope(2, 100));
        let half = FRAME_HEAD_LEN + MESSAGE_BYTES;
        let (mut server_1, uni_1) = duplex(1 << 20);
        let (mut server_2, uni_2) = duplex(1 << 20);
        server_1.write_all(&first[..half]).await.unwrap();
        let mut page = relay_to_page(vec![uni_1, uni_2]).await;
        server_2.write_all(&second).await.unwrap();
        assert_eq!(
            page_reads(&mut page, half).await.as_deref(),
            Some(&first[..half])
        );
        server_1.write_all(&first[half..]).await.unwrap();
        let rest = [&first[half..], &second[..]].concat();
        assert_eq!(page_reads(&mut page, rest.len()).await, Some(rest));
    }

    /// A stream that ends inside a frame closes the page's socket rather than leave it a frame's bytes short.
    #[tokio::test]
    async fn a_frame_cut_short_closes_the_socket() {
        let frame = envelope(5, 2 * MESSAGE_BYTES);
        let (mut server, uni) = duplex(1 << 20);
        let mut page = relay_to_page(vec![uni]).await;
        server
            .write_all(&frame[..FRAME_HEAD_LEN + 10])
            .await
            .unwrap();
        drop(server);
        assert_eq!(
            page_reads(&mut page, FRAME_HEAD_LEN).await.as_deref(),
            Some(&frame[..FRAME_HEAD_LEN])
        );
        let next = tokio::time::timeout(Duration::from_secs(2), page.next())
            .await
            .unwrap();
        assert!(matches!(next, Some(Ok(Message::Close(_))) | None));
    }

    /// The two opening asks the server reads become the FoD messages it would read in their place; anything else, none.
    #[test]
    fn an_opening_ask_becomes_its_fod_message() {
        assert_eq!(
            opening_ask("ask=fill:0-55").as_deref(),
            Some(r#"{"op":"stream_frames","from":0,"to":55}"#)
        );
        assert_eq!(
            opening_ask("ask=frame:7").as_deref(),
            Some(r#"{"op":"request_frame","frame":7}"#)
        );
        assert_eq!(opening_ask("ask=fill:a-3"), None);
        assert_eq!(opening_ask("ask=whole"), None);
        assert_eq!(opening_ask("other=1"), None);
    }
}
