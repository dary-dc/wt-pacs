//! The page's WebSocket on loopback, each one relayed onto its own session to the server: raw QUIC, or the server's
//! own WebSocket where QUIC gives no answer within [`QUIC_DEADLINE`]. Both sides are `docs/WIRE.md`.
//! Why it exists and what it is checked by: `docs/app/evidence/page-whole-android.md`.

use anyhow::{Context, Result};
use frame_envelope::{envelope_len, FRAME_HEAD_LEN, INDEX_LEN};
use futures_util::stream::SplitSink;
use futures_util::{SinkExt, StreamExt};
use native_client::transport::ALPN;
use std::collections::HashSet;
use std::net::SocketAddr;
use std::sync::{Arc, Mutex};
use std::time::Duration;
use tokio::net::{TcpListener, TcpStream};
use tokio::sync::watch;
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
            anyhow::Ok((TcpListener::bind(listen).await?, upstream, new_endpoint()?))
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
        if let Ok(endpoint) = new_endpoint() {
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

fn new_endpoint() -> Result<quinn::Endpoint> {
    Ok(quinn::Endpoint::client("0.0.0.0:0".parse()?)?)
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
                Ok(Ok(connection)) => {
                    note(session, format_args!("QUIC connected"));
                    return over_quic(session, page, connection, ask).await;
                }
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
    let to_page: ToPage = Arc::new(tokio::sync::Mutex::new(ws_tx));
    let fod = tokio::spawn(server_fod(session, control_rx, to_page.clone()));
    let media = tokio::spawn(media(session, connection.clone(), to_page));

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
    fod.abort();
    media.abort();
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

/// The page's socket; a holder writes one FoD message or one whole envelope, so two never interleave.
type ToPage = Arc<tokio::sync::Mutex<SplitSink<WebSocketStream<TcpStream>, Message>>>;

/// `[4B LE len][JSON]` on the control stream, one text message each.
async fn server_fod(session: u64, mut rx: quinn::RecvStream, to_page: ToPage) -> Result<()> {
    loop {
        let mut len = [0u8; 4];
        rx.read_exact(&mut len).await?;
        let len = u32::from_le_bytes(len) as usize;
        fod::check_fod_len(len)?;
        let mut body = vec![0u8; len];
        rx.read_exact(&mut body).await?;
        let json = String::from_utf8(body)?;
        to_page
            .lock()
            .await
            .send(Message::text(json.clone()))
            .await?;
        note(session, format_args!("to the page: {json}"));
    }
}

/// Only the opening envelope forwards as it lands: a later one may be a fill an ask ranked above it would wait behind,
/// `docs/app/evidence/relay-first-picture.md` §Limit.
async fn media(session: u64, connection: quinn::Connection, to_page: ToPage) {
    let mut opening = true;
    while let Ok(mut uni) = connection.accept_uni().await {
        note(session, format_args!("from the server: a stream"));
        let to_page = to_page.clone();
        let as_it_lands = std::mem::take(&mut opening);
        tokio::spawn(async move {
            if as_it_lands
                && forward_as_it_lands(session, &mut uni, &to_page)
                    .await
                    .is_err()
            {
                return;
            }
            while let Ok(envelope) = read_envelope(&mut uni).await {
                if forward_whole(session, &envelope, &to_page).await.is_err() {
                    return;
                }
            }
        });
    }
}

/// The head, then each 64 KiB as it lands: a message per read falls behind on the page, relay-first-picture.md §Rerun 1.
async fn forward_as_it_lands(
    session: u64,
    uni: &mut quinn::RecvStream,
    to_page: &ToPage,
) -> Result<()> {
    let mut head = [0u8; FRAME_HEAD_LEN];
    uni.read_exact(&mut head).await?;
    let index = frame_index(&head);
    let mut left = envelope_len(head[..4].try_into()?).map_err(anyhow::Error::msg)? - INDEX_LEN;
    let mut page = to_page.lock().await;
    page.send(Message::binary(head.to_vec())).await?;
    while left > 0 {
        let mut message = vec![0u8; left.min(MESSAGE_BYTES)];
        uni.read_exact(&mut message).await?;
        left -= message.len();
        if left == 0 {
            note(session, format_args!("from the server: frame {index}"));
        }
        page.send(Message::binary(message)).await?;
    }
    note(session, format_args!("to the page: frame {index}"));
    Ok(())
}

async fn forward_whole(session: u64, envelope: &[u8], to_page: &ToPage) -> Result<()> {
    let index = frame_index(envelope);
    note(session, format_args!("from the server: frame {index}"));
    let mut page = to_page.lock().await;
    for message in envelope.chunks(MESSAGE_BYTES) {
        page.feed(Message::binary(message.to_vec())).await?;
    }
    page.flush().await?;
    note(session, format_args!("to the page: frame {index}"));
    Ok(())
}

/// Errs at a clean end too: the stream is done either way.
async fn read_envelope(uni: &mut quinn::RecvStream) -> Result<Vec<u8>> {
    let mut head = [0u8; FRAME_HEAD_LEN];
    uni.read_exact(&mut head).await?;
    let len = envelope_len(head[..4].try_into()?).map_err(anyhow::Error::msg)?;
    let mut envelope = head.to_vec();
    envelope.resize(FRAME_HEAD_LEN + len - INDEX_LEN, 0);
    uni.read_exact(&mut envelope[FRAME_HEAD_LEN..]).await?;
    Ok(envelope)
}

fn frame_index(envelope: &[u8]) -> u32 {
    u32::from_be_bytes(envelope[4..FRAME_HEAD_LEN].try_into().unwrap_or_default())
}

#[cfg(target_os = "android")]
mod android;

#[cfg(test)]
mod tests {
    use super::*;
    use tokio::sync::oneshot;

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

    fn quic_server() -> (quinn::ServerConfig, [u8; 32]) {
        let _ = rustls::crypto::ring::default_provider().install_default();
        let now = time::OffsetDateTime::now_utc();
        let key_pair = rcgen::KeyPair::generate_for(&rcgen::PKCS_ECDSA_P256_SHA256).unwrap();
        let mut params = rcgen::CertificateParams::new(vec!["localhost".into()]).unwrap();
        params.not_before = now - time::Duration::hours(1);
        params.not_after = now + time::Duration::days(7);
        let der = rustls::pki_types::CertificateDer::from(
            params.self_signed(&key_pair).unwrap().der().to_vec(),
        );
        let pin = ring::digest::digest(&ring::digest::SHA256, &der)
            .as_ref()
            .try_into()
            .unwrap();
        let key = rustls::pki_types::PrivateKeyDer::try_from(key_pair.serialize_der()).unwrap();
        let mut tls = rustls::ServerConfig::builder()
            .with_no_client_auth()
            .with_single_cert(vec![der], key)
            .unwrap();
        tls.alpn_protocols = vec![ALPN.to_vec()];
        let quic = quinn::crypto::rustls::QuicServerConfig::try_from(tls).unwrap();
        (quinn::ServerConfig::with_crypto(Arc::new(quic)), pin)
    }

    fn envelope(index: u32, len: u32) -> Vec<u8> {
        let mut envelope = frame_envelope::frame_head(index, len).to_vec();
        envelope.extend((0..len).map(|i| (i ^ index) as u8));
        envelope
    }

    /// The relay in front of `serve`, which is given the server's side of the relay's one connection; the page asks
    /// for frame 0 and reads until it has `want` bytes, telling `serve` once its first message is in.
    fn through_the_relay<S, F>(serve: S, want: usize) -> Vec<u8>
    where
        S: FnOnce(quinn::Connection, oneshot::Receiver<()>) -> F + Send + 'static,
        F: std::future::Future<Output = ()> + Send,
    {
        let (config, pin) = quic_server();
        let runtime = tokio::runtime::Runtime::new().unwrap();
        let server = runtime
            .block_on(async { quinn::Endpoint::server(config, "127.0.0.1:0".parse().unwrap()) })
            .unwrap();
        let server_at = server.local_addr().unwrap();
        let (first_in, first_seen) = oneshot::channel::<()>();
        let serving = runtime.spawn(async move {
            let connection = server.accept().await.unwrap().await.unwrap();
            let _control = connection.accept_bi().await.unwrap();
            serve(connection.clone(), first_seen).await;
            connection.closed().await;
        });
        let relay = Relay::start(
            &format!("https://{server_at}"),
            Some(pin),
            "127.0.0.1:0",
            "k".into(),
            0,
        )
        .unwrap();
        let port = relay.port();
        let received = runtime.block_on(async move {
            let tcp = TcpStream::connect(("127.0.0.1", port)).await.unwrap();
            let url = format!("ws://127.0.0.1:{port}/?key=k&ask=frame:0");
            let (mut page, _) = tokio_tungstenite::client_async(url, tcp).await.unwrap();
            let mut received = next_bytes(&mut page)
                .await
                .expect("the page's first message");
            first_in.send(()).unwrap();
            while received.len() < want {
                received.extend(
                    next_bytes(&mut page)
                        .await
                        .expect("the page's next message"),
                );
            }
            received
        });
        relay.stop();
        serving.abort();
        received
    }

    async fn next_bytes(page: &mut WebSocketStream<TcpStream>) -> Option<Vec<u8>> {
        let message = tokio::time::timeout(Duration::from_secs(5), page.next())
            .await
            .ok()??;
        Some(message.ok()?.into_data().to_vec())
    }

    /// The page has frame 0's head and first read while the server still holds the rest of its envelope.
    #[test]
    fn the_page_has_a_frames_first_bytes_before_its_last_is_sent() {
        let frame = envelope(0, 200_000);
        let sent = frame.clone();
        let received = through_the_relay(
            |connection, first_seen| async move {
                let mut uni = connection.open_uni().await.unwrap();
                uni.write_all(&sent[..FRAME_HEAD_LEN + 1000]).await.unwrap();
                first_seen.await.unwrap();
                uni.write_all(&sent[FRAME_HEAD_LEN + 1000..]).await.unwrap();
                uni.finish().unwrap();
            },
            frame.len(),
        );
        assert!(
            received == frame,
            "the envelope's bytes, joined, as the server sent them"
        );
    }

    /// A second stream that lands whole while the opening one is mid-envelope reaches the page after the opening's last byte.
    #[test]
    fn two_streams_envelopes_never_interleave_on_the_page() {
        let (first, second) = (envelope(0, 200_000), envelope(1, 50_000));
        let (a, b) = (first.clone(), second.clone());
        let received = through_the_relay(
            |connection, first_seen| async move {
                let mut one = connection.open_uni().await.unwrap();
                one.write_all(&a[..FRAME_HEAD_LEN + 1000]).await.unwrap();
                first_seen.await.unwrap();
                let mut two = connection.open_uni().await.unwrap();
                two.write_all(&b).await.unwrap();
                two.finish().unwrap();
                tokio::time::sleep(Duration::from_millis(200)).await;
                one.write_all(&a[FRAME_HEAD_LEN + 1000..]).await.unwrap();
                one.finish().unwrap();
            },
            first.len() + second.len(),
        );
        assert!(
            received == [first, second].concat(),
            "the first envelope whole, then the second"
        );
    }

    /// After the opening, a frame that lands whole while a fill frame is mid-envelope reaches the page first: the
    /// relay keeps the order the server ranked (asks above fills), not the order the streams were opened.
    #[test]
    fn an_ask_landing_whole_during_a_fill_reaches_the_page_first() {
        let (opening, fill, ask) = (envelope(0, 1000), envelope(1, 200_000), envelope(2, 50_000));
        let (o, f, a) = (opening.clone(), fill.clone(), ask.clone());
        let received = through_the_relay(
            |connection, first_seen| async move {
                let mut zero = connection.open_uni().await.unwrap();
                zero.write_all(&o).await.unwrap();
                zero.finish().unwrap();
                first_seen.await.unwrap();
                let mut one = connection.open_uni().await.unwrap();
                one.write_all(&f[..FRAME_HEAD_LEN + 1000]).await.unwrap();
                tokio::time::sleep(Duration::from_millis(100)).await;
                let mut two = connection.open_uni().await.unwrap();
                two.write_all(&a).await.unwrap();
                two.finish().unwrap();
                tokio::time::sleep(Duration::from_millis(500)).await;
                one.write_all(&f[FRAME_HEAD_LEN + 1000..]).await.unwrap();
                one.finish().unwrap();
            },
            opening.len() + fill.len() + ask.len(),
        );
        assert!(
            received == [opening, ask, fill].concat(),
            "the opening, then the ask's frame, then the fill's"
        );
    }
}
