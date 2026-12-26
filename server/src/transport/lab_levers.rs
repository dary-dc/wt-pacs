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
    /// Lab only: each want ranks its streams above every earlier want's, a begun frame it names raised to it; under
    /// `--begin-under-cwnd` the bound counts the newest want's unsent bytes only. docs/design/evidence/list-with-a-bound.md §5
    #[arg(long, default_value_t = false)]
    pub rank_by_want: bool,
    /// Lab only: with `--rank-by-want`, a new want resets the streams it does not name that have sent no frame byte, and
    /// a write that would wait for the send window resets the lowest-ranked paused first. docs/transport/evidence/write-ahead.md §7 item 11
    #[arg(long, default_value_t = false, requires = "rank_by_want")]
    pub reset_unwanted: bool,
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
            rank_by_want: false,
            reset_unwanted: false,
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
        sessions.lab.rank_by_want = self.rank_by_want;
        sessions.lab.reset_unwanted = self.reset_unwanted;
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
    pub(crate) rank_by_want: bool,
    pub(crate) reset_unwanted: bool,
}

impl SessionLevers {
    /// Bytes the send window holds beyond cwnd for a session on `store`: two of its largest frames, when the lever is on.
    pub(crate) fn cwnd_ahead(&self, store: &FrameStore) -> Option<u64> {
        self.cwnd_follows.then(|| 2 * largest_frame(store))
    }

    pub(crate) fn link(&self, store: &FrameStore) -> LinkLevers {
        let open = self.skips_open.then(OpenFrames::default);
        LinkLevers {
            stall_left: self.stall,
            cwnd_ahead: self.cwnd_ahead(store),
            ranks: self.rank_by_want.then(|| WantRanks::new(open.clone(), self.reset_unwanted)),
            open,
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
    pub(crate) ranks: Option<WantRanks>,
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

/// What `WantRanks` does to a begun frame's stream.
pub(crate) trait RankedStream: Send + 'static {
    fn set_priority(&mut self, priority: i32);
    /// Bytes written and not yet sent once.
    fn unsent(&mut self) -> u64;
    fn reset(&mut self);
}

impl RankedStream for crate::transport::link::QuicSend {
    fn set_priority(&mut self, priority: i32) {
        let _ = crate::transport::wire::QuicStream::quic(self).set_priority(priority);
    }
    fn unsent(&mut self) -> u64 {
        crate::transport::wire::QuicStream::quic(self).unsent().unwrap_or(0)
    }
    fn reset(&mut self) {
        let _ = crate::transport::wire::QuicStream::quic(self).reset(quinn::VarInt::from_u32(0));
    }
}

/// A want's priorities: `RANKS_PER_WANT` a want, each frame at its place in the want's order; every stream of a newer
/// want above. A frame begun or raised later than one placed after it still ranks above it:
/// docs/design/evidence/list-small-jump.md §1.
const RANKS_PER_WANT: i32 = 1024;

/// Lab only, `--rank-by-want`: the newest want's rank, and the begun frames' streams until acknowledged whole or reset.
/// docs/design/evidence/list-with-a-bound.md §5, docs/transport/evidence/write-ahead.md §7 items 9–11
pub(crate) struct WantRanks<S = crate::transport::link::QuicSend>(Arc<Mutex<Ranks<S>>>);

impl<S> Clone for WantRanks<S> {
    fn clone(&self) -> Self {
        Self(self.0.clone())
    }
}

struct Ranks<S> {
    wants: i32,
    place: HashMap<u32, i32>,
    unplaced: i32,
    last_begun: Option<u32>,
    begun: HashMap<u32, Begun<S>>,
    open: Option<OpenFrames>,
    reset_unwanted: bool,
}

struct Begun<S> {
    stream: S,
    envelope: u64,
    priority: i32,
}

impl<S: RankedStream> WantRanks<S> {
    pub(crate) fn new(open: Option<OpenFrames>, reset_unwanted: bool) -> Self {
        let ranks = Ranks { wants: 0, place: HashMap::new(), unplaced: 0, last_begun: None, begun: HashMap::new(), open, reset_unwanted };
        Self(Arc::new(Mutex::new(ranks)))
    }

    /// A want begins whose frames are `names`, in its order: the begun ones are raised to it in that order; under
    /// `--reset-unwanted` the others that have sent no frame byte are reset.
    pub(crate) fn new_want(&self, names: &[u32]) {
        let mut r = self.0.lock().unwrap();
        r.wants += 1;
        r.place = names.iter().enumerate().map(|(k, &f)| (f, i32::try_from(k).unwrap_or(i32::MAX))).collect();
        r.unplaced = 0;
        tracing::info!(want = r.wants, head = names.first(), "new want ranked");
        r.raise(names);
        if r.reset_unwanted {
            let floor = r.floor();
            let idle: Vec<u32> = r.begun.iter_mut().filter_map(|(f, b)| (b.priority < floor && b.stream.unsent() >= b.envelope).then_some(*f)).collect();
            for frame in idle {
                r.reset(frame);
            }
        }
    }

    /// A step of the newest want: the paused frames it names are raised to it, in its order.
    pub(crate) fn step(&self, names: &[u32]) {
        self.0.lock().unwrap().raise(names);
    }

    /// An ask, or a fill's first frame: a new want unless it is a step from the frame last begun.
    pub(crate) fn ask(&self, frame: u32) {
        let step = self.0.lock().unwrap().last_begun.is_some_and(|last| last.abs_diff(frame) == 1);
        if !step {
            self.new_want(&[frame]);
        }
    }

    /// The priority of `frame`'s stream, begun now.
    pub(crate) fn begin(&self, frame: u32) -> i32 {
        let mut r = self.0.lock().unwrap();
        r.last_begun = Some(frame);
        r.take(frame)
    }

    /// The lowest priority of the newest want.
    pub(crate) fn newest(&self) -> i32 {
        self.0.lock().unwrap().floor()
    }

    /// `frame`'s stream, written whole, held until `release`.
    pub(crate) fn hold(&self, frame: u32, stream: S, envelope: u64, priority: i32) {
        self.0.lock().unwrap().begun.insert(frame, Begun { stream, envelope, priority });
    }

    /// `frame`'s bytes written and not yet sent once, while it is held.
    pub(crate) fn unsent(&self, frame: u32) -> Option<u64> {
        self.0.lock().unwrap().begun.get_mut(&frame).map(|b| b.stream.unsent())
    }

    /// Whether `frame` was still held: a reset one is not.
    pub(crate) fn release(&self, frame: u32) -> bool {
        self.0.lock().unwrap().begun.remove(&frame).is_some()
    }

    /// Under `--reset-unwanted`, paused streams reset lowest rank first until `needed` bytes fit in `room()`.
    pub(crate) fn make_room(&self, needed: u64, room: impl Fn() -> u64) {
        let mut r = self.0.lock().unwrap();
        if !r.reset_unwanted {
            return;
        }
        let floor = r.floor();
        let mut paused: Vec<(i32, u32)> = r.begun.iter().filter(|(_, b)| b.priority < floor).map(|(f, b)| (b.priority, *f)).collect();
        paused.sort_unstable();
        for (_, frame) in paused {
            if room() >= needed {
                return;
            }
            r.reset(frame);
        }
    }
}

impl<S: RankedStream> Ranks<S> {
    fn floor(&self) -> i32 {
        self.wants.saturating_mul(RANKS_PER_WANT) - (RANKS_PER_WANT - 1)
    }

    /// `frame`'s rank in the newest want: its place there, or, not named, below every named frame.
    fn take(&mut self, frame: u32) -> i32 {
        let k = match self.place.get(&frame) {
            Some(&k) => k,
            None => {
                self.unplaced += 1;
                (self.place.len() as i32).saturating_add(self.unplaced - 1)
            }
        };
        self.wants.saturating_mul(RANKS_PER_WANT) - k.min(RANKS_PER_WANT - 1)
    }

    fn raise(&mut self, names: &[u32]) {
        let floor = self.floor();
        for &frame in names {
            if self.begun.get(&frame).is_some_and(|b| b.priority < floor) {
                tracing::info!(frame, "begun frame raised to the newest want");
                let priority = self.take(frame);
                let begun = self.begun.get_mut(&frame).unwrap();
                begun.priority = priority;
                begun.stream.set_priority(priority);
            }
        }
    }

    fn reset(&mut self, frame: u32) {
        if let Some(mut begun) = self.begun.remove(&frame) {
            tracing::info!(frame, "frame's stream reset, no longer wanted");
            begun.stream.reset();
            self.open.as_ref().inspect(|open| open.stop(frame));
        }
    }
}

/// `None` begins the next frame now; else 1 ms, after which the bound is read again: a wait timed from a cwnd read once
/// overslept when cwnd grew back after a loss. docs/design/evidence/list-with-a-bound.md §3
pub(crate) fn begin_after(unsent: u64, cwnd: u64) -> Option<Duration> {
    (unsent >= cwnd).then_some(Duration::from_millis(1))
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

    /// Under `--begin-under-cwnd` a frame is begun only while the unsent bytes are under cwnd; at or over it the bound
    /// is read again within 1 ms, however far over: a wait timed once oversleeps when cwnd grows meanwhile.
    #[test]
    fn a_frame_waits_while_the_unsent_bytes_reach_the_congestion_window() {
        let ms = Duration::from_millis(1);
        assert_eq!(begin_after(0, 100_000), None);
        assert_eq!(begin_after(99_999, 100_000), None);
        assert_eq!(begin_after(100_000, 100_000), Some(ms));
        assert_eq!(begin_after(2_150_000, 42_000), Some(ms));
    }

    /// A stream as `WantRanks` sees it: its priority, its unsent bytes, whether it was reset.
    #[derive(Clone, Default)]
    struct Fake(Arc<Mutex<(i32, u64, bool)>>);

    impl RankedStream for Fake {
        fn set_priority(&mut self, priority: i32) {
            self.0.lock().unwrap().0 = priority;
        }
        fn unsent(&mut self) -> u64 {
            self.0.lock().unwrap().1
        }
        fn reset(&mut self) {
            self.0.lock().unwrap().2 = true;
        }
    }

    fn begun(ranks: &WantRanks<Fake>, frame: u32, unsent: u64) -> Fake {
        let stream = Fake(Arc::new(Mutex::new((0, unsent, false))));
        let priority = ranks.begin(frame);
        ranks.hold(frame, stream.clone(), 100, priority);
        stream
    }

    /// Every frame of a newer want ranks above every frame of an older one, and inside a want the frames begun earlier
    /// rank above those begun later. Mutant: the want not counted (the jump's frame under the old want's).
    #[test]
    fn a_newer_want_ranks_above_every_older_frame() {
        let ranks = WantRanks::<Fake>::new(None, false);
        ranks.new_want(&[0, 1]);
        let (a, b) = (ranks.begin(0), ranks.begin(1));
        ranks.new_want(&[9]);
        let c = ranks.begin(9);
        assert!(a > b && c > a, "{a} {b} {c}");
        assert_eq!(ranks.newest(), c - (RANKS_PER_WANT - 1));
    }

    /// A new want ranks each frame at its place in the want: a begun frame it names is raised to its place, and a frame
    /// begun after the raise but placed before it ranks above it; a begun frame it does not name keeps its rank, paused.
    /// Mutant: ranks taken in the order raised and begun (the jumped head under every frame raised, list-small-jump.md).
    #[test]
    fn a_new_want_ranks_its_frames_by_their_place_and_pauses_the_rest() {
        let ranks = WantRanks::<Fake>::new(None, false);
        ranks.new_want(&[0, 1]);
        let (zero, one) = (begun(&ranks, 0, 50), begun(&ranks, 1, 50));
        let paused = zero.0.lock().unwrap().0;
        ranks.new_want(&[5, 1]);
        let five = ranks.begin(5);
        let raised = one.0.lock().unwrap().0;
        assert!(raised >= ranks.newest() && five > raised, "raised {raised}, head {five}");
        assert_eq!(zero.0.lock().unwrap().0, 0, "a paused frame's priority is not set again");
        assert!(paused < ranks.newest());
        assert!(!zero.0.lock().unwrap().2 && !one.0.lock().unwrap().2, "nothing is reset without --reset-unwanted");
    }

    /// A step names a frame paused under an older want: it is raised to the newest want; one already in it is left.
    /// Mutant: a step raises nothing (the paused frame stays under the newest want's, the stall seen on BURST).
    #[test]
    fn a_step_raises_a_paused_frame_it_names() {
        let ranks = WantRanks::<Fake>::new(None, false);
        ranks.new_want(&[15]);
        let paused = begun(&ranks, 15, 50);
        ranks.new_want(&[16]);
        let current = begun(&ranks, 16, 50);
        let before = current.0.lock().unwrap().0;
        ranks.step(&[15, 16]);
        assert!(paused.0.lock().unwrap().0 >= ranks.newest(), "the paused frame raised");
        assert_eq!(current.0.lock().unwrap().0, before, "a frame of the newest want keeps its rank");
    }

    /// Under `--reset-unwanted` a new want resets the begun frames it does not name that have sent no frame byte, and
    /// stops them among the open frames so a later want serves them again; one partly sent is paused. Mutant: `>=` as
    /// `>` (the frame with nothing sent kept).
    #[test]
    fn a_new_want_resets_the_unnamed_frames_with_nothing_sent() {
        let open = OpenFrames::default();
        let ranks = WantRanks::<Fake>::new(Some(open.clone()), true);
        ranks.new_want(&[0, 1, 2]);
        let (idle, half, named) = (begun(&ranks, 0, 100), begun(&ranks, 1, 40), begun(&ranks, 2, 100));
        (0..3).for_each(|f| open.start(f));
        ranks.new_want(&[2, 7]);
        assert!(idle.0.lock().unwrap().2, "nothing sent, not named: reset");
        assert!(!half.0.lock().unwrap().2, "partly sent: paused");
        assert!(!named.0.lock().unwrap().2, "named: raised");
        assert!(!open.contains(0) && open.contains(1));
        assert!(!ranks.release(0) && ranks.release(1), "a reset stream is no longer held");
    }

    /// When a write would wait for the send window, paused frames are reset lowest rank first (an older want's, and in a
    /// want the later in its order) until it fits; the newest want's never. Mutant: highest first (frame 0 reset first).
    #[test]
    fn a_write_that_would_wait_resets_the_lowest_ranked_paused_first() {
        let ranks = WantRanks::<Fake>::new(None, true);
        ranks.new_want(&[0, 1]);
        let (zero, one) = (begun(&ranks, 0, 40), begun(&ranks, 1, 40));
        ranks.new_want(&[9]);
        let nine = begun(&ranks, 9, 40);
        let room = || if one.0.lock().unwrap().2 { 1000 } else { 0 };
        ranks.make_room(500, room);
        assert!(one.0.lock().unwrap().2 && !zero.0.lock().unwrap().2);
        ranks.make_room(5000, || 0);
        assert!(zero.0.lock().unwrap().2 && !nine.0.lock().unwrap().2, "the newest want's frame is kept");
    }
}
