//! Everything a session writes — frames and refusals — through one owner per transport; the
//! codestream handed to quinn whole and uncopied. `docs/adr/disk-access.md`.

use crate::transport::websocket::WsWriter;
use crate::transport::wire::{write_fod_msg, QuicStream};
#[cfg(feature = "lab-levers")]
use crate::transport::lab_levers::{LinkLevers, OpenFrames, WantRanks};
#[cfg(feature = "lab-levers")]
use anyhow::anyhow;
use anyhow::{Context, Result};
use bytes::Bytes;
use fod::FodMsg;
use frame_envelope::frame_head;
use std::time::Duration;
use tokio::sync::oneshot;
use tokio::task::JoinSet;
use tracing::{debug, warn, Level};
use wtransport::quinn;
use wtransport::stream::SendStream;
use wtransport::Connection;

pub(crate) enum Link {
    Quic {
        media: Media,
        control: ControlStream,
        connection: QuicSession,
        #[cfg(feature = "lab-levers")]
        lab: LinkLevers,
    },
    /// One ordered TCP stream carries frames and refusals alike.
    WebSocket(WsWriter),
    /// No connection: sending panics, so a test can build a session but not serve on it.
    #[cfg(test)]
    Detached,
}

/// A session's connection: a browser's WebTransport session, or the native client's raw QUIC. `docs/WIRE.md` §The raw QUIC mapping.
pub(crate) enum QuicSession {
    WebTransport(Connection),
    Raw(quinn::Connection),
}

pub(crate) enum QuicSend {
    WebTransport(SendStream),
    Raw(quinn::SendStream),
}

/// A uni stream a frame, every ask's ranked above every fill's. `docs/adr/stream-shape.md`.
#[derive(Default)]
pub(crate) struct Media {
    acks: JoinSet<()>,
    fills: u32,
    asks: u32,
    #[cfg(feature = "lab-levers")]
    open: Option<OpenFrames>,
    #[cfg(feature = "lab-levers")]
    ranks: Option<WantRanks>,
    /// Entries from here are the exact file's, asked in a band of their own. `docs/client/evidence/exact-frames-as-further-indexes.md`
    exact_from: Option<u32>,
    exacts: u32,
}

/// The opening ask is served before the client opens control, so its stream may still be coming.
pub(crate) enum ControlStream {
    Open(QuicSend),
    Coming(oneshot::Receiver<QuicSend>),
    Gone,
}

impl Link {
    pub(crate) fn quic(connection: QuicSession, control: ControlStream, exact_from: Option<u32>) -> Self {
        Self::Quic {
            media: Media { exact_from, ..Media::default() },
            control,
            connection,
            #[cfg(feature = "lab-levers")]
            lab: LinkLevers::default(),
        }
    }

    #[cfg(feature = "lab-levers")]
    pub(crate) fn with_levers(mut self, levers: LinkLevers) -> Self {
        if let Self::Quic { lab, media, .. } = &mut self {
            media.open = levers.open.clone();
            media.ranks = levers.ranks.clone();
            *lab = levers;
        }
        self
    }

    /// Lab only: the frames written and not yet acknowledged whole, when `--want-skips-open` is on.
    #[cfg(feature = "lab-levers")]
    pub(crate) fn open_frames(&self) -> Option<OpenFrames> {
        match self {
            Self::Quic { media, .. } => media.open.clone(),
            _ => None,
        }
    }

    /// Lab only: the wants' ranks, when `--rank-by-want` is on.
    #[cfg(feature = "lab-levers")]
    pub(crate) fn want_ranks(&self) -> Option<WantRanks> {
        match self {
            Self::Quic { media, .. } => media.ranks.clone(),
            _ => None,
        }
    }

    /// Lab only: how long the next frame waits under `--begin-under-cwnd`; `None` begins it now.
    #[cfg(feature = "lab-levers")]
    pub(crate) fn begin_after(&self) -> Option<std::time::Duration> {
        match self {
            // A closed connection never sends its unsent bytes: the loop goes on to read its end.
            Self::Quic { connection, lab, .. } if lab.under_cwnd && connection.quic().close_reason().is_none() => {
                let quic = connection.quic();
                let unsent = match &lab.ranks {
                    Some(ranks) => quic.unsent_stream_bytes_from(ranks.newest()),
                    None => quic.unsent_stream_bytes(),
                };
                crate::transport::lab_levers::begin_after(unsent, quic.stats().path.cwnd)
            }
            _ => None,
        }
    }

    /// `body` is the whole codestream in the reader's own buffer; quinn keeps it until the
    /// peer acknowledges it and the pool gets it back. `media/frame_pool.rs`.
    pub(crate) async fn send_frame(&mut self, idx: u32, body: Bytes, ask: bool) -> Result<()> {
        let head = Bytes::copy_from_slice(&frame_head(idx, body.len() as u32));
        match self {
            Self::Quic { media, connection, #[cfg(feature = "lab-levers")] lab, .. } => {
                if ask && tracing::enabled!(Level::DEBUG) {
                    let path = connection.quic().stats().path;
                    debug!(frame = idx, cwnd = path.cwnd, rtt_us = path.rtt.as_micros() as u64, "ask written");
                }
                #[cfg(feature = "lab-levers")]
                if tracing::enabled!(Level::DEBUG) {
                    let quic = connection.quic();
                    debug!(frame = idx, unsent = quic.unsent_stream_bytes(), cwnd = quic.stats().path.cwnd, "frame begun");
                }
                #[cfg(feature = "lab-levers")]
                if let Some((head, body, whole)) = lab.before_send(connection.quic(), &head, &body) {
                    media.send(connection, idx, head, body, whole, ask).await?;
                    connection.quic().closed().await;
                    return Err(anyhow!("the session stalled after its byte budget"));
                }
                let sent = media.send(connection, idx, head, body, true, ask).await;
                #[cfg(test)]
                written::note(connection.quic().remote_address(), idx, ask);
                sent
            }
            Self::WebSocket(ws) => ws.send_frame(head, body).await,
            #[cfg(test)]
            Self::Detached => unreachable!("a detached link has no wire to write to"),
        }
    }

    pub(crate) async fn refuse(&mut self, frame: u32, reason: String) -> Result<()> {
        warn!(frame, %reason, "frame refused");
        let msg = FodMsg::FrameError { frame_index: frame, reason };
        match self {
            Self::Quic { control, .. } => control.write(&msg).await,
            Self::WebSocket(ws) => ws.send_fod(&msg).await,
            #[cfg(test)]
            Self::Detached => Ok(()),
        }
    }

    /// However the session ended: the frames' streams get their grace, a WebSocket its close.
    pub(crate) async fn finish(&mut self) {
        match self {
            Self::Quic { media: Media { acks, .. }, .. } => {
                let _ = tokio::time::timeout(Duration::from_secs(2), async {
                    while acks.join_next().await.is_some() {}
                })
                .await;
            }
            Self::WebSocket(ws) => ws.close().await,
            #[cfg(test)]
            Self::Detached => {}
        }
    }
}

impl Media {
    /// The stream's priority; quinn moves its header, already queued at 0, to it.
    /// `docs/transport/evidence/ask-behind-fill-headers.md`.
    fn rank(&mut self, idx: u32, ask: bool) -> i32 {
        #[cfg(feature = "lab-levers")]
        if let Some(ranks) = &self.ranks {
            return ranks.begin(idx);
        }
        match (ask, self.exact_from) {
            (true, Some(n)) if idx >= n => take_exact_priority(&mut self.exacts),
            (true, _) => take_ask_priority(&mut self.asks),
            (false, Some(_)) => take_priority(&mut self.fills).saturating_sub(EXACT_BAND),
            (false, None) => take_priority(&mut self.fills),
        }
    }

    /// `whole` false is the lab stall's cut frame, whose stream must never finish.
    async fn send(&mut self, connection: &QuicSession, idx: u32, head: Bytes, body: Bytes, whole: bool, ask: bool) -> Result<()> {
        #[cfg(feature = "lab-levers")]
        if let Some(ranks) = self.ranks.clone().filter(|_| whole) {
            return self.send_ranked(connection, &ranks, idx, head, body).await;
        }
        let mut uni = connection.open_uni().await?;
        let priority = self.rank(idx, ask);
        let _ = uni.quic().set_priority(priority);
        #[cfg(feature = "lab-levers")]
        debug!(frame = idx, priority, "frame opened");
        // Beside an exact file an ask's write leaves the loop, so the next ask's stream opens while this one waits for room.
        if ask && self.exact_from.is_some() {
            self.acks.spawn(async move {
                if let Ok(None) = write_frame(uni.quic(), head, body).await {
                    let _ = uni.quic().finish();
                    let _ = uni.quic().stopped().await;
                }
            });
            while self.acks.try_join_next().is_some() {}
            return Ok(());
        }
        #[cfg(feature = "lab-levers")]
        let open = self.open.clone().inspect(|open| open.start(idx));
        #[cfg(feature = "lab-levers")]
        let rtt = connection.quic().rtt();
        // A stop on a frame's stream declines that frame alone; quinn has reset the stream. `docs/WIRE.md` §FoD messages.
        let stopped = write_frame(uni.quic(), head, body).await?;
        #[cfg(feature = "lab-levers")]
        debug!(frame = idx, "frame written");
        if let Some(code) = stopped {
            debug!(%code, "frame's stream stopped by the peer");
            #[cfg(feature = "lab-levers")]
            open.inspect(|open| open.stop(idx));
            return Ok(());
        }
        // A dropped stream is finished, so a cut one is held open instead.
        self.acks.spawn(async move {
            if whole {
                let _ = uni.quic().finish();
                #[cfg(feature = "lab-levers")]
                stamp_sent_once(idx, || uni.quic().unsent().unwrap_or(0)).await;
                #[cfg_attr(not(feature = "lab-levers"), allow(unused_variables))]
                let stopped = uni.quic().stopped().await;
                #[cfg(feature = "lab-levers")]
                stamp_acked(idx, &stopped);
                #[cfg(feature = "lab-levers")]
                open.inspect(|open| match stopped {
                    Ok(None) => open.deliver(idx, rtt),
                    _ => open.stop(idx),
                });
            } else {
                std::future::pending::<()>().await;
            }
        });
        while self.acks.try_join_next().is_some() {}
        Ok(())
    }
}

#[cfg(feature = "lab-levers")]
impl Media {
    /// Under `--rank-by-want`: the stream held by `ranks` from its write until acknowledged whole, so a later want can
    /// raise or reset it.
    async fn send_ranked(&mut self, connection: &QuicSession, ranks: &WantRanks, idx: u32, head: Bytes, body: Bytes) -> Result<()> {
        let envelope = (head.len() + body.len()) as u64;
        let quic = connection.quic();
        ranks.make_room(envelope, || quic.send_window_room());
        let mut uni = connection.open_uni().await?;
        let priority = ranks.begin(idx);
        let _ = uni.quic().set_priority(priority);
        debug!(frame = idx, priority, "frame opened");
        let open = self.open.clone().inspect(|open| open.start(idx));
        let rtt = quic.rtt();
        if let Some(code) = write_frame(uni.quic(), head, body).await? {
            debug!(%code, "frame's stream stopped by the peer");
            open.inspect(|open| open.stop(idx));
            return Ok(());
        }
        debug!(frame = idx, "frame written");
        let _ = uni.quic().finish();
        let stopped = uni.quic().stopped();
        ranks.hold(idx, uni, envelope, priority);
        let ranks = ranks.clone();
        self.acks.spawn(async move {
            stamp_sent_once(idx, || ranks.unsent(idx).unwrap_or(0)).await;
            let stopped = stopped.await;
            stamp_acked(idx, &stopped);
            // A reset stream was let go by `ranks`, which stopped it among the open frames.
            if !ranks.release(idx) {
                return;
            }
            open.inspect(|open| match stopped {
                Ok(None) => open.deliver(idx, rtt),
                _ => open.stop(idx),
            });
        });
        while self.acks.try_join_next().is_some() {}
        Ok(())
    }
}

/// Lab only: when the frame's last byte left quinn once, read each 1 ms; the jumped frame's line of time,
/// docs/design/evidence/list-small-jump.md §2.
#[cfg(feature = "lab-levers")]
async fn stamp_sent_once(idx: u32, mut unsent: impl FnMut() -> u64) {
    if !tracing::enabled!(Level::DEBUG) {
        return;
    }
    while unsent() > 0 {
        tokio::time::sleep(Duration::from_millis(1)).await;
    }
    debug!(frame = idx, "frame sent once");
}

#[cfg(feature = "lab-levers")]
fn stamp_acked<E>(idx: u32, stopped: &Result<Option<quinn::VarInt>, E>) {
    if matches!(stopped, Ok(None)) {
        debug!(frame = idx, "frame acked");
    }
}

impl QuicSession {
    pub(crate) fn quic(&self) -> &quinn::Connection {
        match self {
            Self::WebTransport(connection) => connection.quic_connection(),
            Self::Raw(connection) => connection,
        }
    }

    async fn open_uni(&self) -> Result<QuicSend> {
        Ok(match self {
            Self::WebTransport(connection) => {
                QuicSend::WebTransport(connection.open_uni().await.context("open uni")?.await.context("uni ready")?)
            }
            Self::Raw(connection) => QuicSend::Raw(connection.open_uni().await.context("open uni")?),
        })
    }
}

impl QuicStream<quinn::SendStream> for QuicSend {
    fn quic(&mut self) -> &mut quinn::SendStream {
        match self {
            Self::WebTransport(send) => send.quic_stream_mut(),
            Self::Raw(send) => send,
        }
    }
}

impl ControlStream {
    /// A refusal with no control stream to carry it is dropped once none can come.
    pub(crate) async fn write(&mut self, msg: &FodMsg) -> Result<()> {
        if let Self::Coming(coming) = self {
            *self = coming.await.map_or(Self::Gone, Self::Open);
        }
        match self {
            Self::Open(send) => write_fod_msg(send, msg).await,
            _ => Ok(()),
        }
    }
}

/// Earlier fill frames outrank later ones, so quinn sends a lost frame's retransmit before newer
/// frames' data instead of behind every stream already queued. `docs/adr/stream-shape.md`.
fn fill_priority(seq: u32) -> i32 {
    i32::try_from(seq).map_or(i32::MIN, |s| -s)
}

/// The next stream's priority, one rank below the last.
fn take_priority(seq: &mut u32) -> i32 {
    let p = fill_priority(*seq);
    *seq = seq.saturating_add(1);
    p
}

/// Above every fill's rank (≤ 0), earlier asks above later ones.
fn take_ask_priority(asks: &mut u32) -> i32 {
    let p = i32::MAX - i32::try_from(*asks).unwrap_or(i32::MAX).min(i32::MAX - 1);
    *asks = asks.saturating_add(1);
    p
}

/// The exact asks' ranks, `-1` down to `1 - EXACT_BAND`; beside an exact file the fill ranks below them.
const EXACT_BAND: i32 = 1 << 30;

/// Under quinn's default 0 and over every fill, earlier above later.
fn take_exact_priority(exacts: &mut u32) -> i32 {
    let p = -1 - i32::try_from(*exacts).unwrap_or(i32::MAX).min(EXACT_BAND - 2);
    *exacts = exacts.saturating_add(1);
    p
}

/// The peer's stop code, if it stopped this stream.
async fn write_frame(uni: &mut quinn::SendStream, head: Bytes, body: Bytes) -> Result<Option<quinn::VarInt>> {
    match uni.write_all_chunks(&mut [head, body]).await {
        Ok(_) => Ok(None),
        Err(quinn::WriteError::Stopped(code)) => Ok(Some(code)),
        Err(err) => Err(err).context("write frame"),
    }
}

/// Each frame a session has handed to QUIC, by the peer's address: what a test waits on before it lets the
/// server's datagrams through.
#[cfg(test)]
pub(crate) mod written {
    use std::collections::HashMap;
    use std::net::SocketAddr;
    use std::sync::{LazyLock, Mutex};
    use tokio::sync::mpsc::{unbounded_channel, UnboundedReceiver, UnboundedSender};

    static WATCHED: LazyLock<Mutex<HashMap<SocketAddr, UnboundedSender<(u32, bool)>>>> = LazyLock::new(Default::default);

    /// `(frame, ask)` for each frame written to a session with `peer`.
    pub(crate) fn watch(peer: SocketAddr) -> UnboundedReceiver<(u32, bool)> {
        let (tx, rx) = unbounded_channel();
        WATCHED.lock().unwrap().insert(peer, tx);
        rx
    }

    pub(super) fn note(peer: SocketAddr, frame: u32, ask: bool) {
        if let Some(tx) = WATCHED.lock().unwrap().get(&peer) {
            tx.send((frame, ask)).ok();
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A refusal in a session whose control stream never came returns once the session has
    /// closed, rather than waiting for a stream that cannot arrive.
    #[test]
    fn a_refusal_with_no_control_stream_returns_once_the_session_closes() {
        let (closed, coming) = oneshot::channel();
        let mut control = ControlStream::Coming(coming);
        drop(closed);
        let rt = tokio::runtime::Builder::new_current_thread().enable_all().build().expect("rt");
        rt.block_on(async {
            let msg = FodMsg::FrameError { frame_index: 9, reason: "out of range".into() };
            tokio::time::timeout(Duration::from_secs(2), control.write(&msg))
                .await
                .expect("the refusal waited on a control stream that can no longer come")
                .expect("refuse");
        });
        assert!(matches!(control, ControlStream::Gone), "a control stream that cannot come is still awaited");
    }

    /// Fill order is stream priority: every later fill frame ranks strictly below every earlier
    /// one, and the sequence never wraps back above an earlier frame.
    #[test]
    fn later_fill_frames_rank_strictly_below_earlier_ones() {
        let mut last = fill_priority(0);
        for seq in [1u32, 2, 1000, i32::MAX as u32, u32::MAX] {
            let p = fill_priority(seq);
            assert!(p < last, "ask {seq} ranks at {p}, not below {last}");
            last = p;
        }
    }

    /// Each fill frame's stream takes a rank below the one before it, not the same one.
    #[test]
    fn each_stream_takes_the_next_rank_down() {
        let mut seq = 0;
        let ranks: Vec<i32> = (0..3).map(|_| take_priority(&mut seq)).collect();
        assert_eq!(ranks, [0, -1, -2]);
    }

    /// Every ask ranks above every fill frame, however many of either came
    /// before, and earlier asks above later ones.
    #[test]
    fn every_ask_ranks_above_every_fill_frame() {
        let (mut seq, mut asks) = (0, 0);
        let fill: Vec<i32> = (0..3).map(|_| take_priority(&mut seq)).collect();
        let ask: Vec<i32> = (0..3).map(|_| take_ask_priority(&mut asks)).collect();
        assert!(ask.windows(2).all(|w| w[0] > w[1]), "later asks not ranked below earlier ones: {ask:?}");
        assert!(ask.iter().all(|a| fill.iter().all(|f| a > f)), "an ask ranks at or below a fill: {ask:?} {fill:?}");
        let (mut seq, mut asks) = (0, u32::MAX);
        assert!(take_ask_priority(&mut asks) > take_priority(&mut seq), "the last ask ranks at or below the first fill");
    }

    /// Beside an exact file, the ranks `Media::send` gives: exact asks under every view ask and under 0, where quinn queues
    /// a new stream's header before its rank is set, and over every fill frame; earlier exact asks above later ones.
    #[test]
    fn exact_asks_rank_under_view_asks_and_new_headers_and_over_fill_frames() {
        let mut media = Media { exact_from: Some(4), ..Media::default() };
        let fill = media.rank(0, false);
        let exact: Vec<i32> = (4..7).map(|i| media.rank(i, true)).collect();
        let ask = media.rank(1, true);
        assert!(exact.windows(2).all(|w| w[0] > w[1]), "an earlier exact ask does not outrank a later one: {exact:?}");
        assert!(exact.iter().all(|&e| e > fill && e < 0 && e < ask), "an exact ask is outside the band: {exact:?} against {fill}, {ask}");
        let mut late = Media { exact_from: Some(4), exacts: 1_000_000_000, ..Media::default() };
        assert!(late.rank(5, true) > late.rank(0, false), "a late exact ask fell to the fill's ranks");
        let mut release = Media::default();
        assert_eq!(release.rank(0, false), 0, "without an exact file the fill's ranks moved");
    }
}
