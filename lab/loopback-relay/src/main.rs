//! The page's WebSocket on loopback, each one relayed onto its own raw QUIC session to the server.
//! The WebSocket side is `docs/WIRE.md` §The WebSocket mapping; the QUIC side §The raw QUIC mapping.
//! Why it exists: `docs/native/evidence/relayed-page-cost.md`.

use anyhow::{Context, Result};
use clap::Parser;
use frame_envelope::{envelope_len, FRAME_HEAD_LEN, INDEX_LEN};
use futures_util::{SinkExt, StreamExt};
use native_client::transport::{cert_hash, ALPN};
use std::sync::Arc;
use tokio::io::AsyncReadExt;
use tokio::net::{TcpListener, TcpStream};
use tokio::sync::mpsc;
use tokio_tungstenite::tungstenite::handshake::server::{Request, Response};
use tokio_tungstenite::tungstenite::Message;
use wtransport::quinn;
use wtransport::tls::client::{build_default_tls_config, ServerHashVerification};
use wtransport::tls::{rustls::RootCertStore, Sha256Digest};

/// The server's own split of a frame into WebSocket messages.
const MESSAGE_BYTES: usize = 64 * 1024;

#[derive(Parser)]
struct Args {
    /// `https://host:port/`, the server's QUIC endpoint (or a link in front of it).
    #[arg(long)]
    server: String,
    #[arg(long)]
    cert_sha256: String,
    #[arg(long, default_value = "127.0.0.1:0")]
    listen: String,
}

#[tokio::main]
async fn main() -> Result<()> {
    let _ = wtransport::tls::rustls::crypto::ring::default_provider().install_default();
    let args = Args::parse();
    let pin = cert_hash(&args.cert_sha256)?;
    let addr = tokio::net::lookup_host(
        args.server
            .trim_start_matches("https://")
            .trim_end_matches('/'),
    )
    .await?
    .next()
    .context("no address for --server")?;
    let endpoint = native_client::transport::endpoint(addr)?;
    let listener = TcpListener::bind(&args.listen).await?;
    println!("ws_url=ws://{}/", listener.local_addr()?);
    for session in 1.. {
        let (tcp, _) = listener.accept().await?;
        let (endpoint, config) = (endpoint.clone(), client_config(pin)?);
        tokio::spawn(async move {
            match relay(session, tcp, endpoint, config, addr).await {
                Ok(()) => note(session, format_args!("ended: the page closed")),
                Err(err) => note(session, format_args!("ended: {err:#}")),
            }
        });
    }
    Ok(())
}

/// One stderr line, stamped in Unix seconds, so a visit's lines can be told from its neighbours'.
fn note(session: u64, what: std::fmt::Arguments) {
    let now = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .unwrap_or_default();
    eprintln!("{:.3} session {session} {what}", now.as_secs_f64());
}

/// The receive windows are native-client's, which are Chromium's: the same credit as the direct page.
fn client_config(pin: [u8; 32]) -> Result<quinn::ClientConfig> {
    let verifier = ServerHashVerification::new([Sha256Digest::new(pin)]);
    let mut tls =
        build_default_tls_config(Arc::new(RootCertStore::empty()), Some(Arc::new(verifier)));
    tls.alpn_protocols = vec![ALPN.to_vec()];
    let windows = native_client::transport::Windows::default();
    let mut transport = quinn::TransportConfig::default();
    transport.stream_receive_window(quinn::VarInt::from_u64(windows.stream)?);
    transport.receive_window(quinn::VarInt::from_u64(windows.connection)?);
    let mut config = quinn::ClientConfig::new(Arc::new(
        quinn::crypto::rustls::QuicClientConfig::try_from(tls)?,
    ));
    config.transport_config(Arc::new(transport));
    Ok(config)
}

async fn relay(
    session: u64,
    tcp: TcpStream,
    endpoint: quinn::Endpoint,
    config: quinn::ClientConfig,
    addr: std::net::SocketAddr,
) -> Result<()> {
    tcp.set_nodelay(true)?;
    let mut opening = None;
    let ws = tokio_tungstenite::accept_hdr_async(tcp, |request: &Request, response: Response| {
        opening = request.uri().query().and_then(opening_ask);
        Ok(response)
    })
    .await
    .context("WebSocket upgrade")?;
    note(
        session,
        format_args!(
            "opened, opening ask {}",
            opening.as_deref().unwrap_or("none")
        ),
    );
    let connection = endpoint
        .connect_with(config, addr, "localhost")?
        .await
        .context("QUIC handshake")?;
    let (mut control_tx, control_rx) = connection.open_bi().await?;
    if let Some(json) = opening {
        control_tx.write_all(&fod_framed(&json)).await?;
    }
    let (ws_tx, mut ws_rx) = ws.split();
    let (to_page, outbox) = mpsc::channel::<Outgoing>(64);

    tokio::spawn(server_fod(control_rx, to_page.clone()));
    tokio::spawn(media(session, connection.clone(), to_page));
    let writer = tokio::spawn(write_to_page(session, outbox, ws_tx));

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
    connection.close(0u32.into(), b"done");
    writer.abort();
    Ok(())
}

fn fod_framed(json: &str) -> Vec<u8> {
    let mut framed = (json.len() as u32).to_le_bytes().to_vec();
    framed.extend_from_slice(json.as_bytes());
    framed
}

/// The upgrade URL's `ask=` as the FoD message raw QUIC sends in its place: `docs/WIRE.md` §The raw QUIC mapping.
fn opening_ask(query: &str) -> Option<String> {
    let ask = query.split('&').find_map(|f| f.strip_prefix("ask="))?;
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
            opening_ask("x=1&ask=frame:7").as_deref(),
            Some(r#"{"op":"request_frame","frame":7}"#)
        );
        assert_eq!(opening_ask("ask=fill:a-3"), None);
        assert_eq!(opening_ask("ask=whole"), None);
        assert_eq!(opening_ask("other=1"), None);
    }
}
