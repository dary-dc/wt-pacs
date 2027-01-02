//! Everything a session writes — frames and refusals — through one owner per transport; the
//! codestream handed to quinn whole and uncopied. `docs/adr/disk-access.md`.

use crate::transport::tuning::{PIECE, SHALLOW_SEND_BUFFER};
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
use tracing::{debug, warn};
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

/// A uni stream a frame, each ranked one below the one written before it. `docs/adr/stream-shape.md`.
#[derive(Default)]
pub(crate) struct Media {
    acks: JoinSet<()>,
    written: u32,
    /// Entries from here are the exact file's, ranked in a band of their own. `docs/client/evidence/exact-frames-as-further-indexes.md`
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

    /// Room for another frame: the QUIC send buffer under L. A WebSocket's send buffer is TCP's, which is not read.
    /// docs/WIRE.md §The list
    pub(crate) fn room(&self) -> bool {
        match self {
            Self::Quic { connection, .. } => connection.quic().unsent_stream_bytes() < SHALLOW_SEND_BUFFER,
            _ => true,
        }
    }

    #[cfg(feature = "lab-levers")]
    pub(crate) fn with_levers(mut self, levers: LinkLevers) -> Self {
        if let Self::Quic { lab, connection, .. } = &mut self {
            levers.on_start(connection.quic());
            *lab = levers;
        }
        self
    }

    /// `body` is the whole codestream in the reader's own buffer; quinn keeps it until the
    /// peer acknowledges it and the pool gets it back. `media/frame_pool.rs`.
    pub(crate) async fn send_frame(&mut self, idx: u32, body: Bytes) -> Result<()> {
        let head = Bytes::copy_from_slice(&frame_head(idx, body.len() as u32));
        match self {
            Self::Quic { media, connection, #[cfg(feature = "lab-levers")] lab, .. } => {
                #[cfg(feature = "lab-levers")]
                lab.before_send(connection.quic());
                let sent = media.send(connection, idx, head, body).await;
                #[cfg(test)]
                written::note(connection.quic().remote_address(), idx);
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
                let _ = tokio::time::timeout(Duration::from_secs(2), async { while acks.join_next().await.is_some() {} }).await;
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
    pub(crate) fn rank(&mut self, idx: u32) -> i32 {
        match self.exact_from {
            Some(n) if idx >= n => take_exact_priority(&mut self.exacts),
            Some(_) => take_priority(&mut self.written).saturating_sub(EXACT_BAND),
            None => take_priority(&mut self.written),
        }
    }

    async fn send(&mut self, connection: &QuicSession, idx: u32, head: Bytes, body: Bytes) -> Result<()> {
        let mut uni = connection.open_uni().await?;
        let priority = self.rank(idx);
        let _ = uni.quic().set_priority(priority);
        // A stop on a frame's stream declines that frame alone; quinn has reset the stream. `docs/WIRE.md` §FoD messages.
        let stopped = write_frame(uni.quic(), head, body).await?;
        if let Some(code) = stopped {
            debug!(%code, "frame's stream stopped by the peer");
            return Ok(());
        }
        self.acks.spawn(async move {
            let _ = uni.quic().finish();
            let _ = uni.quic().stopped().await;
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

/// Earlier frames outrank later ones, so quinn sends a lost frame's retransmit before newer
/// frames' data instead of behind every stream already queued. `docs/adr/stream-shape.md`.
fn written_priority(seq: u32) -> i32 {
    i32::try_from(seq).map_or(i32::MIN, |s| -s)
}

/// The next stream's priority, one rank below the last.
fn take_priority(seq: &mut u32) -> i32 {
    let p = written_priority(*seq);
    *seq = seq.saturating_add(1);
    p
}

/// The exact entries' ranks, `-1` down to `1 - EXACT_BAND`; beside an exact file the view's frames rank below them.
const EXACT_BAND: i32 = 1 << 30;

/// Under quinn's default 0 and over every view frame, earlier above later.
fn take_exact_priority(exacts: &mut u32) -> i32 {
    let p = -1 - i32::try_from(*exacts).unwrap_or(i32::MAX).min(EXACT_BAND - 2);
    *exacts = exacts.saturating_add(1);
    p
}

/// The peer's stop code, if it stopped this stream.
async fn write_frame(uni: &mut quinn::SendStream, head: Bytes, body: Bytes) -> Result<Option<quinn::VarInt>> {
    match uni.write_all_chunks(&mut pieces(head, &body)).await {
        Ok(_) => Ok(None),
        Err(quinn::WriteError::Stopped(code)) => Ok(Some(code)),
        Err(err) => Err(err).context("write frame"),
    }
}

/// The head, then the body as `Bytes::slice`s of `PIECE` bytes at most: quinn frees a written chunk from the send window
/// only once it is acknowledged whole.
pub(crate) fn pieces(head: Bytes, body: &Bytes) -> Vec<Bytes> {
    let bodies = (0..body.len()).step_by(PIECE).map(|at| body.slice(at..body.len().min(at + PIECE)));
    std::iter::once(head).chain(bodies).collect()
}

/// Each frame a session has handed to QUIC, by the peer's address: what a test waits on before it lets the
/// server's datagrams through.
#[cfg(test)]
pub(crate) mod written {
    use std::collections::HashMap;
    use std::net::SocketAddr;
    use std::sync::{LazyLock, Mutex};
    use tokio::sync::mpsc::{unbounded_channel, UnboundedReceiver, UnboundedSender};

    static WATCHED: LazyLock<Mutex<HashMap<SocketAddr, UnboundedSender<u32>>>> = LazyLock::new(Default::default);

    /// Each frame written to a session with `peer`.
    pub(crate) fn watch(peer: SocketAddr) -> UnboundedReceiver<u32> {
        let (tx, rx) = unbounded_channel();
        WATCHED.lock().unwrap().insert(peer, tx);
        rx
    }

    pub(super) fn note(peer: SocketAddr, frame: u32) {
        if let Some(tx) = WATCHED.lock().unwrap().get(&peer) {
            tx.send(frame).ok();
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

    /// Write order is stream priority: every later frame ranks strictly below every earlier one, and the sequence never
    /// wraps back above an earlier frame.
    #[test]
    fn later_frames_rank_strictly_below_earlier_ones() {
        let mut last = written_priority(0);
        for seq in [1u32, 2, 1000, i32::MAX as u32, u32::MAX] {
            let p = written_priority(seq);
            assert!(p < last, "frame {seq} ranks at {p}, not below {last}");
            last = p;
        }
    }

    /// Each frame's stream takes a rank below the one before it, not the same one.
    #[test]
    fn each_stream_takes_the_next_rank_down() {
        let mut seq = 0;
        let ranks: Vec<i32> = (0..3).map(|_| take_priority(&mut seq)).collect();
        assert_eq!(ranks, [0, -1, -2]);
    }

    /// Beside an exact file, the ranks `Media::send` gives: exact entries under 0, where quinn queues a new stream's
    /// header before its rank is set, and over every view frame, earlier above later; without one, the view's from 0 down.
    #[test]
    fn exact_entries_rank_under_new_headers_and_over_view_frames() {
        let mut media = Media { exact_from: Some(4), ..Media::default() };
        let view = media.rank(0);
        let exact: Vec<i32> = (4..7).map(|i| media.rank(i)).collect();
        assert!(exact.windows(2).all(|w| w[0] > w[1]), "an earlier exact entry does not outrank a later one: {exact:?}");
        assert!(exact.iter().all(|&e| e > view && e < 0 && e > media.rank(1)), "an exact entry is outside the band: {exact:?}");
        let mut late = Media { exact_from: Some(4), exacts: 1_000_000_000, ..Media::default() };
        assert!(late.rank(5) > late.rank(0), "a late exact entry fell to the view's ranks");
        let mut release = Media::default();
        assert_eq!(release.rank(0), 0, "without an exact file the view's ranks moved");
    }

    /// A body goes to quinn as pieces of `PIECE` bytes at most, in order and whole, after the head.
    #[test]
    fn a_body_is_handed_over_in_pieces_of_at_most_a_piece_in_order() {
        let body = Bytes::from((0..PIECE * 2 + 5).map(|i| i as u8).collect::<Vec<_>>());
        let chunks = pieces(Bytes::from_static(b"head"), &body);
        assert_eq!(&chunks[0][..], b"head");
        assert_eq!(chunks[1..].iter().map(Bytes::len).collect::<Vec<_>>(), [PIECE, PIECE, 5]);
        assert_eq!(chunks[1..].concat(), body.to_vec());
    }
}
