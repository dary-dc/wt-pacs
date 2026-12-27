//! Everything a session writes — frames and refusals — through one owner per transport; the
//! codestream handed to quinn whole and uncopied. `docs/adr/disk-access.md`.

use crate::transport::open_frames::OpenFrames;
use crate::transport::websocket::WsWriter;
use crate::transport::wire::{write_fod_msg, QuicStream};
#[cfg(feature = "lab-levers")]
use crate::transport::lab_levers::LinkLevers;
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

/// What a frame is served as, which sets its stream's rank. `docs/adr/stream-shape.md`, `docs/WIRE.md` §The list
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Served {
    Fill,
    Ask,
    /// The session's `want`th list (from 1), at `place` in its order.
    Walk { want: u32, place: u32 },
}

/// A uni stream a frame, every ask's ranked above every list's, every list's above every fill's. `docs/adr/stream-shape.md`.
#[derive(Default)]
pub(crate) struct Media {
    acks: JoinSet<()>,
    fills: u32,
    asks: u32,
    /// Entries from here are the exact file's, asked in a band of their own. `docs/client/evidence/exact-frames-as-further-indexes.md`
    exact_from: Option<u32>,
    exacts: u32,
    open: OpenFrames,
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
        if let Self::Quic { lab, .. } = &mut self {
            *lab = levers;
        }
        self
    }

    /// The frames written and not yet acknowledged whole; a WebSocket's are never open.
    pub(crate) fn open_frames(&self) -> OpenFrames {
        match self {
            Self::Quic { media, .. } => media.open.clone(),
            _ => OpenFrames::default(),
        }
    }

    /// How long before the next frame may be begun under the list's bound, `None` now; a WebSocket has no reading of
    /// its unsent bytes, so it is never held. `docs/WIRE.md` §The list
    pub(crate) fn begin_after(&self) -> Option<Duration> {
        match self {
            // A closed connection never sends its unsent bytes: the loop goes on to read its end.
            Self::Quic { connection, .. } if connection.quic().close_reason().is_none() => {
                let quic = connection.quic();
                begin_after(quic.unsent_stream_bytes(), quic.stats().path.cwnd)
            }
            _ => None,
        }
    }

    /// `body` is the whole codestream in the reader's own buffer; quinn keeps it until the
    /// peer acknowledges it and the pool gets it back. `media/frame_pool.rs`.
    pub(crate) async fn send_frame(&mut self, idx: u32, body: Bytes, served: Served) -> Result<()> {
        let ask = served == Served::Ask;
        let head = Bytes::copy_from_slice(&frame_head(idx, body.len() as u32));
        match self {
            Self::Quic { media, connection, #[cfg(feature = "lab-levers")] lab, .. } => {
                if ask && tracing::enabled!(Level::DEBUG) {
                    let path = connection.quic().stats().path;
                    debug!(frame = idx, cwnd = path.cwnd, rtt_us = path.rtt.as_micros() as u64, "ask written");
                }
                #[cfg(feature = "lab-levers")]
                lab.before_send(connection.quic());
                let sent = media.send(connection, idx, head, body, served).await;
                #[cfg(test)]
                written::note(connection.quic().remote_address(), idx, served != Served::Fill);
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
    fn rank(&mut self, idx: u32, served: Served) -> i32 {
        match (served, self.exact_from) {
            (Served::Ask, Some(n)) if idx >= n => take_exact_priority(&mut self.exacts),
            (Served::Ask, _) => take_ask_priority(&mut self.asks),
            (Served::Walk { want, place }, _) => walk_priority(want, place),
            (Served::Fill, Some(_)) => take_priority(&mut self.fills).saturating_sub(EXACT_BAND),
            (Served::Fill, None) => take_priority(&mut self.fills),
        }
    }

    async fn send(&mut self, connection: &QuicSession, idx: u32, head: Bytes, body: Bytes, served: Served) -> Result<()> {
        let ask = served == Served::Ask;
        let mut uni = connection.open_uni().await?;
        let priority = self.rank(idx, served);
        let _ = uni.quic().set_priority(priority);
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
        // A stop on a frame's stream declines that frame alone; quinn has reset the stream. `docs/WIRE.md` §FoD messages.
        self.open.start(idx);
        let open = self.open.clone();
        let rtt = connection.quic().rtt();
        let stopped = write_frame(uni.quic(), head, body).await?;
        if let Some(code) = stopped {
            debug!(%code, "frame's stream stopped by the peer");
            open.stop(idx);
            return Ok(());
        }
        self.acks.spawn(async move {
            let _ = uni.quic().finish();
            match uni.quic().stopped().await {
                Ok(None) => open.deliver(idx, rtt),
                _ => open.stop(idx),
            }
        });
        while self.acks.try_join_next().is_some() {}
        Ok(())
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

/// Ranks a list's band holds: its frames from this place on share its lowest.
const WALK_BAND: u32 = 1024;

/// Over every fill (> 0) and under every ask: a band per list, each above every earlier list's, the frame's place in
/// its list's order inside it. Lists from the 2^20th share the top band, 2^30, far under the asks'. `docs/WIRE.md` §The list
fn walk_priority(want: u32, place: u32) -> i32 {
    let top = want.clamp(1, 1 << 20) * WALK_BAND;
    (top - place.min(WALK_BAND - 1)) as i32
}

/// The exact asks' ranks, `-1` down to `1 - EXACT_BAND`; beside an exact file the fill ranks below them.
const EXACT_BAND: i32 = 1 << 30;

/// Under quinn's default 0 and over every fill, earlier above later.
fn take_exact_priority(exacts: &mut u32) -> i32 {
    let p = -1 - i32::try_from(*exacts).unwrap_or(i32::MAX).min(EXACT_BAND - 2);
    *exacts = exacts.saturating_add(1);
    p
}

/// `None` begins the next frame now; else 1 ms, after which the bound is read again: a wait timed from a cwnd read once
/// overslept when cwnd grew back after a loss. `docs/WIRE.md` §The list
fn begin_after(unsent: u64, cwnd: u64) -> Option<Duration> {
    (unsent >= cwnd).then_some(Duration::from_millis(1))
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

    /// A later list's head outranks every frame an earlier list began, and inside a list the order is its own; every
    /// list's frame is under every ask and over every fill. Mutant: the walk at the asks' rank (the second list's head
    /// then ranks under the first's begun frames).
    #[test]
    fn a_later_lists_head_outranks_what_earlier_lists_began() {
        let mut media = Media::default();
        let ask = media.rank(9, Served::Ask);
        let first: Vec<i32> = (0..3).map(|place| media.rank(place, Served::Walk { want: 1, place })).collect();
        let head = media.rank(5, Served::Walk { want: 2, place: 0 });
        let fill = media.rank(6, Served::Fill);
        assert!(first.windows(2).all(|w| w[0] > w[1]), "a list's order is not its rank: {first:?}");
        assert!(first.iter().all(|&begun| head > begun), "the second list's head {head} ranks under {first:?}");
        assert!(ask > head && first.iter().all(|&p| p > fill), "ask {ask}, list {head} and {first:?}, fill {fill}");
        let far = media.rank(7, Served::Walk { want: u32::MAX, place: u32::MAX });
        assert!(far > fill && far < ask, "a list's rank left its band: {far}");
    }

    /// Under the list a frame is begun only while the unsent bytes are under cwnd; at or over it the bound is read again
    /// within 1 ms, however far over: a wait timed once oversleeps when cwnd grows meanwhile. Mutant: `>=` as `>`.
    #[test]
    fn a_frame_waits_while_the_unsent_bytes_reach_the_congestion_window() {
        let ms = Duration::from_millis(1);
        assert_eq!(begin_after(0, 100_000), None);
        assert_eq!(begin_after(99_999, 100_000), None);
        assert_eq!(begin_after(100_000, 100_000), Some(ms));
        assert_eq!(begin_after(2_150_000, 42_000), Some(ms));
    }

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
        let fill = media.rank(0, Served::Fill);
        let exact: Vec<i32> = (4..7).map(|i| media.rank(i, Served::Ask)).collect();
        let ask = media.rank(1, Served::Ask);
        assert!(exact.windows(2).all(|w| w[0] > w[1]), "an earlier exact ask does not outrank a later one: {exact:?}");
        assert!(exact.iter().all(|&e| e > fill && e < 0 && e < ask), "an exact ask is outside the band: {exact:?} against {fill}, {ask}");
        let mut late = Media { exact_from: Some(4), exacts: 1_000_000_000, ..Media::default() };
        assert!(late.rank(5, Served::Ask) > late.rank(0, Served::Fill), "a late exact ask fell to the fill's ranks");
        let mut release = Media::default();
        assert_eq!(release.rank(0, Served::Fill), 0, "without an exact file the fill's ranks moved");
    }
}
