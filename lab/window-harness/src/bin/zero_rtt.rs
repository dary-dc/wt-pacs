//! Round trips to one frame's first and last byte over `wt-pacs/1`: for a reader new to the server, one that
//! dialled it before and kept its ticket and address tokens, and that reader on a crowded server. Counted, not
//! timed: run it behind `lab/scripts/zero_rtt_cells.sh`'s relay. `docs/transport/evidence/zero-rtt-server-cost.md`.
//!
//! usage: zero_rtt --url https://127.0.0.1:5555/ --cert-sha256 HEX --rtt-ms 100 --frame 0 --cell new|used|crowded
use anyhow::{bail, Context, Result};
use clap::{Parser, ValueEnum};
use fod::{encode_fod_msg, FodMsg};
use native_client::transport::{cert_hash, ALPN};
use std::net::SocketAddr;
use std::sync::Arc;
use std::time::{Duration, Instant};
use wtransport::quinn;
use wtransport::tls::client::{build_default_tls_config, ServerHashVerification};
use wtransport::tls::{rustls::RootCertStore, Sha256Digest};

#[derive(Clone, Copy, PartialEq, ValueEnum)]
enum Cell {
    New,
    Used,
    Crowded,
}

#[derive(Parser)]
struct Args {
    #[arg(long)]
    url: String,
    #[arg(long)]
    cert_sha256: String,
    #[arg(long)]
    rtt_ms: f64,
    #[arg(long, default_value_t = 0)]
    frame: u32,
    #[arg(long, value_enum)]
    cell: Cell,
    /// Sessions held from this address before the counted dial: half the server's per-address bound crowds it.
    #[arg(long, default_value_t = 8)]
    crowd: usize,
}

/// One reader: its ticket store and token store live in this config, kept across its dials.
fn reader(hash: [u8; 32]) -> Result<quinn::ClientConfig> {
    let pin = ServerHashVerification::new([Sha256Digest::new(hash)]);
    let mut tls = build_default_tls_config(Arc::new(RootCertStore::empty()), Some(Arc::new(pin)));
    tls.alpn_protocols = vec![ALPN.to_vec()];
    tls.enable_early_data = true;
    Ok(quinn::ClientConfig::new(Arc::new(quinn::crypto::rustls::QuicClientConfig::try_from(tls)?)))
}

#[tokio::main]
async fn main() -> Result<()> {
    let args = Args::parse();
    let hash = cert_hash(&args.cert_sha256)?;
    let authority = args.url.strip_prefix("https://").context("the URL is not https://")?.trim_end_matches('/');
    let at: SocketAddr = tokio::net::lookup_host(authority).await?.next().context("no address for the URL")?;
    let endpoint = quinn::Endpoint::client("0.0.0.0:0".parse()?)?;
    let config = reader(hash)?;

    if args.cell != Cell::New {
        let before = endpoint.connect_with(config.clone(), at, "localhost")?.await.context("the first dial")?;
        let (mut control, _recv) = before.open_bi().await?;
        control.write_all(&encode_fod_msg(&FodMsg::RequestFrame { frame: args.frame })?).await?;
        read_frame(&before).await?;
        before.close(0u32.into(), b"");
    }
    let mut crowd = Vec::new();
    let others = quinn::Endpoint::client("0.0.0.0:0".parse()?)?;
    if args.cell == Cell::Crowded {
        for _ in 0..args.crowd {
            crowd.push(others.connect_with(reader(hash)?, at, "localhost")?.await.context("a crowding dial")?);
        }
    }

    let t0 = Instant::now();
    let connecting = endpoint.connect_with(config, at, "localhost")?;
    let (connection, accepted) = match connecting.into_0rtt() {
        Ok((connection, accepted)) => (connection, Some(accepted)),
        Err(connecting) => (connecting.await.context("handshake")?, None),
    };
    let early_sent = accepted.is_some();
    let ask = encode_fod_msg(&FodMsg::RequestFrame { frame: args.frame })?;
    let (mut control, _recv) = connection.open_bi().await?;
    control.write_all(&ask).await?;
    let early_accepted = match accepted {
        Some(accepted) => Some(accepted.await),
        None => None,
    };
    let _control = if early_accepted == Some(false) {
        let (mut control, recv) = connection.open_bi().await?;
        control.write_all(&ask).await?;
        Some((control, recv))
    } else {
        None
    };
    let (len, first, last) = read_frame(&connection).await?;
    connection.close(0u32.into(), b"done");
    let ms = |at: Instant| (at - t0).as_secs_f64() * 1e3;
    println!(
        "{}",
        serde_json::json!({
            "cell": args.cell.to_possible_value().unwrap().get_name(),
            "frame": args.frame,
            "frame_bytes": len,
            "early_sent": early_sent,
            "early_accepted": early_accepted,
            "rtt_ms": args.rtt_ms,
            "first_ms": ms(first),
            "last_ms": ms(last),
            "first_rt": ms(first) / args.rtt_ms,
            "last_rt": ms(last) / args.rtt_ms,
        })
    );
    for held in &crowd {
        held.close(0u32.into(), b"done");
    }
    for idle in [endpoint, others] {
        tokio::time::timeout(Duration::from_secs(2), idle.wait_idle()).await.ok();
    }
    Ok(())
}

/// The first frame's envelope length, when its first byte was read and when its last was.
async fn read_frame(connection: &quinn::Connection) -> Result<(usize, Instant, Instant)> {
    let mut uni = tokio::time::timeout(Duration::from_secs(20), connection.accept_uni()).await.context("no frame in 20 s")??;
    let mut head = [0u8; 4];
    uni.read_exact(&mut head[..1]).await?;
    let first = Instant::now();
    uni.read_exact(&mut head[1..]).await?;
    let len = u32::from_be_bytes(head) as usize;
    if len > frame_envelope::MAX_FRAME_LEN {
        bail!("invalid frame length {len}");
    }
    let mut body = vec![0u8; len];
    uni.read_exact(&mut body).await?;
    Ok((len, first, Instant::now()))
}
