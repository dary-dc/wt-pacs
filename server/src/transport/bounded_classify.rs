//! Lab only: `cubic-restart` that skips the cut on a loss that met no queue, while the round has
//! lost no more than 2 % of what was in flight when it began. docs/transport/evidence/candidate-on-a-relay.md

use quinn_proto::RttEstimator;
use std::any::Any;
use std::sync::Arc;
use std::time::{Duration, Instant};
use wtransport::quinn::congestion::{Controller, ControllerFactory, ControllerMetrics};

/// draft-ietf-ccwg-bbr-04's `BBR.LossThresh`.
const LOSS_THRESH: f64 = 0.02;

/// RFC 9406 §4.2's `RttThresh`: an eighth of the minimum RTT, clamped to 4–16 ms.
fn queue_threshold(min_rtt: Duration) -> Duration {
    (min_rtt / 8).clamp(Duration::from_millis(4), Duration::from_millis(16))
}

pub struct BoundedClassify {
    inner: Box<dyn Controller>,
    /// `now − sent` of the last packet acknowledged: the queue the next declared loss met.
    rtt_latest: Duration,
    min_rtt: Duration,
    /// A round ends with the first acknowledgement of a packet sent after it began.
    round_start: Option<Instant>,
    round_ends: bool,
    round_in_flight: u64,
    round_lost: u64,
}

impl BoundedClassify {
    fn new(inner: Box<dyn Controller>) -> Self {
        Self {
            inner,
            rtt_latest: Duration::ZERO,
            min_rtt: Duration::ZERO,
            round_start: None,
            round_ends: false,
            round_in_flight: 0,
            round_lost: 0,
        }
    }

    /// `RttEstimator` cannot be built outside quinn, so this is the seam the tests drive.
    fn note_ack(&mut self, now: Instant, sent: Instant, min_rtt: Duration) {
        self.rtt_latest = now.saturating_duration_since(sent);
        self.min_rtt = min_rtt;
        if self.round_start.is_none_or(|start| sent >= start) {
            self.round_ends = true;
        }
    }

    fn note_end_acks(&mut self, now: Instant, in_flight: u64) {
        if std::mem::take(&mut self.round_ends) {
            self.round_start = Some(now);
            self.round_in_flight = in_flight;
            self.round_lost = 0;
        }
    }

    fn met_no_queue(&self) -> bool {
        !self.min_rtt.is_zero() && self.rtt_latest < self.min_rtt + queue_threshold(self.min_rtt)
    }

    /// draft-ietf-ccwg-bbr-04 §5.5.10.2's `RS.lost > RS.tx_in_flight * BBR.LossThresh`, the round's first packet as P.
    fn round_over_bound(&self) -> bool {
        self.round_lost as f64 > self.round_in_flight as f64 * LOSS_THRESH
    }

    #[cfg(test)]
    pub fn into_inner(self) -> Box<dyn Controller> {
        self.inner
    }
}

impl Controller for BoundedClassify {
    fn on_sent(&mut self, now: Instant, bytes: u64, last_packet_number: u64) {
        self.inner.on_sent(now, bytes, last_packet_number);
    }

    fn on_ack(&mut self, now: Instant, sent: Instant, bytes: u64, app_limited: bool, rtt: &RttEstimator) {
        self.note_ack(now, sent, rtt.min());
        self.inner.on_ack(now, sent, bytes, app_limited, rtt);
    }

    fn on_end_acks(&mut self, now: Instant, in_flight: u64, app_limited: bool, largest: Option<u64>) {
        self.note_end_acks(now, in_flight);
        self.inner.on_end_acks(now, in_flight, app_limited, largest);
    }

    /// quinn reports an ECN CE mark as an event with no bytes lost; it and persistent congestion always cut.
    fn on_congestion_event(&mut self, now: Instant, sent: Instant, persistent: bool, lost_bytes: u64) {
        self.round_lost += lost_bytes;
        if !persistent && lost_bytes > 0 && self.met_no_queue() && !self.round_over_bound() {
            return;
        }
        self.inner.on_congestion_event(now, sent, persistent, lost_bytes);
    }

    fn on_mtu_update(&mut self, new_mtu: u16) {
        self.inner.on_mtu_update(new_mtu);
    }

    fn window(&self) -> u64 {
        self.inner.window()
    }

    fn metrics(&self) -> ControllerMetrics {
        self.inner.metrics()
    }

    fn clone_box(&self) -> Box<dyn Controller> {
        Box::new(Self {
            inner: self.inner.clone_box(),
            rtt_latest: self.rtt_latest,
            min_rtt: self.min_rtt,
            round_start: self.round_start,
            round_ends: self.round_ends,
            round_in_flight: self.round_in_flight,
            round_lost: self.round_lost,
        })
    }

    fn initial_window(&self) -> u64 {
        self.inner.initial_window()
    }

    fn into_any(self: Box<Self>) -> Box<dyn Any> {
        self
    }
}

pub struct BoundedClassifyConfig {
    inner: Arc<dyn ControllerFactory + Send + Sync>,
}

impl BoundedClassifyConfig {
    pub fn new(inner: Arc<dyn ControllerFactory + Send + Sync>) -> Self {
        Self { inner }
    }
}

impl ControllerFactory for BoundedClassifyConfig {
    fn build(self: Arc<Self>, now: Instant, current_mtu: u16) -> Box<dyn Controller> {
        Box::new(BoundedClassify::new(Arc::clone(&self.inner).build(now, current_mtu)))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use wtransport::quinn::congestion::{Cubic, CubicConfig};

    const MIN_RTT: Duration = Duration::from_millis(80);
    const NO_QUEUE: Duration = Duration::from_millis(89);
    const QUEUE: Duration = Duration::from_millis(90);
    const PACKET: u64 = 1_200;
    /// 100 packets in flight when the round began, so the bound is 2 packets lost.
    const ROUND_IN_FLIGHT: u64 = 100 * PACKET;

    /// Over quinn's Cubic, which cuts on every loss it is handed, its window well above its floor.
    fn classify() -> BoundedClassify {
        let config = CubicConfig::default();
        let built = Arc::new(BoundedClassifyConfig::new(Arc::new(config))).build(Instant::now(), PACKET as u16);
        *built.into_any().downcast::<BoundedClassify>().expect("a BoundedClassify")
    }

    /// One acknowledgement batch that ends a round with `ROUND_IN_FLIGHT` in flight, its packet having taken `rtt`.
    fn begin_round(c: &mut BoundedClassify, now: Instant, rtt: Duration) {
        c.note_ack(now, now - rtt, MIN_RTT);
        c.note_end_acks(now, ROUND_IN_FLIGHT);
    }

    /// The window after each loss of one packet in turn, all in the round `begin_round` opened.
    fn windows_after_losses(rtt: Duration, losses: usize) -> Vec<u64> {
        let mut c = classify();
        let now = Instant::now() + Duration::from_secs(1);
        begin_round(&mut c, now, rtt);
        (0..losses)
            .map(|_| {
                c.on_congestion_event(now, now, false, PACKET);
                c.window()
            })
            .collect()
    }

    fn initial() -> u64 {
        classify().initial_window()
    }

    /// RFC 9406 §4.2's q*: under min RTT + clamp(min RTT / 8, 4 ms, 16 ms) a loss met no queue and keeps the window.
    #[test]
    fn a_loss_that_met_no_queue_keeps_the_window() {
        assert_eq!(windows_after_losses(NO_QUEUE, 1), [initial()]);
    }

    /// At min RTT + q* or more the loss is congestion and Cubic cuts by RFC 9438's β_cubic = 0.7.
    #[test]
    fn a_loss_behind_a_queue_cuts_by_beta_cubic() {
        assert_eq!(windows_after_losses(QUEUE, 1), [(initial() as f64 * 0.7) as u64]);
    }

    /// q* is an eighth of the minimum RTT, never under 4 ms nor over 16: at 20 ms the bar is 24, at 80 ms 90, at 200 ms 216.
    #[test]
    fn the_threshold_is_rfc_9406s() {
        for (min, under, at) in [(20, 23_900, 24_000), (80, 89_900, 90_000), (200, 215_900, 216_000)] {
            let min = Duration::from_millis(min);
            for (rtt, skips) in [(under, true), (at, false)] {
                let mut c = classify();
                let now = Instant::now() + Duration::from_secs(1);
                c.note_ack(now, now - Duration::from_micros(rtt), min);
                c.note_end_acks(now, ROUND_IN_FLIGHT);
                c.on_congestion_event(now, now, false, PACKET);
                assert_eq!(c.window() == initial(), skips, "min {min:?}, rtt {rtt} µs");
            }
        }
    }

    /// The bound is `lost > 2 % × in flight`: with 100 packets in flight the first two losses skip, the third cuts.
    #[test]
    fn past_two_percent_of_the_round_every_loss_cuts() {
        let cut = (initial() as f64 * 0.7) as u64;
        assert_eq!(windows_after_losses(NO_QUEUE, 3), [initial(), initial(), cut]);
    }

    /// An acknowledgement of a packet sent before the round began does not end it, so the count goes on.
    #[test]
    fn an_older_packet_does_not_end_the_round() {
        let mut c = classify();
        let start = Instant::now() + Duration::from_secs(1);
        begin_round(&mut c, start, NO_QUEUE);
        c.on_congestion_event(start, start, false, 2 * PACKET);
        let later = start + Duration::from_millis(50);
        c.note_ack(later, later - NO_QUEUE, MIN_RTT);
        c.note_end_acks(later, ROUND_IN_FLIGHT);
        c.on_congestion_event(later, later, false, PACKET);
        assert!(c.window() < initial());
    }

    /// The first acknowledgement of a packet sent after the round began ends it, and the next round counts afresh.
    #[test]
    fn a_new_round_resets_the_count() {
        let mut c = classify();
        let start = Instant::now() + Duration::from_secs(1);
        begin_round(&mut c, start, NO_QUEUE);
        c.on_congestion_event(start, start, false, 2 * PACKET);
        let next = start + NO_QUEUE;
        c.note_ack(next, start, MIN_RTT);
        c.note_end_acks(next, ROUND_IN_FLIGHT);
        c.on_congestion_event(next, next, false, 2 * PACKET);
        assert_eq!(c.window(), initial());
    }

    /// Persistent congestion collapses the window whatever the round trip said.
    #[test]
    fn persistent_congestion_always_cuts() {
        let mut c = classify();
        let now = Instant::now() + Duration::from_secs(1);
        begin_round(&mut c, now, NO_QUEUE);
        c.on_congestion_event(now, now, true, PACKET);
        assert!(c.window() < initial());
    }

    /// An ECN CE mark (an event with no bytes lost) always cuts.
    #[test]
    fn a_ce_mark_always_cuts() {
        let mut c = classify();
        let now = Instant::now() + Duration::from_secs(1);
        begin_round(&mut c, now, NO_QUEUE);
        c.on_congestion_event(now, now, false, 0);
        assert!(c.window() < initial());
    }

    /// Before the first RTT sample nothing can be classed, so a loss cuts, even one acknowledged within 4 ms.
    #[test]
    fn no_sample_no_skip() {
        let mut c = classify();
        c.on_congestion_event(Instant::now(), Instant::now(), false, PACKET);
        assert!(c.window() < initial());
        let mut c = classify();
        let now = Instant::now() + Duration::from_secs(1);
        c.note_ack(now, now - Duration::from_millis(1), Duration::ZERO);
        c.note_end_acks(now, ROUND_IN_FLIGHT);
        c.on_congestion_event(now, now, false, PACKET);
        assert!(c.window() < initial());
    }

    /// quinn's `on_end_acks` opens the round the seam opens: with it, the first two losses skip and the third cuts.
    #[test]
    fn on_end_acks_opens_the_round() {
        let mut c = classify();
        let now = Instant::now() + Duration::from_secs(1);
        c.note_ack(now, now - NO_QUEUE, MIN_RTT);
        c.on_end_acks(now, ROUND_IN_FLIGHT, false, None);
        let windows: Vec<u64> = (0..3)
            .map(|_| {
                c.on_congestion_event(now, now, false, PACKET);
                c.window()
            })
            .collect();
        assert_eq!(windows, [initial(), initial(), (initial() as f64 * 0.7) as u64]);
    }

    /// A clone (quinn's, for a migrated path) keeps the round trip and the round: it skips a loss that met no queue,
    /// and after the round's two losses it cuts on the third.
    #[test]
    fn a_clone_keeps_the_round_and_its_losses() {
        let mut c = classify();
        let now = Instant::now() + Duration::from_secs(1);
        begin_round(&mut c, now, NO_QUEUE);
        let mut fresh = c.clone_box();
        fresh.on_congestion_event(now, now, false, PACKET);
        assert_eq!(fresh.window(), initial());
        c.on_congestion_event(now, now, false, 2 * PACKET);
        let mut spent = c.clone_box();
        spent.on_congestion_event(now, now, false, PACKET);
        assert!(spent.window() < initial());
    }

    /// It wraps the controller its factory is given.
    #[test]
    fn it_wraps_the_controller_it_is_given() {
        assert!(classify().into_inner().into_any().downcast::<Cubic>().is_ok());
    }
}
