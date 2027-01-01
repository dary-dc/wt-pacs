//! quinn's BBR under BBRv3's loss bound: a round losing over 2 % caps the window at 0.85 of
//! `inflight_hi`, which clean rounds regrow 1, 2, 4… packets at a time. Over the public
//! `Controller` trait, as `restart.rs` is. `docs/transport/transport-conclusions.md` §1, *quinn's BBR against BBRv3*.

use quinn_proto::RttEstimator;
use std::any::Any;
use std::collections::VecDeque;
use std::sync::Arc;
use std::time::{Duration, Instant};
use wtransport::quinn::congestion::{BbrConfig, Controller, ControllerFactory, ControllerMetrics};

const LOSS_THRESH: f64 = 0.02;
/// `inflight_hi`'s floor, in BDPs.
const BETA: f64 = 0.7;
/// The window's share of `inflight_hi` between probes (v3's CRUISE).
const HEADROOM: f64 = 0.85;
/// The bandwidth filter's length, in rounds.
const ROUNDS: usize = 10;
const MIN_PACKETS: u64 = 4;
/// quinn's pacer sends 1.25 windows per smoothed round trip, whatever the controller's pacing rate (`connection/pacing.rs`).
const PACER_GAIN: f64 = 1.25;

pub struct LossBound {
    inner: Box<dyn Controller>,
    mtu: u16,
    min_rtt: Duration,
    srtt: Duration,
    in_flight: u64,
    /// When the last batch of acknowledgements left nothing in flight, until the next send.
    empty_since: Option<Instant>,
    /// A round ends with the first acknowledgement of a packet sent after it began, once it has
    /// delivered the window's floor; it is judged at the end of that acknowledgement's batch.
    round_start: Option<Instant>,
    round_ends: bool,
    round_delivered: u64,
    round_lost: u64,
    round_app_limited: bool,
    /// Bytes per second delivered in each of the last `ROUNDS` rounds that were not app-limited.
    rates: VecDeque<f64>,
    inflight_hi: Option<u64>,
    /// Packets the next clean round adds to `inflight_hi`.
    growth: u64,
    /// The cap of the round begun at a restart from idle, gone when that round ends.
    restart_cap: Option<u64>,
}

impl LossBound {
    fn new(bbr: Arc<BbrConfig>, now: Instant, mtu: u16) -> Self {
        Self {
            inner: bbr.build(now, mtu),
            mtu,
            min_rtt: Duration::ZERO,
            srtt: Duration::ZERO,
            in_flight: 0,
            empty_since: None,
            round_start: None,
            round_ends: false,
            round_delivered: 0,
            round_lost: 0,
            round_app_limited: false,
            rates: VecDeque::with_capacity(ROUNDS),
            inflight_hi: None,
            growth: 1,
            restart_cap: None,
        }
    }

    /// `RttEstimator` cannot be built outside quinn, so this is the seam the rounds are exercised through.
    fn note_ack(&mut self, now: Instant, sent: Instant, bytes: u64, app_limited: bool, min_rtt: Duration) {
        self.min_rtt = min_rtt;
        self.round_delivered += bytes;
        self.round_app_limited |= app_limited;
        match self.round_start {
            None => self.round_start = Some(now),
            Some(start) if sent >= start && self.round_delivered >= self.floor() => self.round_ends = true,
            Some(_) => {}
        }
    }

    fn end_round(&mut self, now: Instant, start: Instant) {
        let elapsed = now.duration_since(start).as_secs_f64();
        if !self.round_app_limited && elapsed > 0.0 {
            if self.rates.len() == ROUNDS {
                self.rates.pop_front();
            }
            self.rates.push_back(self.round_delivered as f64 / elapsed);
        }
        let total = self.round_delivered + self.round_lost;
        if total > 0 && self.round_lost as f64 > LOSS_THRESH * total as f64 {
            let floor = (BETA * self.bdp()) as u64;
            self.inflight_hi = Some(self.in_flight.max(floor));
            self.growth = 1;
        } else if let Some(hi) = self.inflight_hi {
            self.inflight_hi = Some(hi.saturating_add(self.growth.saturating_mul(u64::from(self.mtu))));
            self.growth = self.growth.saturating_mul(2);
        }
        self.restart_cap = None;
        self.round_start = Some(now);
        self.round_delivered = 0;
        self.round_lost = 0;
        self.round_app_limited = false;
    }

    /// BBR's restart from idle under quinn's pacer: for the round it begins, a cap that paces the best rate, and at least
    /// one BDP. `docs/transport/evidence/restart-after-idle.md`.
    fn restart(&mut self, now: Instant) {
        let paced = (self.best_rate() * self.srtt.as_secs_f64() / PACER_GAIN).max(self.bdp()) as u64;
        self.restart_cap = (paced > 0).then_some(paced);
        self.round_start = Some(now);
        self.round_delivered = 0;
        self.round_lost = 0;
        self.round_app_limited = false;
    }

    /// Bytes per second.
    fn best_rate(&self) -> f64 {
        self.rates.iter().copied().fold(0.0, f64::max)
    }

    /// The best rate of the last rounds × the minimum round trip, in bytes; 0 before a round closes.
    fn bdp(&self) -> f64 {
        self.best_rate() * self.min_rtt.as_secs_f64()
    }

    fn floor(&self) -> u64 {
        MIN_PACKETS * u64::from(self.mtu)
    }

    fn cap(&self) -> Option<u64> {
        let loss_cap = self.inflight_hi.map(|hi| (HEADROOM * hi as f64) as u64);
        let cap = loss_cap.into_iter().chain(self.restart_cap).min()?;
        Some(cap.max(self.floor()))
    }
}

impl Controller for LossBound {
    fn on_sent(&mut self, now: Instant, bytes: u64, last_packet_number: u64) {
        if self.empty_since.take().is_some_and(|t| now.duration_since(t) > self.srtt) {
            self.restart(now);
        }
        self.inner.on_sent(now, bytes, last_packet_number);
    }

    fn on_ack(&mut self, now: Instant, sent: Instant, bytes: u64, app_limited: bool, rtt: &RttEstimator) {
        self.srtt = rtt.get();
        self.note_ack(now, sent, bytes, app_limited, rtt.min());
        self.inner.on_ack(now, sent, bytes, app_limited, rtt);
    }

    fn on_end_acks(&mut self, now: Instant, in_flight: u64, app_limited: bool, largest: Option<u64>) {
        self.in_flight = in_flight;
        self.empty_since = if in_flight == 0 { self.empty_since.or(Some(now)) } else { None };
        if let (true, Some(start)) = (std::mem::take(&mut self.round_ends), self.round_start) {
            self.end_round(now, start);
        }
        self.inner.on_end_acks(now, in_flight, app_limited, largest);
    }

    fn on_congestion_event(&mut self, now: Instant, sent: Instant, persistent: bool, lost_bytes: u64) {
        self.round_lost += lost_bytes;
        self.inner.on_congestion_event(now, sent, persistent, lost_bytes);
    }

    fn on_mtu_update(&mut self, new_mtu: u16) {
        self.mtu = new_mtu;
        self.inner.on_mtu_update(new_mtu);
    }

    fn window(&self) -> u64 {
        let window = self.inner.window();
        self.cap().map_or(window, |cap| window.min(cap))
    }

    fn metrics(&self) -> ControllerMetrics {
        let mut m = self.inner.metrics();
        m.congestion_window = self.window();
        m
    }

    fn clone_box(&self) -> Box<dyn Controller> {
        Box::new(Self {
            inner: self.inner.clone_box(),
            mtu: self.mtu,
            min_rtt: self.min_rtt,
            srtt: self.srtt,
            in_flight: self.in_flight,
            empty_since: self.empty_since,
            round_start: self.round_start,
            round_ends: self.round_ends,
            round_delivered: self.round_delivered,
            round_lost: self.round_lost,
            round_app_limited: self.round_app_limited,
            rates: self.rates.clone(),
            inflight_hi: self.inflight_hi,
            growth: self.growth,
            restart_cap: self.restart_cap,
        })
    }

    fn initial_window(&self) -> u64 {
        self.inner.initial_window()
    }

    fn into_any(self: Box<Self>) -> Box<dyn Any> {
        self
    }
}

pub struct LossBoundConfig {
    bbr: Arc<BbrConfig>,
}

impl LossBoundConfig {
    pub fn new(bbr: Arc<BbrConfig>) -> Self {
        Self { bbr }
    }
}

impl ControllerFactory for LossBoundConfig {
    fn build(self: Arc<Self>, now: Instant, current_mtu: u16) -> Box<dyn Controller> {
        Box::new(LossBound::new(Arc::clone(&self.bbr), now, current_mtu))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const MTU: u16 = 1200;
    const PKT: u64 = MTU as u64;
    const RTT: Duration = Duration::from_millis(80);

    fn bound() -> LossBound {
        LossBound::new(Arc::new(BbrConfig::default()), Instant::now(), MTU)
    }

    /// One round trip from `start`: `delivered` packets acknowledged in ten batches, `lost` declared
    /// lost, `in_flight` left at each batch's end. The first nine acknowledge packets sent before
    /// the round, the last one sent at its start, which closes it.
    fn round(b: &mut LossBound, start: Instant, delivered: u64, lost: u64, in_flight: u64) -> Instant {
        b.round_start.get_or_insert(start);
        b.on_congestion_event(start, start, false, lost * PKT);
        let piece = RTT / 10;
        for i in 1..=10u32 {
            let sent = if i == 10 { start } else { start - RTT };
            b.note_ack(start + piece * i, sent, delivered * PKT / 10, false, RTT);
            b.on_end_acks(start + piece * i, in_flight * PKT, false, None);
        }
        start + RTT
    }

    /// With no lossy round the window is BBR's own, whatever else happened.
    #[test]
    fn before_a_lossy_round_the_window_is_bbrs() {
        let mut b = bound();
        let mut now = Instant::now();
        for _ in 0..5 {
            now = round(&mut b, now, 100, 0, 80);
        }
        assert_eq!(b.cap(), None);
        assert_eq!(b.window(), b.inner.window());
    }

    /// A round losing 2 % sets nothing; one losing over 2 % holds the window to 0.85 × the in-flight
    /// it ended with — here above 0.7 × BDP, so the in-flight is `inflight_hi`.
    #[test]
    fn a_round_losing_over_2_percent_sets_the_cap() {
        let mut b = bound();
        let now = round(&mut b, Instant::now(), 98, 2, 80);
        assert_eq!(b.cap(), None, "a 2 % round set the cap");
        round(&mut b, now, 97, 3, 80);
        assert_eq!(b.inflight_hi, Some(80 * PKT));
        let cap = (0.85 * (80 * PKT) as f64) as u64;
        assert_eq!(b.cap(), Some(cap));
        assert!(b.inner.window() > cap, "BBR's own window does not exceed the cap here");
        assert_eq!(b.window(), cap, "the window is not held to the cap");
    }

    /// `inflight_hi` never falls under 0.7 × the path's BDP: 100 packets a round trip is a
    /// 100-packet BDP, so a lossy round ending at 20 in flight still leaves 70.
    #[test]
    fn inflight_hi_is_floored_at_0_7_bdp() {
        let mut b = bound();
        let now = round(&mut b, Instant::now(), 100, 0, 100);
        round(&mut b, now, 90, 10, 20);
        let hi = b.inflight_hi.expect("a lossy round set no cap") as f64;
        assert!((hi / (0.7 * (100 * PKT) as f64) - 1.0).abs() < 0.02, "inflight_hi {hi} is not 0.7 × BDP");
    }

    /// Each clean round after the cap adds 1, 2, 4… packets to `inflight_hi`, and the next lossy
    /// round starts the count again from one.
    #[test]
    fn clean_rounds_regrow_it_1_2_4_packets() {
        let mut b = bound();
        let mut now = round(&mut b, Instant::now(), 90, 10, 50);
        let hi = b.inflight_hi.unwrap();
        let mut added = Vec::new();
        for _ in 0..3 {
            now = round(&mut b, now, 100, 0, 50);
            added.push((b.inflight_hi.unwrap() - hi) / PKT);
        }
        assert_eq!(added, [1, 3, 7]);
        now = round(&mut b, now, 90, 10, 50);
        let hi = b.inflight_hi.unwrap();
        round(&mut b, now, 100, 0, 50);
        assert_eq!(b.inflight_hi.unwrap() - hi, PKT, "a lossy round did not restart the growth");
    }

    /// **One small loss before the first round carries the window's floor does not cap the
    /// window.** The traced first round of a visit (`300-40-l1`, round 8, FIX-B, jump): 1 301 B
    /// delivered, one 46-byte packet lost, 196 956 B in flight when the round's first ack lands.
    #[test]
    fn one_small_loss_in_the_first_round_sets_no_cap() {
        let mut b = bound();
        let t0 = Instant::now();
        let at = |us: u64| t0 + Duration::from_micros(us);
        let min_rtt = Duration::from_micros(40_691);
        b.note_ack(at(41_584), t0, 1_065, false, min_rtt);
        b.on_end_acks(at(41_584), 92, false, None);
        b.note_ack(at(41_665), t0, 46, false, min_rtt);
        b.on_end_acks(at(41_665), 46, false, None);
        b.on_congestion_event(at(60_000), t0, false, 46);
        b.note_ack(at(81_980), at(41_700), 190, false, min_rtt);
        b.on_end_acks(at(81_980), 196_956, false, None);
        assert_eq!(b.cap(), None, "a 46-byte loss capped the window");
        assert_eq!(b.window(), b.inner.window());
    }

    /// A lossy round's `inflight_hi` is the in-flight at the end of the batch that closes it, not
    /// the batch before: 10 packets then, 90 now, over a 70-packet floor.
    #[test]
    fn the_cap_reads_the_in_flight_of_the_closing_batch() {
        let mut b = bound();
        let now = round(&mut b, Instant::now(), 100, 0, 100);
        b.on_congestion_event(now, now, false, 10 * PKT);
        b.note_ack(now + RTT / 2, now - RTT, 50 * PKT, false, RTT);
        b.on_end_acks(now + RTT / 2, 10 * PKT, false, None);
        b.note_ack(now + RTT, now, 40 * PKT, false, RTT);
        b.on_end_acks(now + RTT, 90 * PKT, false, None);
        assert_eq!(b.inflight_hi, Some(90 * PKT));
    }

    /// **A long clean run after one lossy round leaves the window capped, not the server
    /// panicking**: the growth doubles each clean round, and 64 rounds (seconds on a short path)
    /// take `growth × mtu` past `u64`.
    #[test]
    fn a_long_clean_run_after_a_loss_does_not_overflow() {
        let mut b = bound();
        let mut now = round(&mut b, Instant::now(), 97, 3, 80);
        for _ in 0..64 {
            now = round(&mut b, now, 100, 0, 80);
        }
        assert!(b.cap().is_some(), "the cap was lost");
    }

    /// Five rounds of 100 packets a round trip, then nothing in flight from `idle_at`, the smoothed round trip twice the
    /// minimum.
    fn emptied(idle_at: Instant) -> LossBound {
        let mut b = bound();
        let mut now = idle_at - 5 * RTT;
        for _ in 0..5 {
            now = round(&mut b, now, 100, 0, 80);
        }
        b.srtt = 2 * RTT;
        b.on_end_acks(idle_at, 0, true, None);
        b
    }

    /// **The first send after an idle longer than a smoothed round trip caps the window where quinn's pacer sends the
    /// best rate**: 100 packets a round trip × 20 round trips / 1.25 = 1 600 packets, over BBR's window, and a round
    /// begins at it.
    #[test]
    fn a_send_after_an_idle_caps_the_window_at_the_rate() {
        let t = Instant::now();
        let mut b = emptied(t);
        b.srtt = 20 * RTT;
        assert!(b.inner.window() < 1_600 * PKT);
        b.on_sent(t + 21 * RTT, PKT, 1);
        let cap = b.cap().expect("the restart set no cap") as f64;
        assert!((cap / (1_600 * PKT) as f64 - 1.0).abs() < 0.01, "cap {cap} is not 1 600 packets");
        assert_eq!(b.window(), b.inner.window().min(cap as u64));
        assert_eq!(b.round_start, Some(t + 21 * RTT), "the restart began no round");
    }

    /// **Where BBR's window is over the rate's cap, the restart holds the rate's**: 100 packets × 2 / 1.25 = 160 packets.
    #[test]
    fn a_restart_under_bbrs_window_holds_the_rates_cap() {
        let t = Instant::now();
        let mut b = emptied(t);
        assert!(b.inner.window() > 160 * PKT);
        b.on_sent(t + 4 * RTT, PKT, 1);
        assert_eq!(b.window(), 160 * PKT);
    }

    /// **The restart's cap is at least one BDP**: with the smoothed round trip at the minimum, the rate's cap is 80 packets
    /// and the BDP 100.
    #[test]
    fn a_restart_cap_is_at_least_one_bdp() {
        let t = Instant::now();
        let mut b = emptied(t);
        b.srtt = RTT;
        b.on_sent(t + 4 * RTT, PKT, 1);
        let cap = b.cap().expect("the restart set no cap") as f64;
        assert!((cap / (100 * PKT) as f64 - 1.0).abs() < 0.01, "cap {cap} is not one BDP");
    }

    /// **The restart's cap holds for the round it begins only**: when that round ends, the window is BBR's again.
    #[test]
    fn the_restarts_cap_ends_with_its_round() {
        let t = Instant::now();
        let mut b = emptied(t);
        b.on_sent(t + 4 * RTT, PKT, 1);
        assert!(b.cap().is_some());
        round(&mut b, t + 4 * RTT, 100, 0, 80);
        assert_eq!(b.cap(), None, "the restart's cap outlived its round");
        assert_eq!(b.window(), b.inner.window());
    }

    /// **A loss cap smaller than the restart's holds through the restart and after it**: a lossy round leaves
    /// `inflight_hi` at 70 packets (0.85 × 70 under the rate's 160).
    #[test]
    fn a_smaller_loss_cap_holds_through_a_restart() {
        let t = Instant::now();
        let mut b = emptied(t);
        round(&mut b, t, 90, 10, 50);
        b.on_end_acks(t + RTT, 0, true, None);
        let held = b.cap().expect("the lossy round set no cap");
        assert!(held < 160 * PKT);
        b.on_sent(t + 5 * RTT, PKT, 1);
        assert_eq!(b.cap(), Some(held), "the restart's cap replaced a smaller one");
        round(&mut b, t + 5 * RTT, 100, 0, 80);
        assert!(b.cap().is_some_and(|c| c > held), "the loss cap was not kept after the restart");
    }

    /// **The idle is timed from the first batch that left nothing in flight**, not the last.
    #[test]
    fn the_idle_is_timed_from_the_first_empty_batch() {
        let t = Instant::now();
        let mut b = emptied(t);
        b.on_end_acks(t + 2 * RTT, 0, true, None);
        b.on_sent(t + 3 * RTT, PKT, 1);
        assert!(b.cap().is_some(), "an idle of 1.5 smoothed round trips was timed from its last empty batch");
    }

    /// A send within a smoothed round trip of the last acknowledgement is no restart.
    #[test]
    fn a_send_soon_after_emptying_sets_no_cap() {
        let t = Instant::now();
        let mut b = emptied(t);
        b.on_sent(t + RTT, PKT, 1);
        assert_eq!(b.cap(), None);
    }

    /// Before any round has measured a rate, an idle leaves the window BBR's.
    #[test]
    fn an_idle_before_a_rate_sets_no_cap() {
        let mut b = bound();
        let t = Instant::now();
        b.srtt = RTT;
        b.on_end_acks(t, 0, true, None);
        b.on_sent(t + 4 * RTT, PKT, 1);
        assert_eq!(b.cap(), None);
    }
}
