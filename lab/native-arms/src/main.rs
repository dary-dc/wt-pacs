//! One visit of the exact frames over a native client of one protocol, the browser page's visit without the browser:
//! frames 0–15 asked as a fill and, on a jump, frame 40 asked when frame 4 lands. One JSON line on stdout, epoch ms.
//! lab/htj2k-transports/README.md §Native arms
//!
//!   native-arms --arm quic|quic-stop|h3|h2|ws --url URL --cert-sha256 HEX --series DIR --kind plain|jump --limit-ms MS
//!     [--mutate digest|ask-after-fill]

mod http;
mod quic;
mod ws;

use anyhow::{bail, Context, Result};
use std::collections::{BTreeMap, BTreeSet};
use std::sync::Arc;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};
use tokio::sync::mpsc;
use wtransport::tls::client::ServerHashVerification;
use wtransport::tls::rustls;
use wtransport::tls::Sha256Digest;

const FILL_TO: u32 = 15;
const JUMP_AT: u32 = 4;
const JUMP_TO: u32 = 40;
/// The receive credit every arm grants, Chromium's QUIC defaults as `client/native` grants them. docs/native/README.md §8.6
const STREAM_WINDOW: u32 = 6 << 20;
const CONNECTION_WINDOW: u32 = 15 << 20;

pub enum Ask {
    Fill { from: u32, to: u32 },
    Frame(u32),
}

pub enum Seen {
    Spoke(String),
    Head(u32),
    /// The whole envelope, its 8-byte head included.
    Whole(u32, Vec<u8>),
}

/// One frame's envelope in `series.bin`: its first byte and its length, the head included.
pub type Ranges = Arc<Vec<(u64, u64)>>;

pub struct Dial {
    pub url: String,
    pub pin: [u8; 32],
    pub ranges: Ranges,
}

fn arg(args: &[String], key: &str) -> Option<String> {
    args.iter().position(|a| a == key).and_then(|i| args.get(i + 1)).cloned()
}

/// The server's certificate pinned by its SHA-256, as a browser's `serverCertificateHashes` and `client/native` pin it.
pub fn tls(pin: [u8; 32], alpn: &[u8]) -> rustls::ClientConfig {
    let provider = Arc::new(rustls::crypto::ring::default_provider());
    let mut config = rustls::ClientConfig::builder_with_provider(provider)
        .with_protocol_versions(&[&rustls::version::TLS13])
        .expect("TLS 1.3 with ring")
        .dangerous()
        .with_custom_certificate_verifier(Arc::new(ServerHashVerification::new([Sha256Digest::new(pin)])))
        .with_no_client_auth();
    config.alpn_protocols = vec![alpn.to_vec()];
    config
}

fn cpu_ms() -> f64 {
    let mut usage = std::mem::MaybeUninit::<libc::rusage>::zeroed();
    // SAFETY: getrusage writes a whole `rusage` into the pointer it is given, which outlives the call.
    let usage = unsafe {
        libc::getrusage(libc::RUSAGE_SELF, usage.as_mut_ptr());
        usage.assume_init()
    };
    let ms = |t: libc::timeval| t.tv_sec as f64 * 1e3 + t.tv_usec as f64 / 1e3;
    ms(usage.ru_utime) + ms(usage.ru_stime)
}

#[tokio::main]
async fn main() -> Result<()> {
    let args: Vec<String> = std::env::args().collect();
    let need = |k: &str| arg(&args, k).with_context(|| format!("{k} is required"));
    let (arm, kind, series) = (need("--arm")?, need("--kind")?, need("--series")?);
    let limit = Duration::from_millis(need("--limit-ms")?.parse()?);
    let mutate = arg(&args, "--mutate").unwrap_or_default();
    let pin = need("--cert-sha256")?;
    let pin: [u8; 32] = (0..32)
        .map(|i| u8::from_str_radix(&pin[2 * i..2 * i + 2], 16))
        .collect::<Result<Vec<u8>, _>>()?
        .try_into()
        .map_err(|_| anyhow::anyhow!("--cert-sha256 is 64 hex digits"))?;
    let index: serde_json::Value = serde_json::from_slice(&std::fs::read(format!("{series}/series.index.json"))?)?;
    let ranges: Vec<(u64, u64)> = serde_json::from_value(index["ranges"].clone())?;
    let mut expected = std::fs::read(format!("{series}/series.bin"))?;
    if mutate == "digest" {
        expected[ranges[0].0 as usize + 8] ^= 1;
    }
    let jump = match kind.as_str() {
        "plain" => false,
        "jump" => true,
        _ => bail!("--kind plain|jump"),
    };
    let dial = Dial { url: need("--url")?, pin, ranges: Arc::new(ranges) };
    let ranges = dial.ranges.clone();

    let cpu0 = cpu_ms();
    let epoch0 = SystemTime::now().duration_since(UNIX_EPOCH)?.as_secs_f64() * 1e3;
    let t0 = Instant::now();
    let at = |t: Instant| epoch0 + (t - t0).as_secs_f64() * 1e3;
    let (ask, asks) = mpsc::unbounded_channel();
    let (tell, mut seen) = mpsc::unbounded_channel();
    // Our wire's server finishes every frame it began, and its head reaches the downloader before the frame does; an HTTP
    // carrier hands a frame over only whole, so the downloader re-asks there on the asked frame's last byte.
    let on_head = matches!(arm.as_str(), "quic" | "ws");
    let running = match arm.as_str() {
        "quic" => tokio::spawn(quic::run(dial, asks, tell, false)),
        "quic-stop" => tokio::spawn(quic::run(dial, asks, tell, true)),
        "h3" => tokio::spawn(http::run_h3(dial, asks, tell)),
        "h2" => tokio::spawn(http::run_h2(dial, asks, tell)),
        "ws" => tokio::spawn(ws::run(dial, asks, tell)),
        _ => bail!("--arm quic|quic-stop|h3|h2|ws"),
    };
    ask.send(Ask::Fill { from: 0, to: FILL_TO })?;

    let owed: BTreeSet<u32> = (0..=FILL_TO).chain(jump.then_some(JUMP_TO)).collect();
    let (mut heads, mut last_byte, mut exact) = (BTreeSet::new(), BTreeMap::new(), BTreeMap::new());
    let (mut protocols, mut ask_at, mut asked, mut refilled, mut error) = (Vec::new(), None, false, false, None::<String>);
    let deadline = tokio::time::Instant::from_std(t0 + limit);
    let mut timed_out = false;
    while !owed.iter().all(|i| last_byte.contains_key(i)) {
        let event = tokio::select! {
            e = seen.recv() => e,
            _ = tokio::time::sleep_until(deadline) => { timed_out = true; break; }
        };
        let Some(event) = event else {
            error = Some(match running.await {
                Ok(Err(e)) => format!("{e:#}"),
                Ok(Ok(())) => "the arm ended with frames owed".into(),
                Err(e) => e.to_string(),
            });
            break;
        };
        match event {
            Seen::Spoke(p) => protocols.push(p),
            Seen::Head(i) => {
                heads.insert(i);
                // The downloader re-asks the fill's remainder on the asked frame's head: docs/WIRE.md §An ask during a fill.
                if i == JUMP_TO && asked && on_head && !refilled {
                    refilled = true;
                    if let Some(from) = (0..=FILL_TO).find(|f| !heads.contains(f)) {
                        ask.send(Ask::Fill { from, to: FILL_TO })?;
                    }
                }
            }
            Seen::Whole(i, bytes) => {
                let now = Instant::now();
                let (offset, length) = ranges[i as usize];
                exact.insert(i, bytes == expected[offset as usize..(offset + length) as usize]);
                last_byte.entry(i).or_insert(at(now));
                if i == JUMP_TO && asked && !on_head && !refilled {
                    refilled = true;
                    if let Some(from) = (0..=FILL_TO).find(|f| !last_byte.contains_key(f)) {
                        ask.send(Ask::Fill { from, to: FILL_TO })?;
                    }
                }
                if jump && ask_at.is_none() && i == JUMP_AT {
                    ask_at = Some(at(now));
                }
                // The mutant holds the ask until the fill is whole, as check 4 must catch: native-transport-arms.md §8.
                let held = mutate == "ask-after-fill" && !(0..=FILL_TO).all(|f| last_byte.contains_key(&f));
                if ask_at.is_some() && !asked && !held {
                    asked = true;
                    ask.send(Ask::Frame(JUMP_TO))?;
                }
            }
        }
    }
    let end = at(Instant::now());
    let row = serde_json::json!({
        "dial": epoch0, "askAt": ask_at, "end": end, "timedOut": timed_out, "lastByte": last_byte,
        "failures": [], "error": error, "exact": exact, "protocols": protocols, "cpuMs": cpu_ms() - cpu0,
    });
    println!("{row}");
    // The connection stays open until stdin closes, so the driver reads the server's sockets as a browser's visit leaves them.
    let _ = tokio::io::copy(&mut tokio::io::stdin(), &mut tokio::io::sink()).await;
    std::process::exit(0);
}
