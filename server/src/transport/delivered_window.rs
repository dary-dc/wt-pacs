//! quinn's BBR with its window held to BBR's 2 × BDP, the BDP from the rate a round delivered rather than from
//! quinn's per-acknowledgement samples. Over the public `Controller` trait, as `loss_bound.rs` is.
//! `docs/transport/evidence/the-window-from-the-delivered-rate.md`.

use quinn_proto::RttEstimator;
use std::any::Any;
use std::collections::VecDeque;
use std::sync::Arc;
use std::time::{Duration, Instant};
use wtransport::quinn::congestion::{BbrConfig, Controller, ControllerFactory, ControllerMetrics};

/// BBRv1's `cwnd_gain`.
const CWND_GAIN: f64 = 2.0;
/// The bandwidth filter's length, in rounds.
const ROUNDS: usize = 10;
const MIN_PACKETS: u64 = 4;

pub struct DeliveredWindow {
    inner: Box<dyn Controller>,
    mtu: u16,
    min_rtt: Duration,
    /// A round ends with the first acknowledgement of a packet sent after it began.
    round_start: Option<Instant>,
    round_delivered: u64,
    round_app_limited: bool,
    /// Bytes per second delivered in each of the last `ROUNDS` rounds that were not app-limited.
    rates: VecDeque<f64>,
}

impl DeliveredWindow {
    fn new(bbr: Arc<BbrConfig>, now: Instant, mtu: u16) -> Self {
        Self {
            inner: bbr.build(now, mtu),
            mtu,
            min_rtt: Duration::ZERO,
            round_start: None,
            round_delivered: 0,
            round_app_limited: false,
            rates: VecDeque::with_capacity(ROUNDS),
        }
    }

    /// `RttEstimator` cannot be built outside quinn, so this is the seam the rounds are exercised through.
    fn note_ack(&mut self, now: Instant, sent: Instant, bytes: u64, app_limited: bool, min_rtt: Duration) {
        self.min_rtt = min_rtt;
        self.round_delivered += bytes;
        self.round_app_limited |= app_limited;
        match self.round_start {
            None => self.round_start = Some(now),
            Some(start) if sent >= start => self.end_round(now, start),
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
        self.round_start = Some(now);
        self.round_delivered = 0;
        self.round_app_limited = false;
    }

    /// None until a round has closed.
    fn cap(&self) -> Option<u64> {
        let rate = self.rates.iter().copied().reduce(f64::max)?;
        let bdp = rate * self.min_rtt.as_secs_f64();
        Some(((CWND_GAIN * bdp) as u64).max(MIN_PACKETS * u64::from(self.mtu)))
    }
}

impl Controller for DeliveredWindow {
    fn on_sent(&mut self, now: Instant, bytes: u64, last_packet_number: u64) {
        self.inner.on_sent(now, bytes, last_packet_number);
    }

    fn on_ack(&mut self, now: Instant, sent: Instant, bytes: u64, app_limited: bool, rtt: &RttEstimator) {
        self.note_ack(now, sent, bytes, app_limited, rtt.min());
        self.inner.on_ack(now, sent, bytes, app_limited, rtt);
    }

    fn on_end_acks(&mut self, now: Instant, in_flight: u64, app_limited: bool, largest: Option<u64>) {
        self.inner.on_end_acks(now, in_flight, app_limited, largest);
    }

    fn on_congestion_event(&mut self, now: Instant, sent: Instant, persistent: bool, lost_bytes: u64) {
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
            round_start: self.round_start,
            round_delivered: self.round_delivered,
            round_app_limited: self.round_app_limited,
            rates: self.rates.clone(),
        })
    }

    fn initial_window(&self) -> u64 {
        self.inner.initial_window()
    }

    fn into_any(self: Box<Self>) -> Box<dyn Any> {
        self
    }
}

pub struct DeliveredWindowConfig {
    bbr: Arc<BbrConfig>,
}

impl DeliveredWindowConfig {
    pub fn new(bbr: Arc<BbrConfig>) -> Self {
        Self { bbr }
    }
}

impl ControllerFactory for DeliveredWindowConfig {
    fn build(self: Arc<Self>, now: Instant, current_mtu: u16) -> Box<dyn Controller> {
        Box::new(DeliveredWindow::new(Arc::clone(&self.bbr), now, current_mtu))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const MTU: u16 = 1200;
    const PKT: u64 = MTU as u64;
    const RTT: Duration = Duration::from_millis(150);

    /// BBR's own window starts at 10 MB here, far over any BDP these rounds deliver.
    fn wide() -> DeliveredWindow {
        let mut bbr = BbrConfig::default();
        bbr.initial_window(10_000_000);
        DeliveredWindow::new(Arc::new(bbr), Instant::now(), MTU)
    }

    /// One round trip from `start` delivering `packets`, in ten acknowledgements; the last acknowledges a packet
    /// sent at the round's start, which closes it.
    fn round(w: &mut DeliveredWindow, start: Instant, packets: u64, app_limited: bool) -> Instant {
        w.round_start.get_or_insert(start);
        let piece = RTT / 10;
        for i in 1..=10u32 {
            let sent = if i == 10 { start } else { start - RTT };
            w.note_ack(start + piece * i, sent, packets * PKT / 10, app_limited, RTT);
        }
        start + RTT
    }

    /// Before a round closes the window is BBR's own.
    #[test]
    fn before_a_round_the_window_is_bbrs() {
        let w = wide();
        assert_eq!(w.cap(), None);
        assert_eq!(w.window(), w.inner.window());
    }

    /// A round delivering 100 packets in one 150 ms round trip is a 100-packet BDP: the window is held to 200
    /// packets while BBR's own is 10 MB.
    #[test]
    fn the_window_is_twice_the_delivered_bdp() {
        let mut w = wide();
        round(&mut w, Instant::now(), 100, false);
        assert!(w.inner.window() >= 10_000_000);
        assert_eq!(w.window(), 2 * 100 * PKT);
    }

    /// The best of the last ten rounds sets it; an app-limited round counts for nothing, and a round eleven back is
    /// forgotten.
    #[test]
    fn the_best_of_ten_rounds_not_app_limited() {
        let mut w = wide();
        let mut now = round(&mut w, Instant::now(), 100, false);
        now = round(&mut w, now, 300, true);
        assert_eq!(w.window(), 200 * PKT, "an app-limited round moved the window");
        for _ in 0..10 {
            now = round(&mut w, now, 50, false);
        }
        assert_eq!(w.window(), 100 * PKT, "a round eleven back still holds the window");
    }

    /// A round delivering less than one before it, inside the ten, leaves the window at the earlier round's
    /// 2 × BDP: neither the least round nor the last one sets it.
    #[test]
    fn a_smaller_round_leaves_the_best() {
        let mut w = wide();
        let now = round(&mut w, Instant::now(), 100, false);
        round(&mut w, now, 50, false);
        assert_eq!(w.window(), 200 * PKT);
    }

    /// A round delivering one packet is a 2-packet window, held up to the 4-packet floor.
    #[test]
    fn one_packet_delivered_gives_the_floor() {
        let mut w = wide();
        round(&mut w, Instant::now(), 1, false);
        assert_eq!(w.window(), MIN_PACKETS * PKT);
    }
}
