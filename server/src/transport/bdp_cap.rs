//! Lab only: `cubic-restart` with its window held to g × the delivery rate × the least round trip, let go for good
//! when a drain round finds a queue that is not ours. docs/transport/cubic-on-a-deep-queue.md §1

use quinn_proto::RttEstimator;
use std::any::Any;
use std::collections::VecDeque;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;
use std::time::{Duration, Instant};
use tracing::info;
use wtransport::quinn::congestion::{Controller, ControllerFactory, ControllerMetrics};

const FILTER_ROUNDS: usize = 10;
const DRAIN_EVERY: Duration = Duration::from_secs(2);
/// The alarm sits one least round trip above the cap's own g × least: 3 × at g = 2, the page's; 4 × at g = 3.
const ALARM_OVER_GAIN: f64 = 1.0;
const PASS_OVER_LEAST: f64 = 1.25;
const FLOOR_PACKETS: u64 = 4;

static BUILT: AtomicU64 = AtomicU64::new(0);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Cause {
    Clock,
    Alarm,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Phase {
    Hold { since: Instant },
    /// `read` false: the round that empties our queue; true: the round whose least sample is judged.
    Drain { cause: Cause, read: bool, reset: bool },
    LetGo,
}

/// A round ends with the first acknowledgement of a packet sent after it began.
#[derive(Clone, Copy)]
struct Round {
    start: Option<Instant>,
    ends: bool,
    acked: u64,
    app_limited: bool,
    least_sample: Option<Duration>,
}

impl Round {
    fn begin(start: Option<Instant>) -> Self {
        Self { start, ends: false, acked: 0, app_limited: false, least_sample: None }
    }
}

pub struct BdpCap {
    inner: Box<dyn Controller>,
    gain: f64,
    mtu: u16,
    id: u64,
    born: Instant,
    least: Duration,
    smoothed: Duration,
    /// Bytes per second, one per round, newest last.
    rates: VecDeque<f64>,
    phase: Phase,
    round: Round,
}

impl BdpCap {
    fn new(inner: Box<dyn Controller>, gain: f64, now: Instant, mtu: u16) -> Self {
        Self {
            inner,
            gain,
            mtu,
            id: BUILT.fetch_add(1, Ordering::Relaxed),
            born: now,
            least: Duration::ZERO,
            smoothed: Duration::ZERO,
            rates: VecDeque::with_capacity(FILTER_ROUNDS),
            phase: Phase::Hold { since: now },
            round: Round::begin(None),
        }
    }

    fn rate(&self) -> Option<f64> {
        self.rates.iter().copied().reduce(f64::max)
    }

    fn cap(&self) -> Option<u64> {
        let gain = match self.phase {
            Phase::Hold { .. } => self.gain,
            Phase::Drain { .. } => 1.0,
            Phase::LetGo => return None,
        };
        let bdp = self.rate()? * self.least.as_secs_f64();
        Some(((gain * bdp) as u64).max(FLOOR_PACKETS * u64::from(self.mtu)))
    }

    /// While the cap binds the inner controller is told the flow is application-limited, so it grows no window it cannot use.
    fn inner_app_limited(&self, app_limited: bool) -> bool {
        app_limited || self.cap().is_some_and(|cap| cap < self.inner.window())
    }

    /// `RttEstimator` cannot be built outside quinn, so this is the seam the tests drive.
    fn note_ack(&mut self, now: Instant, sent: Instant, bytes: u64, app_limited: bool, smoothed: Duration, least: Duration) {
        self.smoothed = smoothed;
        self.least = least;
        let r = &mut self.round;
        r.acked += bytes;
        r.app_limited |= app_limited;
        let sample = now.saturating_duration_since(sent);
        r.least_sample = Some(r.least_sample.map_or(sample, |s| s.min(sample)));
        if r.start.is_none_or(|start| sent >= start) {
            r.ends = true;
        }
    }

    fn note_end_acks(&mut self, now: Instant) {
        if self.round.ends {
            let (sample, least_sample) = self.close_round(now);
            self.after_round(now, sample, least_sample);
        }
        if let Phase::Hold { since } = self.phase {
            let alarm = (self.gain + ALARM_OVER_GAIN) * self.least.as_secs_f64();
            let cause = if self.smoothed.as_secs_f64() > alarm {
                Some(Cause::Alarm)
            } else {
                (now.saturating_duration_since(since) >= DRAIN_EVERY).then_some(Cause::Clock)
            };
            if let Some(cause) = cause.filter(|_| self.rate().is_some()) {
                self.close_round(now);
                self.phase = Phase::Drain { cause, read: false, reset: false };
            }
        }
    }

    /// The round's delivery rate, kept in the filter unless it was application-limited and no larger than the max.
    fn close_round(&mut self, now: Instant) -> (Option<f64>, Option<Duration>) {
        let ended = std::mem::replace(&mut self.round, Round::begin(Some(now)));
        let span = ended.start.map(|start| now.saturating_duration_since(start)).filter(|s| !s.is_zero());
        let sample = span.map(|span| ended.acked as f64 / span.as_secs_f64());
        if let Some(rate) = sample.filter(|&rate| !ended.app_limited || self.rate().is_none_or(|max| rate > max)) {
            if self.rates.len() == FILTER_ROUNDS {
                self.rates.pop_front();
            }
            self.rates.push_back(rate);
        }
        (sample, ended.least_sample)
    }

    fn after_round(&mut self, now: Instant, sample: Option<f64>, least_sample: Option<Duration>) {
        let Phase::Drain { cause, read, reset } = self.phase else { return };
        if !read {
            self.phase = Phase::Drain { cause, read: true, reset };
            return;
        }
        let ours = least_sample.is_some_and(|s| s.as_secs_f64() <= PASS_OVER_LEAST * self.least.as_secs_f64());
        let verdict = if ours {
            self.phase = Phase::Hold { since: now };
            "hold"
        } else if !reset {
            self.rates.clear();
            self.rates.extend(sample);
            self.phase = Phase::Drain { cause, read: true, reset: true };
            "reset"
        } else {
            self.phase = Phase::LetGo;
            "let-go"
        };
        info!(
            controller = self.id,
            at_ms = now.saturating_duration_since(self.born).as_millis() as u64,
            cause = ?cause,
            least_ms = self.least.as_secs_f64() * 1e3,
            rate_mbit_s = self.rate().unwrap_or(0.0) * 8e-6,
            read_least_ms = least_sample.unwrap_or_default().as_secs_f64() * 1e3,
            verdict,
            "drain round"
        );
    }

    #[cfg(test)]
    pub fn into_inner(self) -> Box<dyn Controller> {
        self.inner
    }

    #[cfg(test)]
    pub fn gain(&self) -> f64 {
        self.gain
    }
}

impl Controller for BdpCap {
    fn on_sent(&mut self, now: Instant, bytes: u64, last_packet_number: u64) {
        self.inner.on_sent(now, bytes, last_packet_number);
    }

    fn on_ack(&mut self, now: Instant, sent: Instant, bytes: u64, app_limited: bool, rtt: &RttEstimator) {
        let told = self.inner_app_limited(app_limited);
        self.note_ack(now, sent, bytes, app_limited, rtt.get(), rtt.min());
        self.inner.on_ack(now, sent, bytes, told, rtt);
    }

    fn on_end_acks(&mut self, now: Instant, in_flight: u64, app_limited: bool, largest: Option<u64>) {
        let told = self.inner_app_limited(app_limited);
        self.note_end_acks(now);
        self.inner.on_end_acks(now, in_flight, told, largest);
    }

    fn on_congestion_event(&mut self, now: Instant, sent: Instant, persistent: bool, lost_bytes: u64) {
        self.inner.on_congestion_event(now, sent, persistent, lost_bytes);
    }

    fn on_mtu_update(&mut self, new_mtu: u16) {
        self.mtu = new_mtu;
        self.inner.on_mtu_update(new_mtu);
    }

    fn window(&self) -> u64 {
        let inner = self.inner.window();
        self.cap().map_or(inner, |cap| cap.min(inner))
    }

    fn metrics(&self) -> ControllerMetrics {
        self.inner.metrics()
    }

    fn clone_box(&self) -> Box<dyn Controller> {
        Box::new(Self {
            inner: self.inner.clone_box(),
            gain: self.gain,
            mtu: self.mtu,
            id: self.id,
            born: self.born,
            least: self.least,
            smoothed: self.smoothed,
            rates: self.rates.clone(),
            phase: self.phase,
            round: self.round,
        })
    }

    fn initial_window(&self) -> u64 {
        self.inner.initial_window()
    }

    fn into_any(self: Box<Self>) -> Box<dyn Any> {
        self
    }
}

pub struct BdpCapConfig {
    inner: Arc<dyn ControllerFactory + Send + Sync>,
    gain: f64,
}

impl BdpCapConfig {
    pub fn new(inner: Arc<dyn ControllerFactory + Send + Sync>, gain: f64) -> Self {
        Self { inner, gain }
    }
}

impl ControllerFactory for BdpCapConfig {
    fn build(self: Arc<Self>, now: Instant, current_mtu: u16) -> Box<dyn Controller> {
        Box::new(BdpCap::new(Arc::clone(&self.inner).build(now, current_mtu), self.gain, now, current_mtu))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::transport::restart::SlowStartRestartConfig;
    use wtransport::quinn::congestion::CubicConfig;

    const MTU: u16 = 1200;
    const LEAST: Duration = Duration::from_millis(50);
    /// 50 000 B a 50 ms round: 1 MB/s, a 50 000 B BDP.
    const ROUND_BYTES: u64 = 50_000;
    const BDP: u64 = 50_000;

    /// A cap over `cubic-restart` whose Cubic window starts far above any cap the tests set.
    fn cap(gain: f64) -> (BdpCap, Instant) {
        let mut cubic = CubicConfig::default();
        cubic.initial_window(10_000_000);
        let restart = Arc::new(SlowStartRestartConfig::new(Arc::new(cubic)));
        let t0 = Instant::now();
        let built = Arc::new(BdpCapConfig::new(restart, gain)).build(t0, MTU);
        (*built.into_any().downcast::<BdpCap>().expect("a BdpCap"), t0)
    }

    struct Drive {
        c: BdpCap,
        now: Instant,
    }

    impl Drive {
        fn new(gain: f64) -> Self {
            let (mut c, now) = cap(gain);
            c.note_ack(now, now - LEAST, 0, false, LEAST, LEAST);
            c.note_end_acks(now);
            Self { c, now }
        }

        /// One round of `LEAST`, closed by one acknowledgement of `bytes` whose packet took `sample`.
        fn round(&mut self, bytes: u64, sample: Duration, app_limited: bool) {
            self.round_smoothed(bytes, sample, app_limited, LEAST);
        }

        fn round_smoothed(&mut self, bytes: u64, sample: Duration, app_limited: bool, smoothed: Duration) {
            self.now += LEAST.max(sample);
            self.c.note_ack(self.now, self.now - sample, bytes, app_limited, smoothed, LEAST);
            self.c.note_end_acks(self.now);
        }

        fn rounds(&mut self, n: usize) {
            for _ in 0..n {
                self.round(ROUND_BYTES, LEAST, false);
            }
        }

        fn draining(&self) -> bool {
            matches!(self.c.phase, Phase::Drain { .. })
        }
    }

    /// Until a round has been measured there is no rate, so no cap: the window is Cubic's.
    #[test]
    fn no_rate_yet_no_cap() {
        let d = Drive::new(2.0);
        assert_eq!(d.c.window(), d.c.inner.window());
    }

    /// Holding, the window is g × the rate × the least round trip: 2 and 3 BDPs.
    #[test]
    fn holding_the_window_is_g_bdps() {
        for gain in [2.0, 3.0] {
            let mut d = Drive::new(gain);
            d.rounds(3);
            assert_eq!(d.c.window(), (gain * BDP as f64) as u64, "g = {gain}");
        }
    }

    /// A rate too small for 4 packets in flight leaves the floor of 4 packets.
    #[test]
    fn the_floor_is_four_packets() {
        let mut d = Drive::new(2.0);
        d.round(100, LEAST, false);
        assert_eq!(d.c.window(), 4 * u64::from(MTU));
    }

    /// The rate is the largest of the last 10 rounds: a fast round counts for 10 rounds and the eleventh forgets it.
    #[test]
    fn the_filter_keeps_ten_rounds() {
        let mut d = Drive::new(2.0);
        d.round(2 * ROUND_BYTES, LEAST, false);
        for _ in 0..9 {
            d.round(ROUND_BYTES, LEAST, false);
        }
        assert_eq!(d.c.window(), 4 * BDP);
        d.round(ROUND_BYTES, LEAST, false);
        assert_eq!(d.c.window(), 2 * BDP);
    }

    /// An application-limited round's rate counts only when it is the largest: a slow one leaves the max, a fast one sets it.
    #[test]
    fn an_application_limited_round_counts_only_if_larger() {
        let mut d = Drive::new(2.0);
        d.round(ROUND_BYTES, LEAST, false);
        for _ in 0..10 {
            d.round(ROUND_BYTES / 10, LEAST, true);
        }
        assert_eq!(d.c.window(), 2 * BDP);
        d.round(2 * ROUND_BYTES, LEAST, true);
        assert_eq!(d.c.window(), 4 * BDP);
    }

    /// Records the application-limited flag it is handed; its window is fixed.
    #[derive(Clone)]
    struct Told(Arc<std::sync::Mutex<Vec<bool>>>, u64);

    impl Controller for Told {
        fn on_end_acks(&mut self, _: Instant, _: u64, app_limited: bool, _: Option<u64>) {
            self.0.lock().unwrap().push(app_limited);
        }
        fn on_congestion_event(&mut self, _: Instant, _: Instant, _: bool, _: u64) {}
        fn on_mtu_update(&mut self, _: u16) {}
        fn window(&self) -> u64 {
            self.1
        }
        fn clone_box(&self) -> Box<dyn Controller> {
            Box::new(self.clone())
        }
        fn initial_window(&self) -> u64 {
            self.1
        }
        fn into_any(self: Box<Self>) -> Box<dyn Any> {
            self
        }
    }

    /// The flag the inner controller is handed after two measured rounds, its window `inner_window`.
    fn told_after_two_rounds(inner_window: u64) -> bool {
        let told = Arc::new(std::sync::Mutex::new(Vec::new()));
        let t0 = Instant::now();
        let mut c = BdpCap::new(Box::new(Told(Arc::clone(&told), inner_window)), 2.0, t0, MTU);
        for k in 0..3u32 {
            let now = t0 + k * LEAST;
            c.note_ack(now, now - LEAST, ROUND_BYTES, false, LEAST, LEAST);
            c.on_end_acks(now, 0, false, None);
        }
        let last = *told.lock().unwrap().last().unwrap();
        last
    }

    /// While the cap binds, the inner controller is told the flow is application-limited, which is what stops
    /// quinn's Cubic growing; with the cap above its window it is told the truth.
    #[test]
    fn a_binding_cap_reads_as_application_limited() {
        assert!(told_after_two_rounds(10 * BDP));
        assert!(!told_after_two_rounds(2 * BDP));
    }

    /// After 2 s of holding, a drain round: one BDP in flight for two rounds, then back to g BDPs when the read
    /// round's least sample is within 1.25 × the least.
    #[test]
    fn the_clock_drains_then_holds_on_our_own_queue() {
        let mut d = Drive::new(2.0);
        d.rounds(39);
        assert!(!d.draining());
        d.rounds(1);
        assert_eq!(d.c.phase, Phase::Drain { cause: Cause::Clock, read: false, reset: false });
        assert_eq!(d.c.window(), BDP);
        d.rounds(1);
        assert_eq!(d.c.window(), BDP);
        d.round(ROUND_BYTES, LEAST * 5 / 4, false);
        assert!(matches!(d.c.phase, Phase::Hold { .. }));
        assert_eq!(d.c.window(), 2 * BDP);
    }

    /// A smoothed round trip over (g + 1) × the least drains at once, before the clock; at (g + 1) × it does not:
    /// 3 × at g = 2, 4 × at g = 3, so the cap's own round trip of g × the least never sounds it.
    #[test]
    fn the_alarm_drains_at_once() {
        for (gain, edge) in [(2.0, 3 * LEAST), (3.0, 4 * LEAST)] {
            let mut d = Drive::new(gain);
            d.rounds(2);
            d.round_smoothed(ROUND_BYTES, LEAST, false, edge);
            assert!(!d.draining(), "g = {gain}");
            d.round_smoothed(ROUND_BYTES, LEAST, false, edge + Duration::from_micros(1));
            assert_eq!(d.c.phase, Phase::Drain { cause: Cause::Alarm, read: false, reset: false }, "g = {gain}");
        }
    }

    fn drained_once(d: &mut Drive, read_sample: Duration, read_bytes: u64) {
        d.rounds(40);
        d.rounds(1);
        d.round(read_bytes, read_sample, false);
    }

    /// A read round over 1.25 × the least resets the filter to that round's rate and reads one more round at it.
    #[test]
    fn a_failed_reading_resets_the_rate_and_reads_again() {
        let mut d = Drive::new(2.0);
        let late = LEAST * 3 / 2;
        drained_once(&mut d, late, ROUND_BYTES * 3);
        assert_eq!(d.c.phase, Phase::Drain { cause: Cause::Clock, read: true, reset: true });
        assert_eq!(d.c.rates, [3.0 * ROUND_BYTES as f64 / late.as_secs_f64()]);
        assert_eq!(d.c.window(), 2 * BDP);
        d.round(ROUND_BYTES, LEAST, false);
        assert!(matches!(d.c.phase, Phase::Hold { .. }));
    }

    /// Two failed readings in a row let go for the controller's life: the window is Cubic's, and no drain follows.
    #[test]
    fn two_failed_readings_let_go_for_good() {
        let mut d = Drive::new(2.0);
        let late = LEAST * 3 / 2;
        drained_once(&mut d, late, ROUND_BYTES);
        d.round(ROUND_BYTES, late, false);
        assert_eq!(d.c.phase, Phase::LetGo);
        assert_eq!(d.c.window(), d.c.inner.window());
        for _ in 0..100 {
            d.round_smoothed(ROUND_BYTES, LEAST, false, 10 * LEAST);
        }
        assert_eq!(d.c.phase, Phase::LetGo);
    }

    /// With no rate measured there is nothing to drain to: an alarm before the first round's rate starts no drain.
    #[test]
    fn no_drain_before_a_rate() {
        let (mut c, now) = cap(2.0);
        c.note_ack(now, now - LEAST, 0, false, 4 * LEAST, LEAST);
        c.note_end_acks(now);
        assert!(matches!(c.phase, Phase::Hold { .. }));
    }

    /// An acknowledgement of a packet sent before the round began does not end it.
    #[test]
    fn an_older_packet_does_not_end_the_round() {
        let mut d = Drive::new(2.0);
        d.rounds(1);
        let later = d.now + LEAST / 2;
        d.c.note_ack(later, later - LEAST, ROUND_BYTES, false, LEAST, LEAST);
        d.c.note_end_acks(later);
        assert_eq!(d.c.rates.len(), 1);
    }
}
