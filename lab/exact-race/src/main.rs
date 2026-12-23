//! Option C of the exact frame's path, in the lab: one browser session carries the view's series and its exact series.
//! The product servers of `scripts/demo-pair.sh` serve each series; this relay is the only peer the browser dials.
//! lab/exact-race/README.md
//!
//! Framing (lab only): a control stream's first byte names its series, 0 the view and 1 the exact; each media stream
//! relayed to the browser starts with the same byte, then carries the product's envelopes unchanged.

use anyhow::{bail, Context, Result};
use clap::Parser;
use series_server::TransportTuning;
use std::net::{Ipv4Addr, SocketAddr};
use std::path::PathBuf;
use std::collections::HashSet;
use std::sync::{Arc, Mutex};
use std::time::Duration;
use wtransport::endpoint::IncomingSessionFuture;
use wtransport::endpoint::endpoint_side::Client;
use wtransport::stream::{RecvStream, SendStream};
use wtransport::{quinn, ClientConfig, Connection, Endpoint, Identity};

#[derive(Parser)]
struct Args {
    #[arg(long, default_value_t = 4435)]
    port: u16,
    /// The view series' server, as the page would dial it.
    #[arg(long, default_value = "https://127.0.0.1:4433/")]
    view: String,
    /// The exact series' server.
    #[arg(long, default_value = "https://127.0.0.1:4434/")]
    exact: String,
    /// quinn priority of the exact series' media streams, above every view stream's rank (`Ranks`).
    #[arg(long, default_value_t = i32::MAX)]
    exact_rank: i32,
    #[arg(long)]
    cert_pem: PathBuf,
    #[arg(long)]
    key_pem: PathBuf,
    /// The browser-facing connection's, as `series-server` takes them.
    #[command(flatten)]
    tuning: TransportTuning,
}

#[tokio::main]
async fn main() -> Result<()> {
    let args = Arc::new(Args::parse());
    let identity = Identity::load_pemfiles(&args.cert_pem, &args.key_pem).await?;
    let tls = wtransport::tls::server::build_default_tls_config(identity);
    let mut quic = quinn::ServerConfig::with_crypto(Arc::new(quinn::crypto::rustls::QuicServerConfig::try_from(tls)?));
    quic.transport_config(Arc::new(args.tuning.to_transport_config()?));
    let endpoint = quinn::Endpoint::server(quic, SocketAddr::from((Ipv4Addr::UNSPECIFIED, args.port)))?;
    // A backend quiet for the idle timeout would end the browser's session with it: one session never idles while the other series moves.
    let mut backends = ClientConfig::builder().with_bind_address(SocketAddr::from((Ipv4Addr::LOCALHOST, 0))).with_no_cert_validation().build();
    // The relay's legs to the servers under the product's default controller too.
    let mut legs = TransportTuning::default().to_transport_config()?;
    legs.keep_alive_interval(Some(Duration::from_secs(5)));
    backends.quic_config_mut().transport_config(Arc::new(legs));
    let backends = Arc::new(Endpoint::client(backends)?);
    println!("relay port={} exact_rank={} {}", args.port, args.exact_rank, args.tuning.describe());
    while let Some(incoming) = endpoint.accept().await {
        let (args, backends) = (Arc::clone(&args), Arc::clone(&backends));
        tokio::spawn(async move {
            if let Err(err) = session(incoming, &args, &backends).await {
                eprintln!("session ended: {err:#}");
            }
        });
    }
    Ok(())
}

/// The browser's one session: both backends dialled at its accept, the view's with the URL's query (its opening ask).
async fn session(incoming: quinn::Incoming, args: &Args, backends: &Endpoint<Client>) -> Result<()> {
    let request = IncomingSessionFuture::with_quic_connecting(incoming.accept()?).await?;
    let query = request.path().split_once('?').map(|(_, q)| format!("?{q}")).unwrap_or_default();
    let (view, exact) = tokio::try_join!(backends.connect(format!("{}{query}", args.view)), backends.connect(&args.exact))?;
    let browser = request.accept().await?;
    let sides = [view, exact];
    let asked = Arc::new(Mutex::new(HashSet::new()));
    let result = tokio::select! {
        r = controls(&browser, &sides, &asked) => r,
        r = view_media(&browser, &sides[0], &asked) => r,
        r = media(&browser, &sides[1], 1, args.exact_rank) => r,
    };
    for side in &sides {
        side.close(0u32.into(), b"browser gone");
    }
    result
}

/// Each browser control stream joined to a new control stream on the backend its first byte names.
async fn controls(browser: &Connection, sides: &[Connection; 2], asked: &Asked) -> Result<()> {
    loop {
        let (to_browser, mut from_browser) = browser.accept_bi().await?;
        let mut tag = [0u8; 1];
        from_browser.read_exact(&mut tag).await.context("control stream's series byte")?;
        let Some(side) = sides.get(tag[0] as usize) else { bail!("no series {}", tag[0]) };
        let (to_side, from_side) = side.open_bi().await?.await?;
        if tag[0] == 0 {
            tokio::spawn(pipe_asks(from_browser, to_side, Arc::clone(asked)));
        } else {
            tokio::spawn(pipe(from_browser, to_side));
        }
        tokio::spawn(pipe(from_side, to_browser));
    }
}

/// The view's frames asked by name and not yet relayed.
type Asked = Arc<Mutex<HashSet<u32>>>;

/// The view's FoD messages piped on, each `request_frame`'s frame noted; framing `[4B LE len][JSON]`, docs/WIRE.md §FoD messages.
async fn pipe_asks(mut from: RecvStream, mut to: SendStream, asked: Asked) -> Result<()> {
    let mut buf = Vec::new();
    let mut chunk = [0u8; 4096];
    while let Some(n) = from.read(&mut chunk).await? {
        to.write_all(&chunk[..n]).await?;
        buf.extend_from_slice(&chunk[..n]);
        while buf.len() >= 4 {
            let len = u32::from_le_bytes(buf[..4].try_into()?) as usize;
            if buf.len() < 4 + len {
                break;
            }
            let msg: serde_json::Value = serde_json::from_slice(&buf[4..4 + len])?;
            if msg["op"] == "request_frame" {
                if let Some(i) = msg["frame"].as_u64() {
                    asked.lock().unwrap().insert(i as u32);
                }
            }
            buf.drain(..4 + len);
        }
    }
    to.finish().await?;
    Ok(())
}

/// The view series' streams ranked as its server ranks them (`server/src/transport/link.rs`): a frame asked by name above
/// every fill frame, earlier asks first; fill frames in the order the server opened them. A frame is told by its envelope's
/// 8-byte head, `[4B BE len][4B BE index]`.
async fn view_media(browser: &Connection, side: &Connection, asked: &Asked) -> Result<()> {
    let asks = Arc::new(std::sync::atomic::AtomicI32::new(0));
    for seq in 0i32.. {
        let mut from_side = side.accept_uni().await?;
        // Opened in the server's order, so a stream credit goes to the earlier frame first, as the server's own would.
        let mut to_browser = browser.open_uni().await?.await?;
        to_browser.set_priority(-seq);
        let (asked, asks) = (Arc::clone(asked), Arc::clone(&asks));
        tokio::spawn(async move {
            let mut head = [0u8; 8];
            from_side.read_exact(&mut head).await?;
            let index = u32::from_be_bytes(head[4..].try_into()?);
            if asked.lock().unwrap().remove(&index) {
                to_browser.set_priority(i32::MAX - 1 - asks.fetch_add(1, std::sync::atomic::Ordering::Relaxed));
            }
            to_browser.write_all(&[0]).await?;
            to_browser.write_all(&head).await?;
            pipe(from_side, to_browser).await
        });
    }
    Ok(())
}

/// Each media stream a backend opens, relayed on a browser stream that starts with the series byte, at `rank`.
async fn media(browser: &Connection, side: &Connection, tag: u8, rank: i32) -> Result<()> {
    loop {
        let from_side = side.accept_uni().await?;
        let mut to_browser = browser.open_uni().await?.await?;
        to_browser.set_priority(rank);
        to_browser.write_all(&[tag]).await?;
        tokio::spawn(pipe(from_side, to_browser));
    }
}

/// Bytes as they come, never copied: quinn's chunks are handed on.
async fn pipe(mut from: RecvStream, mut to: SendStream) -> Result<()> {
    let (from, to) = (from.quic_stream_mut(), to.quic_stream_mut());
    while let Some(chunk) = from.read_chunk(usize::MAX, true).await? {
        to.write_chunk(chunk.bytes).await?;
    }
    to.finish()?;
    Ok(())
}
