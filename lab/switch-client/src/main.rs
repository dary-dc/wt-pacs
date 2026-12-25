//! Asks a series' frames over raw QUIC and, when the network changes, reconnects or migrates; one row per event.
//! `lab/switch-client/README.md`.

#[cfg(any(target_os = "linux", target_os = "android"))]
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
    /// The OS's word (an rtnetlink message, or a `--monitor` line) after which the route to the server leaves from
    /// another address.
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
    /// Android: the netId the first socket is bound to, by `android_setsocknetwork`; else the default network's.
    #[arg(long)]
    pub network: Option<path::NetId>,
    /// Android: a network up beside the default (mobile kept up), moved to while the default has no route.
    #[arg(long)]
    pub standby: Option<path::NetId>,
    /// `sh -c CMD` for the run's length; each line it writes is the OS's word (Apple's path monitor).
    #[arg(long)]
    pub monitor: Option<String>,
    /// `sh -c CMD` for the run's length; each line it writes is a `watch` row, never acted on (the routing socket).
    #[arg(long)]
    pub watch: Option<String>,
    /// The sources to bind, in order of preference; the first one held stands in for the route's.
    #[arg(long, value_delimiter = ',')]
    pub sources: Vec<std::net::IpAddr>,
    /// `MS=CMD` or `first_byte:F=CMD`: `sh -c CMD` at MS ms on the rows' clock, or at frame F's first byte; repeatable.
    #[arg(long, value_parser = switch)]
    pub switch: Vec<Switch>,
}

#[derive(Clone, Debug, PartialEq)]
pub enum When {
    At(std::time::Duration),
    FirstByte(u32),
}

#[derive(Clone, Debug, PartialEq)]
pub struct Switch {
    pub when: When,
    pub command: String,
}

fn switch(s: &str) -> Result<Switch> {
    let (when, command) = s.split_once('=').context("WHEN=CMD")?;
    let when = match when.strip_prefix("first_byte:") {
        Some(frame) => When::FirstByte(frame.parse()?),
        None => When::At(std::time::Duration::from_millis(when.parse()?)),
    };
    Ok(Switch { when, command: command.to_string() })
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
        #[cfg(any(target_os = "linux", target_os = "android"))]
        watch_netlink(signals.clone());
        let _children = [(&args.monitor, run::Signal::Monitor as Word), (&args.watch, run::Signal::Watch)]
            .into_iter()
            .filter_map(|(command, word)| command.as_ref().map(|c| lines(c, word, signals.clone())))
            .collect::<Result<Vec<_>>>()?;
        run::run(&args, rows, watch).await
    })
}

#[cfg(any(target_os = "linux", target_os = "android"))]
fn watch_netlink(signals: tokio::sync::mpsc::UnboundedSender<run::Signal>) {
    let (seen, mut kinds) = tokio::sync::mpsc::unbounded_channel();
    match netlink::watch(seen) {
        Ok(()) => drop(tokio::spawn(async move {
            while let Some((at, kind)) = kinds.recv().await {
                let _ = signals.send(run::Signal::Netlink(at, kind));
            }
        })),
        Err(err) => eprintln!("no rtnetlink watch: {err}"),
    }
}

type Word = fn(Instant, String) -> run::Signal;

/// Each line `command` writes is sent as `word`, stamped on arrival; the child dies with the handle.
fn lines(command: &str, word: Word, signals: tokio::sync::mpsc::UnboundedSender<run::Signal>) -> Result<tokio::process::Child> {
    use tokio::io::AsyncBufReadExt;
    let mut child = tokio::process::Command::new("sh")
        .arg("-c")
        .arg(command)
        .stdin(std::process::Stdio::null())
        .stdout(std::process::Stdio::piped())
        .kill_on_drop(true)
        .spawn()
        .with_context(|| format!("sh -c {command}"))?;
    let mut lines = tokio::io::BufReader::new(child.stdout.take().context("no stdout")?).lines();
    tokio::spawn(async move {
        while let Ok(Some(line)) = lines.next_line().await {
            if signals.send(word(Instant::now(), line)).is_err() {
                break;
            }
        }
    });
    Ok(child)
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Each line the monitor's command writes arrives as one `Monitor` signal, in order.
    #[tokio::test]
    async fn each_monitor_line_is_one_signal() {
        let (signals, mut got) = tokio::sync::mpsc::unbounded_channel();
        let _child = lines("printf 'satisfied en0\\nunsatisfied\\n'", run::Signal::Monitor, signals).unwrap();
        for want in ["satisfied en0", "unsatisfied"] {
            match got.recv().await {
                Some(run::Signal::Monitor(_, line)) => assert_eq!(line, want),
                _ => panic!("no {want}"),
            }
        }
    }

    /// A switch is due at a time in ms or at a frame's first byte, and its command keeps any later `=`.
    #[test]
    fn a_switch_names_its_moment_then_its_command() {
        let at = switch("8000=svc wifi disable").unwrap();
        assert_eq!(at, Switch { when: When::At(std::time::Duration::from_secs(8)), command: "svc wifi disable".into() });
        let on = switch("first_byte:16=settings put global k=1").unwrap();
        assert_eq!(on, Switch { when: When::FirstByte(16), command: "settings put global k=1".into() });
        assert!(switch("soon=x").is_err() && switch("8000").is_err());
    }
}
