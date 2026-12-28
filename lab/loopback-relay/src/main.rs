//! The page's WebSocket on loopback, each one relayed onto its own raw QUIC session to the server.
//! The WebSocket side is `docs/WIRE.md` §The WebSocket mapping; the QUIC side §The raw QUIC mapping.
//! Why it exists: `docs/native/evidence/relayed-page-cost.md`.

use anyhow::{Context, Result};
use clap::Parser;
use frame_envelope::{envelope_len, FRAME_HEAD_LEN, INDEX_LEN};
use futures_util::{SinkExt, StreamExt};
use native_client::transport::{cert_hash, ALPN};
use std::sync::Arc;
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
    let (mut ws_tx, mut ws_rx) = ws.split();
    let (to_page, mut outbox) = mpsc::channel::<(Forwarded, Vec<Message>)>(64);

    tokio::spawn(server_fod(control_rx, to_page.clone()));
    tokio::spawn(media(session, connection.clone(), to_page));
    let writer = tokio::spawn(async move {
        while let Some((what, messages)) = outbox.recv().await {
            for message in messages {
                if ws_tx.feed(message).await.is_err() {
                    return note(session, format_args!("to the page failed: {what}"));
                }
            }
            if ws_tx.flush().await.is_err() {
                return note(session, format_args!("to the page failed: {what}"));
            }
            note(session, format_args!("to the page: {what}"));
        }
    });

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

/// What one item of the page's outbox carries, as the relay's log names it.
enum Forwarded {
    Fod(String),
    Frame(u32),
}

impl std::fmt::Display for Forwarded {
    fn fmt(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
        match self {
            Forwarded::Fod(json) => write!(f, "{json}"),
            Forwarded::Frame(i) => write!(f, "frame {i}"),
        }
    }
}

/// `[4B LE len][JSON]` on the control stream, one text message each.
async fn server_fod(
    mut rx: quinn::RecvStream,
    to_page: mpsc::Sender<(Forwarded, Vec<Message>)>,
) -> Result<()> {
    loop {
        let mut len = [0u8; 4];
        rx.read_exact(&mut len).await?;
        let len = u32::from_le_bytes(len) as usize;
        fod::check_fod_len(len)?;
        let mut body = vec![0u8; len];
        rx.read_exact(&mut body).await?;
        let json = String::from_utf8(body)?;
        to_page
            .send((Forwarded::Fod(json.clone()), vec![Message::text(json)]))
            .await?;
    }
}

/// Each uni read on its own; an envelope goes to the writer as one item, so two never interleave on the one socket.
async fn media(
    session: u64,
    connection: quinn::Connection,
    to_page: mpsc::Sender<(Forwarded, Vec<Message>)>,
) {
    while let Ok(mut uni) = connection.accept_uni().await {
        let to_page = to_page.clone();
        tokio::spawn(async move {
            while let Ok(envelope) = read_envelope(session, &mut uni).await {
                let index =
                    u32::from_be_bytes(envelope[4..FRAME_HEAD_LEN].try_into().unwrap_or_default());
                note(session, format_args!("from the server: frame {index}"));
                let messages = envelope
                    .chunks(MESSAGE_BYTES)
                    .map(|c| Message::binary(c.to_vec()))
                    .collect();
                if to_page
                    .send((Forwarded::Frame(index), messages))
                    .await
                    .is_err()
                {
                    return;
                }
            }
        });
    }
}

/// Errs at a clean end too: the stream is done either way.
async fn read_envelope(session: u64, uni: &mut quinn::RecvStream) -> Result<Vec<u8>> {
    let mut head = [0u8; FRAME_HEAD_LEN];
    uni.read_exact(&mut head).await?;
    let index = u32::from_be_bytes(head[4..].try_into()?);
    note(session, format_args!("head of frame {index}"));
    let len = envelope_len(head[..4].try_into()?).map_err(anyhow::Error::msg)?;
    let mut envelope = head.to_vec();
    envelope.resize(FRAME_HEAD_LEN + len - INDEX_LEN, 0);
    uni.read_exact(&mut envelope[FRAME_HEAD_LEN..]).await?;
    Ok(envelope)
}

#[cfg(test)]
mod tests {
    use super::opening_ask;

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
