//! What one frame costs when it is the first thing a session asks for, in four session states
//! and under two levers. The page-open runs say it is slow start and not the link — `lab/page-open/README.md`
//! counts the same thing for a page. `docs/transport/transport-conclusions.md` holds the verdict.
//!
//! Run it through `lab/scripts/link_impair.py`, which the `lossy` and `rebound` states drive
//! over its control port. On loopback every state reads the same and decides nothing.
//!
//! usage: first_ask --url https://127.0.0.1:5555/ --state filled --target 9 --rounds 5
use anyhow::{bail, Context, Result};
use clap::{Parser, ValueEnum};
use fod::{encode_fod_msg, FodMsg};
use std::net::{Ipv4Addr, SocketAddr, UdpSocket};
use rustls::RootCertStore;
use std::sync::Arc;
use std::time::{Duration, Instant};
use window_harness::frames::Frames;
use wtransport::config::QuicTransportConfig;
use wtransport::quinn::VarInt;
use wtransport::tls::client::{build_default_tls_config, NoServerVerification};
use wtransport::{ClientConfig, Endpoint};

#[derive(Clone, Copy, PartialEq, Eq, ValueEnum)]
enum State {
    /// A session that has sent nothing: the controller is at its initial window.
    Fresh,
    /// A fill first, so the ask inherits a window the fill grew.
    Filled,
    /// A fill through a blackout, so the ask inherits a window the loss collapsed.
    Lossy,
    /// A fill, then the relay changes its source port: a new path resets the controller.
    Rebound,
    /// The warm-up rides in the session URL instead, so the bytes the viewer needs anyway are
    /// already moving when the control stream opens. Needs the server's `--opening-ask` (on by default).
    OpenPush,
}

#[derive(Parser)]
struct Args {
    #[arg(long, default_value = "https://127.0.0.1:5555/")]
    url: String,
    #[arg(long, value_enum, default_value_t = State::Fresh)]
    state: State,
    /// Frames the fill takes before the ask. Ignored by `fresh`.
    #[arg(long, default_value_t = 8)]
    warm: u32,
    /// The frame to ask for. Must be one the warm-up did not already deliver.
    #[arg(long, default_value_t = 9)]
    target: u32,
    /// The relay's control port. `lossy` and `rebound` need it.
    #[arg(long, default_value_t = 5556)]
    control_port: u16,
    /// Blackout length for `lossy`, in ms.
    #[arg(long, default_value_t = 300)]
    blackout_ms: u64,
    /// Fill frames delivered before the blackout fires. `--warm` fires it at the ask.
    #[arg(long, default_value_t = 0)]
    blackout_after: u32,
    /// A second blackout this long after the first, whatever the fill is doing by then. 0: one
    /// blackout only. S33: the first one's round-trip sample is what makes the second expensive.
    #[arg(long, default_value_t = 0)]
    blackout_again_after_ms: u64,
    /// Silence between the warm-up and the ask: the on-demand regime, which the window must survive.
    #[arg(long, default_value_t = 0)]
    idle_ms: u64,
    /// One datagram this long before the ask, after the silence: the page's wake on the first touch.
    #[arg(long)]
    wake_lead_ms: Option<u64>,
    /// Ask `target + 1` the moment the ask lands: what the ask's round-trip sample does to the next.
    #[arg(long)]
    next_ask: bool,
    /// Asks in all, one at a time from `target` up: the rest after the first are the steady asks.
    #[arg(long, default_value_t = 1)]
    asks: u32,
    #[arg(long, default_value_t = 5)]
    rounds: u32,
    #[arg(long, default_value_t = 30_000)]
    timeout_ms: u64,
    /// The client's credit per stream, in bytes; unset, quinn's 1.25 MB. A shared stream's fill
    /// has no more than this in flight, whatever the controller would send.
    #[arg(long)]
    stream_recv_window: Option<u64>,
    /// The packed frames' source directory: every frame delivered must equal its `NNN.htj2k`.
    #[arg(long)]
    expect_dir: Option<std::path::PathBuf>,
}

/// The next frame, checked against its source file when `--expect-dir` is set.
async fn take(frames: &mut Frames, args: &Args) -> Result<(u32, usize)> {
    let (index, body) = frames.next_body(args.timeout_ms).await?;
    if let Some(dir) = &args.expect_dir {
        let want = std::fs::read(dir.join(format!("{index:03}.htj2k"))).context("source frame")?;
        if body != want {
            bail!("frame {index} is not its source: {} bytes against {}", body.len(), want.len());
        }
    }
    Ok((index, body.len()))
}

fn poke(port: u16, cmd: &str) -> Result<()> {
    UdpSocket::bind("127.0.0.1:0")
        .context("control socket")?
        .send_to(cmd.as_bytes(), ("127.0.0.1", port))
        .context("poke the relay")?;
    Ok(())
}

/// Fires the blackout at the point in the fill `--blackout-after` names, and schedules the
/// repeat `--blackout-again-after-ms` asks for.
fn blackout_at(args: &Args, frames_done: u32) -> Result<()> {
    if args.state != State::Lossy || frames_done != args.blackout_after {
        return Ok(());
    }
    let blackout = format!("blackout {}", args.blackout_ms);
    poke(args.control_port, &blackout)?;
    if args.blackout_again_after_ms > 0 {
        let (port, after) = (args.control_port, args.blackout_again_after_ms);
        tokio::spawn(async move {
            tokio::time::sleep(Duration::from_millis(after)).await;
            let _ = poke(port, &blackout);
        });
    }
    Ok(())
}

/// Asks for `frame` and times it to its last byte, in ms.
async fn ask(
    control: &mut wtransport::SendStream,
    frames: &mut Frames,
    frame: u32,
    args: &Args,
) -> Result<(f64, usize)> {
    let asked = Instant::now();
    control
        .write_all(&encode_fod_msg(&FodMsg::RequestFrame { frame })?)
        .await
        .context("request_frame")?;
    let (index, bytes) = take(frames, args).await.context("the ask")?;
    if index != frame {
        bail!("asked for {frame} and got {index}");
    }
    Ok((asked.elapsed().as_secs_f64() * 1000.0, bytes))
}

/// (the ask, the warm-up that preceded it, the frame's size, the next ask or NaN, the steady asks,
/// the connect's start to the ask's last byte)
async fn one_round(args: &Args) -> Result<(f64, f64, usize, f64, Vec<f64>, f64)> {
    let v4 = SocketAddr::new(Ipv4Addr::UNSPECIFIED.into(), 0);
    let builder = ClientConfig::builder().with_bind_address(v4);
    let config = match args.stream_recv_window {
        None => builder.with_no_cert_validation().build(),
        Some(bytes) => {
            let tls = build_default_tls_config(
                Arc::new(RootCertStore::empty()),
                Some(Arc::new(NoServerVerification::new())),
            );
            let mut transport = QuicTransportConfig::default();
            transport.stream_receive_window(VarInt::from_u64(bytes).context("--stream-recv-window")?);
            builder.with_custom_tls_and_transport(tls, transport).build()
        }
    };
    let endpoint = Endpoint::client(config).context("wtransport client")?;
    let url = match args.state {
        State::OpenPush => format!("{}?ask=fill:0-{}", args.url, args.warm - 1),
        _ => args.url.clone(),
    };
    let opened = Instant::now();
    let connection = endpoint.connect(&url).await.context("connect")?;
    let mut frames = Frames { connection: connection.clone(), current: None };
    let (mut control, _recv) =
        connection.open_bi().await.context("open bi")?.await.context("bi ready")?;

    if args.state != State::Fresh && args.target < args.warm {
        bail!("--target {} is inside the warm-up 0..={}", args.target, args.warm - 1);
    }
    let mut fill_ms = f64::NAN;
    let filling = Instant::now();
    if args.state == State::OpenPush {
        for _ in 0..args.warm {
            take(&mut frames, args).await.context("pushed frame")?;
        }
    } else if args.state != State::Fresh {
        control
            // `from..=to` is inclusive, so this is exactly `warm` frames and the ask is the next one.
            .write_all(&encode_fod_msg(&FodMsg::StreamFrames {
                from: Some(0),
                to: Some(args.warm - 1),
            })?)
            .await
            .context("stream_frames")?;
        blackout_at(args, 0)?;
        for i in 0..args.warm {
            take(&mut frames, args).await.context("warm frame")?;
            blackout_at(args, i + 1)?;
        }
        fill_ms = filling.elapsed().as_secs_f64() * 1000.0;
        if args.state == State::Rebound {
            poke(args.control_port, "rebind")?;
            // The rebind is only a new path once a packet has travelled over it.
            tokio::time::sleep(Duration::from_millis(50)).await;
        }
    }

    if args.idle_ms > 0 {
        tokio::time::sleep(Duration::from_millis(args.idle_ms)).await;
    }
    if let Some(lead) = args.wake_lead_ms {
        connection.send_datagram(b"wake").context("wake datagram")?;
        tokio::time::sleep(Duration::from_millis(lead)).await;
    }

    let (ms, bytes) = ask(&mut control, &mut frames, args.target, args).await?;
    let session_ms = opened.elapsed().as_secs_f64() * 1000.0;
    let next = if args.next_ask {
        ask(&mut control, &mut frames, args.target + 1, args).await?.0
    } else {
        f64::NAN
    };
    let mut steady = Vec::new();
    for frame in args.target + 1..args.target + args.asks {
        steady.push(ask(&mut control, &mut frames, frame, args).await?.0);
    }
    connection.close(0u32.into(), b"done");
    // The close ends the session, and the end is what prints the server's `session path` line.
    endpoint.wait_idle().await;
    Ok((ms, fill_ms, bytes, next, steady, session_ms))
}

#[tokio::main]
async fn main() -> Result<()> {
    let args = Args::parse();
    rustls::crypto::ring::default_provider()
        .install_default()
        .map_err(|_| anyhow::anyhow!("rustls ring provider already installed"))?;

    let mut ms = Vec::new();
    let mut fills = Vec::new();
    let mut nexts = Vec::new();
    let mut steady = Vec::new();
    let mut sessions = Vec::new();
    let mut bytes = 0;
    for _ in 0..args.rounds {
        let (v, f, b, n, s, open) = one_round(&args).await?;
        steady.extend(s);
        sessions.push(open);
        ms.push(v);
        if !n.is_nan() {
            nexts.push(n);
        }
        if !f.is_nan() {
            fills.push(f);
        }
        bytes = b;
    }
    println!(
        "state={} bytes={} rounds={} ask_to_last_byte_ms median={:.1} min={:.1} max={:.1} \
         fill_ms median={:.1} next_ask_ms median={:.1} session_ms median={:.1}",
        state_name(args.state),
        bytes,
        ms.len(),
        median(&mut ms),
        ms[0],
        ms[ms.len() - 1],
        if fills.is_empty() { f64::NAN } else { median(&mut fills) },
        if nexts.is_empty() { f64::NAN } else { median(&mut nexts) },
        median(&mut sessions),
    );
    if !steady.is_empty() {
        steady.sort_by(|a, b| a.partial_cmp(b).expect("no NaN"));
        let rank = |q: f64| steady[((q * steady.len() as f64).ceil() as usize).max(1) - 1];
        println!("steady_ask_ms n={} p50={:.1} p99={:.1}", steady.len(), rank(0.5), rank(0.99));
    }
    Ok(())
}

fn median(v: &mut [f64]) -> f64 {
    v.sort_by(|a, b| a.partial_cmp(b).expect("no NaN"));
    v[v.len() / 2]
}

fn state_name(s: State) -> &'static str {
    match s {
        State::Fresh => "fresh",
        State::Filled => "filled",
        State::Lossy => "lossy",
        State::Rebound => "rebound",
        State::OpenPush => "open-push",
    }
}
