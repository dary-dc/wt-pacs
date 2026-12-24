//! `--mode native`: the reader's asks through the native client's plain reconnect (`native_client::redial`), written
//! as the same rows as the other modes.

use crate::reader::Reader;
use crate::rows::{Frames, Rows};
use crate::run::{fire, Signal};
use crate::{Args, Ask, Trigger, When};
use anyhow::{bail, Context, Result};
use frame_envelope::FRAME_HEAD_LEN;
use native_client::path::route;
use native_client::redial::{Outcome, Redial};
use native_client::transport::{cert_hash, Event, OnRead, Read, Windows};
use std::collections::HashMap;
use std::os::unix::fs::FileExt;
use std::sync::Arc;
use std::time::{Duration, Instant};
use tokio::sync::mpsc::{unbounded_channel, UnboundedReceiver};

pub async fn run(args: &Args, mut rows: Rows, mut signals: UnboundedReceiver<Signal>) -> Result<()> {
    let (reads, mut read) = unbounded_channel::<Read>();
    let on_read: OnRead = Arc::new(move |r| {
        let _ = reads.send(r);
    });
    let hash = cert_hash(&args.cert_sha256)?;
    let redial = Redial::new(&args.url, hash, &Windows::default(), args.network, Some(on_read)).await?;
    let mut redial = redial.silence(Duration::from_millis(args.silence_ms));
    let bundle = args.bundle.as_ref().map(|p| Bundle::open(p)).transpose()?;
    let mut reader = Reader::new(Instant::now(), Duration::from_millis(args.pace_ms), args.ahead, args.frames);
    let mut frames = Frames::default();
    let mut in_flight: HashMap<u32, u64> = HashMap::new();
    let mut halves = std::collections::HashSet::new();
    let mut switches = args.switch.clone();
    let (exited, mut exits) = unbounded_channel();
    let (first, last) = args.frames;
    if args.ask == Ask::Fill {
        rows.row(Instant::now(), "fill", Some(first), None, "conn=0");
        redial.fill(first, last);
    }
    let mut tick = tokio::time::interval(Duration::from_millis(10));
    let deadline = tokio::time::sleep(Duration::from_secs(args.timeout_s));
    tokio::pin!(deadline);
    let (mut conn, mut src) = (0, redial.path());
    loop {
        tokio::select! {
            outcome = redial.next() => match outcome {
                Outcome::Dial { conn: c, path, why } => {
                    if c > 0 {
                        let mut owed: Vec<String> = in_flight.iter().map(|(f, b)| format!("{f}:{b}")).collect();
                        owed.sort();
                        rows.row(Instant::now(), "change", None, None, &format!("{why} src={src}->{path}"));
                        rows.row(Instant::now(), "in_flight", None, None, &owed.join(","));
                        in_flight.clear();
                    }
                    (conn, src) = (c, path);
                    rows.row(Instant::now(), "dial", None, None, &format!("conn={c} socket={c} src={path}"));
                }
                Outcome::Up { conn } => rows.row(Instant::now(), "handshake", None, None, &format!("conn={conn} 1rtt")),
                Outcome::Event(Event::Frame { index, body, at }) => {
                    in_flight.remove(&index);
                    let bytes = (FRAME_HEAD_LEN + body.len()) as u64;
                    let again = frames.whole(index, bytes);
                    let exact = bundle.as_ref().map_or("unchecked", |b| if b.is(index, &body) { "true" } else { "false" });
                    rows.row(at, if again { "again" } else { "last_byte" }, Some(index), Some(bytes), &format!("conn={conn} exact={exact}"));
                    if let Some((from, to)) = args.jump.filter(|(from, _)| *from == index && !again) {
                        rows.row(at, "jump", Some(to), None, &format!("from={from}"));
                        reader.jump(at, to);
                    }
                }
                Outcome::Event(Event::Refused { frame, reason }) => rows.row(Instant::now(), "refused", Some(frame), None, &reason),
                Outcome::DialFailed { conn, error } => rows.row(Instant::now(), "error", None, None, &format!("conn={conn} dial: {error}")),
                Outcome::GaveUp(frames) => rows.row(Instant::now(), "gave_up", None, None, &format!("{frames:?}")),
            },
            Some(r) = read.recv() => {
                if !frames.has(r.frame) {
                    in_flight.insert(r.frame, r.read - FRAME_HEAD_LEN as u64);
                    if r.read == FRAME_HEAD_LEN as u64 {
                        rows.row(r.at, "first_byte", Some(r.frame), None, "");
                        fire(&mut switches, &mut rows, &exited, |when| *when == When::FirstByte(r.frame));
                    }
                    if 2 * r.read >= r.len && halves.insert(r.frame) {
                        rows.row(r.at, "half", Some(r.frame), Some(r.read), "");
                        fire(&mut switches, &mut rows, &exited, |when| *when == When::Half(r.frame));
                    }
                }
            }
            Some(signal) = signals.recv() => match signal {
                Signal::Netlink(at, kind) => {
                    rows.row(at, "netlink", None, None, kind);
                    if args.trigger == Trigger::Os {
                        if let Ok(next) = route(redial.server(), None) {
                            redial.moved(next);
                        }
                    }
                }
                #[cfg(test)]
                Signal::Force(_) | Signal::Appears(_) => redial.redial("forced"),
                #[cfg(test)]
                Signal::Socket(_) => {}
            },
            _ = sleep_until(reader.next_ask()), if args.ask == Ask::Pace => {
                for frame in reader.take(Instant::now()) {
                    rows.row(reader.due(frame), "due", Some(frame), None, "");
                    rows.row(Instant::now(), "ask", Some(frame), None, &format!("conn={conn}"));
                    redial.ask(frame);
                }
            }
            Some((at, note)) = exits.recv() => rows.row(at, "switch_exit", None, None, &note),
            _ = tick.tick() => {
                let since = rows.start.elapsed();
                fire(&mut switches, &mut rows, &exited, |when| matches!(when, When::At(at) if *at <= since));
            }
            _ = &mut deadline => {
                rows.row(Instant::now(), "end", None, None, &format!("timeout twice={}", frames.twice));
                bail!("timed out after {} s", args.timeout_s);
            }
        }
        let all_asked = args.ask == Ask::Fill || reader.done();
        if all_asked && !redial.owed() {
            rows.row(Instant::now(), "end", None, None, &format!("done twice={} conns={}", frames.twice, conn + 1));
            return Ok(());
        }
    }
}

/// The series bundle the server serves, to compare each frame with.
struct Bundle {
    file: std::fs::File,
    index: Vec<(u64, u32)>,
}

impl Bundle {
    fn open(path: &std::path::Path) -> Result<Self> {
        let file = std::fs::File::open(path).with_context(|| path.display().to_string())?;
        let index = series_bundle::read_layout(&file)?.index;
        Ok(Self { file, index })
    }

    fn is(&self, frame: u32, body: &[u8]) -> bool {
        let Some(&(offset, len)) = self.index.get(frame as usize) else { return false };
        let mut want = vec![0; len as usize];
        len as usize == body.len() && self.file.read_exact_at(&mut want, offset).is_ok() && want == body
    }
}

async fn sleep_until(at: Option<Instant>) {
    match at {
        Some(at) => tokio::time::sleep_until(at.into()).await,
        None => std::future::pending().await,
    }
}
