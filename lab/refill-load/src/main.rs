//! N raw-QUIC sessions at once, each one fill from its own port; one row per session of when its bytes came.
//! lab/refill-load/README.md

use anyhow::{bail, Context, Result};
use clap::Parser;
use fod::{encode_fod_msg, FodMsg};
use frame_envelope::{envelope_len, FRAME_HEAD_LEN};
use std::net::{SocketAddr, UdpSocket};
use std::sync::Arc;
use std::time::{Duration, Instant};
use tokio::sync::{mpsc, Barrier};
use wtransport::quinn;
use wtransport::tls::client::{build_default_tls_config, ServerHashVerification};
use wtransport::tls::{rustls::RootCertStore, Sha256Digest};

const ALPN: &[u8] = b"wt-pacs/1";
/// Gaps between reads summed above each of these, in µs.
const GAP_FLOORS_US: [u64; 3] = [500, 2_000, 10_000];

#[derive(Parser)]
struct Args {
    #[arg(long, default_value = "127.0.0.1:4433")]
    addr: SocketAddr,
    #[arg(long)]
    cert_sha256: String,
    #[arg(long)]
    sessions: u16,
    /// Session i binds 127.0.0.1:(base_port + i), the port a link's class is chosen by.
    #[arg(long)]
    base_port: u16,
    /// The fill each session asks, `FROM-TO`, both ends included.
    #[arg(long)]
    frames: String,
    #[arg(long, default_value_t = 300)]
    timeout_s: u64,
}

struct Reading {
    at: Instant,
    bytes: u64,
    whole: bool,
}

#[tokio::main]
async fn main() -> Result<()> {
    let args = Args::parse();
    let (from, to) = args.frames.split_once('-').context("--frames is FROM-TO")?;
    let (from, to): (u32, u32) = (from.parse()?, to.parse()?);
    let config = client_config(cert_hash(&args.cert_sha256)?)?;
    let start = Arc::new(Barrier::new(args.sessions as usize));
    let mut sessions = Vec::new();
    for i in 0..args.sessions {
        let port = args.base_port + i;
        let (config, start, addr) = (config.clone(), start.clone(), args.addr);
        let deadline = Duration::from_secs(args.timeout_s);
        sessions.push(tokio::spawn(async move {
            let row = tokio::time::timeout(deadline, session(addr, port, config, start, from, to)).await;
            match row {
                Ok(Ok(row)) => row,
                Ok(Err(e)) => serde_json::json!({ "port": port, "error": format!("{e:#}") }),
                Err(_) => serde_json::json!({ "port": port, "error": "timeout" }),
            }
        }));
    }
    for s in sessions {
        println!("{}", s.await?);
    }
    Ok(())
}

async fn session(addr: SocketAddr, port: u16, config: quinn::ClientConfig, start: Arc<Barrier>, from: u32, to: u32) -> Result<serde_json::Value> {
    let opened = open(addr, port, config).await;
    // Every session reaches the start, a refused one too, or the rest would wait for it.
    start.wait().await;
    // The control stream's receive half is held: dropping it is a goodbye. docs/WIRE.md §FoD messages
    let (endpoint, connection, mut control, _recv) = opened?;
    let asked = Instant::now();
    control.write_all(&encode_fod_msg(&FodMsg::StreamFrames { from, to })?).await?;
    let (tx, mut rx) = mpsc::unbounded_channel();
    let accept = connection.clone();
    tokio::spawn(async move {
        while let Ok(uni) = accept.accept_uni().await {
            tokio::spawn(envelopes(uni, tx.clone()));
        }
    });
    let mut reads = Vec::new();
    let mut whole = 0;
    while whole < to - from + 1 {
        let r = rx.recv().await.context("the connection ended before the fill")?;
        whole += u32::from(r.whole);
        reads.push(r);
    }
    let stats = connection.stats().path;
    connection.close(0u32.into(), b"done");
    endpoint.wait_idle().await;
    Ok(summary(port, asked, &reads, stats.rtt, stats.cwnd))
}

async fn open(addr: SocketAddr, port: u16, config: quinn::ClientConfig) -> Result<(quinn::Endpoint, quinn::Connection, quinn::SendStream, quinn::RecvStream)> {
    let socket = UdpSocket::bind(("127.0.0.1", port)).with_context(|| format!("bind {port}"))?;
    let runtime = quinn::default_runtime().context("no async runtime")?;
    let endpoint = quinn::Endpoint::new(quinn::EndpointConfig::default(), None, socket, runtime)?;
    let connection = endpoint.connect_with(config, addr, "localhost")?.await.context("handshake")?;
    let (control, recv) = connection.open_bi().await?;
    Ok((endpoint, connection, control, recv))
}

fn summary(port: u16, asked: Instant, reads: &[Reading], rtt: Duration, cwnd: u64) -> serde_json::Value {
    let first = reads.first().map_or(asked, |r| r.at);
    let last = reads.last().map_or(asked, |r| r.at);
    let mut gaps = [0u64; GAP_FLOORS_US.len()];
    let mut max_gap = 0u64;
    for pair in reads.windows(2) {
        let gap = pair[1].at.duration_since(pair[0].at).as_micros() as u64;
        max_gap = max_gap.max(gap);
        for (sum, floor) in gaps.iter_mut().zip(GAP_FLOORS_US) {
            if gap > floor {
                *sum += gap;
            }
        }
    }
    serde_json::json!({
        "port": port,
        "bytes": reads.iter().map(|r| r.bytes).sum::<u64>(),
        "first_byte_us": first.duration_since(asked).as_micros() as u64,
        "span_us": last.duration_since(first).as_micros() as u64,
        "gaps_us": GAP_FLOORS_US.iter().zip(gaps).map(|(f, s)| (f.to_string(), serde_json::Value::from(s))).collect::<serde_json::Map<_, _>>(),
        "max_gap_us": max_gap,
        "rtt_us": rtt.as_micros() as u64,
        "cwnd": cwnd,
    })
}

/// Each read as it lands, keeping none of its bytes; `whole` on the read that ends an envelope.
async fn envelopes(mut uni: quinn::RecvStream, tx: mpsc::UnboundedSender<Reading>) {
    let mut scratch = vec![0u8; 64 << 10];
    loop {
        let mut head = [0u8; FRAME_HEAD_LEN];
        let mut got = 0;
        while got < head.len() {
            match uni.read(&mut head[got..]).await {
                Ok(Some(n)) => {
                    got += n;
                    let _ = tx.send(Reading { at: Instant::now(), bytes: n as u64, whole: false });
                }
                _ => return,
            }
        }
        let Ok(len) = envelope_len(head[..4].try_into().expect("4 bytes")) else { return };
        let mut left = (4 + len - FRAME_HEAD_LEN) as u64;
        while left > 0 {
            let room = scratch.len().min(left as usize);
            match uni.read(&mut scratch[..room]).await {
                Ok(Some(n)) => {
                    left -= n as u64;
                    let _ = tx.send(Reading { at: Instant::now(), bytes: n as u64, whole: left == 0 });
                }
                _ => return,
            }
        }
    }
}

fn client_config(cert_sha256: [u8; 32]) -> Result<quinn::ClientConfig> {
    let pin = ServerHashVerification::new([Sha256Digest::new(cert_sha256)]);
    let mut tls = build_default_tls_config(Arc::new(RootCertStore::empty()), Some(Arc::new(pin)));
    tls.alpn_protocols = vec![ALPN.to_vec()];
    Ok(quinn::ClientConfig::new(Arc::new(quinn::crypto::rustls::QuicClientConfig::try_from(tls)?)))
}

fn cert_hash(hex: &str) -> Result<[u8; 32]> {
    if hex.len() != 64 {
        bail!("--cert-sha256 is not 64 hex digits");
    }
    let bytes = (0..32).map(|i| u8::from_str_radix(&hex[2 * i..2 * i + 2], 16).ok());
    bytes.collect::<Option<Vec<u8>>>().and_then(|h| h.try_into().ok()).context("--cert-sha256 is not hex")
}
