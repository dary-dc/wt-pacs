//! Levers a deployment never pulls, compiled only under `lab-levers`. server/README.md §Lab only

use crate::media::frame_store::FrameStore;
use crate::transport::server::{largest_frame, Series, ServeConfig, Sessions};
use bytes::Bytes;
use frame_envelope::FRAME_HEAD_LEN;
use std::collections::{HashMap, HashSet};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};
use tracing::warn;
use wtransport::endpoint::IncomingSessionFuture;
use wtransport::quinn;

#[derive(clap::Args, Clone, Debug, PartialEq)]
pub struct LabLevers {
    /// Lab only: serve every frame as a miss, for measuring a series nobody has read. docs/adr/disk-access.md
    #[arg(long, default_value_t = false, conflicts_with = "root")]
    pub force_pool_reads: bool,
    /// Lab only: take each CONNECT and never answer it. docs/ARCHITECTURE.md §A dial that never settles
    #[arg(long, default_value_t = false)]
    pub hold_sessions: bool,
    /// Lab only: each session sends this many media bytes, then nothing, with no FIN. docs/ARCHITECTURE.md
    #[arg(long, value_name = "BYTES")]
    pub stall_after_bytes: Option<u64>,
    /// Lab only: `false` sends each datagram alone, so netem on the sending host drops datagrams,
    /// not whole GSO batches (docs/rig-limits.md §3).
    #[arg(long, default_value_t = true, action = clap::ArgAction::Set)]
    pub segmentation_offload: bool,
    /// Lab only: before each frame, the send window is the congestion window plus two of the session's series' largest
    /// frames. docs/transport/link-conditions.md §ASKAHEAD
    #[arg(long, default_value_t = false)]
    pub send_window_follows_cwnd: bool,
    /// Lab only: row 259's arm T1, one `WILLNEED` per tile name past the slots. docs/adr/disk-access.md §9
    #[arg(long, default_value_t = false)]
    pub advise_tile_names: bool,
    /// Lab only: an ask during a fill is served next and the fill resumes behind it. docs/client/evidence/ask-during-a-fill.md
    #[arg(long, default_value_t = false)]
    pub fill_resumes_after_asks: bool,
    /// Lab only: the QUIC send window per connection, unacknowledged data held; quinn's own is 10 MB. docs/defaults.md
    #[arg(long, value_name = "BYTES")]
    pub send_window_bytes: Option<u64>,
    /// Lab only: a `want` skips the frames whose stream is written and not yet acknowledged whole; quinn's window is not held.
    /// docs/design/evidence/list-without-a-hold.md
    #[arg(long, default_value_t = false)]
    pub want_skips_open: bool,
    /// Lab only: a frame is begun only while the connection's unsent stream bytes are under its congestion window.
    /// docs/design/evidence/list-with-a-bound.md §3
    #[arg(long, default_value_t = false)]
    pub begin_under_cwnd: bool,
    /// Lab only: the RTT assumed before the first sample, which sets the first probe timeout; quinn's own is 333 ms.
    #[arg(long, value_name = "MS")]
    pub initial_rtt_ms: Option<u64>,
}

impl Default for LabLevers {
    fn default() -> Self {
        Self {
            force_pool_reads: false,
            hold_sessions: false,
            stall_after_bytes: None,
            segmentation_offload: true,
            send_window_follows_cwnd: false,
            advise_tile_names: false,
            fill_resumes_after_asks: false,
            send_window_bytes: None,
            want_skips_open: false,
            begin_under_cwnd: false,
            initial_rtt_ms: None,
        }
    }
}

impl LabLevers {
    /// The levers every session is served with; warns for `--send-window-follows-cwnd`, as `apply` for the rest.
    pub(super) fn onto(&self, mut sessions: Sessions) -> Sessions {
        if self.send_window_follows_cwnd {
            match &sessions.series {
                Series::One(store) => warn!(
                    bytes = 2 * largest_frame(store),
                    "--send-window-follows-cwnd: the send window is cwnd + this; a lab flag, not a deployment one"
                ),
                Series::Tree(_) => warn!("--send-window-follows-cwnd: cwnd + two of each series' largest frames; a lab flag"),
            }
            sessions.lab.cwnd_follows = true;
        }
        sessions.lab.advise_tile_names = self.advise_tile_names;
        sessions.lab.stall = self.stall_after_bytes;
        sessions.lab.fill_resumes = self.fill_resumes_after_asks;
        sessions.lab.skips_open = self.want_skips_open;
        sessions.lab.under_cwnd = self.begin_under_cwnd;
        sessions
    }

    pub(super) fn forcing_misses(&self, mut store: FrameStore) -> FrameStore {
        if self.force_pool_reads {
            store.force_pool_reads();
        }
        store
    }
}

/// The levers a session carries, all off unless `LabLevers::onto` sets them.
#[derive(Clone, Default)]
pub(crate) struct SessionLevers {
    pub(crate) advise_tile_names: bool,
    pub(crate) stall: Option<u64>,
    pub(crate) cwnd_follows: bool,
    pub(crate) fill_resumes: bool,
    pub(crate) skips_open: bool,
    pub(crate) under_cwnd: bool,
}

impl SessionLevers {
    /// Bytes the send window holds beyond cwnd for a session on `store`: two of its largest frames, when the lever is on.
    pub(crate) fn cwnd_ahead(&self, store: &FrameStore) -> Option<u64> {
        self.cwnd_follows.then(|| 2 * largest_frame(store))
    }

    pub(crate) fn link(&self, store: &FrameStore) -> LinkLevers {
        LinkLevers {
            stall_left: self.stall,
            cwnd_ahead: self.cwnd_ahead(store),
            open: self.skips_open.then(OpenFrames::default),
            under_cwnd: self.under_cwnd,
        }
    }
}

/// What a QUIC link does before each frame under `--stall-after-bytes` and `--send-window-follows-cwnd`.
#[derive(Default)]
pub(crate) struct LinkLevers {
    /// Envelope bytes left before the session stalls.
    stall_left: Option<u64>,
    /// The send window is set to cwnd + this before each frame.
    cwnd_ahead: Option<u64>,
    pub(crate) open: Option<OpenFrames>,
    pub(crate) under_cwnd: bool,
}

/// A session's frames from their first byte written until the peer has acknowledged all of the stream, or stopped it;
/// and those acknowledged whole, with when and the round trip then.
#[derive(Clone, Default)]
pub(crate) struct OpenFrames(Arc<Mutex<Frames>>);

#[derive(Default)]
struct Frames {
    open: HashSet<u32>,
    delivered: HashMap<u32, (Instant, Duration)>,
}

impl OpenFrames {
    pub(crate) fn start(&self, frame: u32) {
        self.0.lock().unwrap().open.insert(frame);
    }

    pub(crate) fn stop(&self, frame: u32) {
        self.0.lock().unwrap().open.remove(&frame);
    }

    pub(crate) fn deliver(&self, frame: u32, rtt: Duration) {
        let mut frames = self.0.lock().unwrap();
        frames.open.remove(&frame);
        frames.delivered.insert(frame, (Instant::now(), rtt));
    }

    pub(crate) fn contains(&self, frame: u32) -> bool {
        self.0.lock().unwrap().open.contains(&frame)
    }

    pub(crate) fn delivered(&self, frame: u32) -> bool {
        self.0.lock().unwrap().delivered.contains_key(&frame)
    }

    /// A want may have left the page before a frame it names landed there, up to a round trip before it arrives here.
    pub(crate) fn forget_delivered(&self) {
        self.0.lock().unwrap().delivered.retain(|_, (at, rtt)| at.elapsed() < *rtt);
    }
}

impl LinkLevers {
    /// The frame cut to the bytes left, when it crosses the stall; `None` sends it whole.
    pub(crate) fn before_send(&mut self, quic: &quinn::Connection, head: &Bytes, body: &Bytes) -> Option<(Bytes, Bytes, bool)> {
        if let Some(ahead) = self.cwnd_ahead {
            quic.set_send_window(quic.stats().path.cwnd + ahead);
        }
        let left = self.stall_left.as_mut()?;
        let whole = (FRAME_HEAD_LEN + body.len()) as u64;
        if whole > *left {
            return Some(within(head.clone(), body.clone(), *left as usize));
        }
        *left -= whole;
        None
    }
}

/// `None` begins the next frame now; else the time the link takes to send the unsent bytes over `cwnd`, at least 1 ms.
pub(crate) fn begin_after(unsent: u64, cwnd: u64, rtt: Duration) -> Option<Duration> {
    if unsent < cwnd {
        return None;
    }
    Some(rtt.mul_f64((unsent - cwnd) as f64 / cwnd.max(1) as f64).max(Duration::from_millis(1)))
}

/// The envelope's first `budget` bytes as head and body, and whether that is all of it.
fn within(head: Bytes, body: Bytes, budget: usize) -> (Bytes, Bytes, bool) {
    let whole = budget >= head.len() + body.len();
    let body = body.slice(..budget.saturating_sub(head.len()).min(body.len()));
    (head.slice(..budget.min(head.len())), body, whole)
}

/// Warns for each lever that is on, so a lab flag is never mistaken for a deployment.
pub(super) fn apply(mut config: ServeConfig) -> ServeConfig {
    let lab = &config.lab;
    if lab.force_pool_reads {
        warn!("--force-pool-reads: every read reports a miss; this is a lab flag, not a deployment one");
    }
    if lab.hold_sessions {
        warn!("--hold-sessions: no session is answered; this is a lab flag, not a deployment one");
    }
    if let Some(bytes) = lab.stall_after_bytes {
        warn!(bytes, "--stall-after-bytes: every session stalls; this is a lab flag, not a deployment one");
    }
    if lab.advise_tile_names {
        warn!("--advise-tile-names: tile names past the slots are advised; this is a lab flag, not a deployment one");
    }
    if lab.fill_resumes_after_asks {
        warn!("--fill-resumes-after-asks: an ask no longer ends a fill; a lab flag, not a deployment one");
    }
    if let Some(bytes) = lab.send_window_bytes {
        warn!(bytes, "--send-window-bytes: a lab flag, not a deployment one");
    }
    if lab.want_skips_open {
        warn!("--want-skips-open: a want skips frames still open; a lab flag, not a deployment one");
    }
    if lab.begin_under_cwnd {
        warn!("--begin-under-cwnd: a frame waits while the unsent bytes reach cwnd; a lab flag, not a deployment one");
    }
    if let Some(ms) = lab.initial_rtt_ms {
        warn!(ms, "--initial-rtt-ms: a lab flag, not a deployment one");
    }
    config.tuning.send_window = config.tuning.send_window.or(lab.send_window_bytes);
    config.tuning.initial_rtt_ms = config.tuning.initial_rtt_ms.or(lab.initial_rtt_ms);
    config.tuning.segmentation_offload = lab.segmentation_offload;
    config
}

pub(super) async fn hold_session(incoming: quinn::Incoming) {
    if let Ok(_unanswered) = IncomingSessionFuture::with_quic_incoming(incoming).await {
        std::future::pending::<()>().await;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A budget cuts the envelope where it ends, head first, and only a budget that covers the
    /// head and the body leaves the frame whole.
    #[test]
    fn a_budget_cuts_the_envelope_head_first() {
        let (head, body) = (Bytes::from_static(b"HEADHEAD"), Bytes::from_static(b"body"));
        let cut = |budget| {
            let (h, b, whole) = within(head.clone(), body.clone(), budget);
            (h.len(), b.len(), whole)
        };
        assert_eq!(cut(usize::MAX), (8, 4, true));
        assert_eq!(cut(12), (8, 4, true));
        assert_eq!(cut(11), (8, 3, false));
        assert_eq!(cut(5), (5, 0, false));
    }

    /// Under `--begin-under-cwnd` a frame is begun only while the unsent bytes are under cwnd; at or over it, it waits
    /// the time the excess takes at cwnd a round trip, at least 1 ms.
    #[test]
    fn a_frame_waits_while_the_unsent_bytes_reach_the_congestion_window() {
        let rtt = Duration::from_millis(150);
        assert_eq!(begin_after(0, 100_000, rtt), None);
        assert_eq!(begin_after(99_999, 100_000, rtt), None);
        assert_eq!(begin_after(100_000, 100_000, rtt), Some(Duration::from_millis(1)));
        assert_eq!(begin_after(300_000, 100_000, rtt), Some(Duration::from_millis(300)));
    }
}
