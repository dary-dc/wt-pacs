//! Asks a series' frames over raw QUIC and, when the network changes, reconnects or migrates; one row per event.
//! `lab/switch-client/README.md`.

mod netlink;
mod path;
mod rows;
mod run;
mod wire;

use anyhow::{bail, Context, Result};
use clap::{Parser, ValueEnum};
use std::time::Instant;

#[derive(Clone, Copy, PartialEq, Debug, ValueEnum)]
pub enum Mode {
    /// A new connection from a new socket; while the old address stays, the old one first finishes what it owes.
    Reconnect,
    /// The same connection moved to a new socket (`Endpoint::rebind_abstract`).
    Migrate,
    /// Nothing done on a change: one connection on an unbound socket, which the OS routes per datagram.
    None,
}

#[derive(Clone, Copy, PartialEq, Debug, ValueEnum)]
pub enum Trigger {
    /// The OS's word: an rtnetlink message after which the route to the server leaves from another address.
    Os,
    /// `--silence-ms` with frames owed and no media byte since the oldest owed ask, a closed connection, or a
    /// failed send or write.
    Stall,
}

#[derive(Clone, Copy, PartialEq, Debug, ValueEnum)]
pub enum Ask {
    /// One `request_frame` every `--pace-ms`, each frame of `--frames` once, in order.
    Pace,
    /// One `stream_frames` of `--frames`.
    Fill,
}

#[derive(Parser, Debug)]
#[command(name = "switch-client")]
pub struct Args {
    /// `https://host:port/`, the server's `wt_url=`; the server runs with `--raw-quic`.
    #[arg(long)]
    pub url: String,
    /// The server's `cert_sha256=`.
    #[arg(long)]
    pub cert_sha256: String,
    #[arg(long, value_enum)]
    pub mode: Mode,
    #[arg(long, value_enum, default_value = "os")]
    pub trigger: Trigger,
    #[arg(long, default_value_t = 300)]
    pub silence_ms: u64,
    /// Reconnect only: send the first ask in 0-RTT when the session ticket allows it.
    #[arg(long)]
    pub zero_rtt: bool,
    #[arg(long, value_enum, default_value = "pace")]
    pub ask: Ask,
    #[arg(long, default_value_t = 100)]
    pub pace_ms: u64,
    /// `A-B`, both included.
    #[arg(long, value_parser = frames)]
    pub frames: (u32, u32),
    /// The rows' file; standard output when absent.
    #[arg(long)]
    pub rows: Option<std::path::PathBuf>,
    #[arg(long, default_value_t = 120)]
    pub timeout_s: u64,
}

fn frames(s: &str) -> Result<(u32, u32)> {
    let (a, b) = s.split_once('-').context("A-B")?;
    let (a, b) = (a.parse()?, b.parse()?);
    if a > b {
        bail!("{a} is after {b}");
    }
    Ok((a, b))
}

fn main() -> Result<()> {
    let args = Args::parse();
    if args.zero_rtt && args.mode != Mode::Reconnect {
        bail!("--zero-rtt is for --mode reconnect");
    }
    let start = Instant::now();
    let out: Box<dyn std::io::Write + Send> = match &args.rows {
        Some(p) => Box::new(std::fs::File::create(p).with_context(|| p.display().to_string())?),
        None => Box::new(std::io::stdout()),
    };
    let rows = rows::Rows::new(start, out);
    let (signals, watch) = tokio::sync::mpsc::unbounded_channel();
    let runtime = tokio::runtime::Runtime::new()?;
    runtime.block_on(async {
        let _ = wtransport::tls::rustls::crypto::ring::default_provider().install_default();
        let netlink = signals.clone();
        let (seen, mut kinds) = tokio::sync::mpsc::unbounded_channel();
        match netlink::watch(seen) {
            Ok(()) => drop(tokio::spawn(async move {
                while let Some((at, kind)) = kinds.recv().await {
                    let _ = netlink.send(run::Signal::Netlink(at, kind));
                }
            })),
            Err(err) => eprintln!("no rtnetlink watch: {err}"),
        }
        run::run(&args, rows, watch).await
    })
}
