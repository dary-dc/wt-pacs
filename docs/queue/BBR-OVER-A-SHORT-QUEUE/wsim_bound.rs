//! The server's `bbr-bound` (server/src/transport/loss_bound.rs at claude/ordered-list-only 457c6c401b), its rules
//! unchanged, for the model; `by_delivered` sets a lossy round's bound from the bytes it delivered, not from in-flight;
//! `additive` regrows it one packet a clean round instead of 1, 2, 4….
use super::paths::RttEstimator;
use crate::congestion::{BbrConfig, BbrState, Controller, ControllerFactory, ControllerMetrics};
use std::any::Any;
use std::collections::VecDeque;
use std::sync::Arc;
use std::time::{Duration, Instant};

const LOSS_THRESH: f64 = 0.02;
const BETA: f64 = 0.7;
const HEADROOM: f64 = 0.85;
const ROUNDS: usize = 10;
const MIN_PACKETS: u64 = 4;

pub(super) struct LossBound {
    inner: Box<dyn Controller>,
    by_delivered: bool,
    additive: bool,
    mtu: u16,
    min_rtt: Duration,
    in_flight: u64,
    round_start: Option<Instant>,
    round_ends: bool,
    round_delivered: u64,
    round_lost: u64,
    round_app_limited: bool,
    rates: VecDeque<f64>,
    inflight_hi: Option<u64>,
    growth: u64,
}

impl LossBound {
    pub(super) fn new(now: Instant, mtu: u16, by_delivered: bool, additive: bool) -> Self {
        Self {
            inner: Arc::new(BbrConfig::default()).build(now, mtu),
            by_delivered,
            additive,
            mtu,
            min_rtt: Duration::ZERO,
            in_flight: 0,
            round_start: None,
            round_ends: false,
            round_delivered: 0,
            round_lost: 0,
            round_app_limited: false,
            rates: VecDeque::with_capacity(ROUNDS),
            inflight_hi: None,
            growth: 1,
        }
    }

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
            let held = if self.by_delivered { self.round_delivered } else { self.in_flight };
            self.inflight_hi = Some(held.max(floor));
            self.growth = 1;
        } else if let Some(hi) = self.inflight_hi {
            self.inflight_hi = Some(hi.saturating_add(self.growth.saturating_mul(u64::from(self.mtu))));
            if !self.additive {
                self.growth = self.growth.saturating_mul(2);
            }
        }
        self.round_start = Some(now);
        self.round_delivered = 0;
        self.round_lost = 0;
        self.round_app_limited = false;
    }

    fn bdp(&self) -> f64 {
        self.rates.iter().copied().fold(0.0, f64::max) * self.min_rtt.as_secs_f64()
    }

    fn floor(&self) -> u64 {
        MIN_PACKETS * u64::from(self.mtu)
    }

    fn cap(&self) -> Option<u64> {
        let hi = self.inflight_hi?;
        Some(((HEADROOM * hi as f64) as u64).max(self.floor()))
    }
}

impl Controller for LossBound {
    fn on_sent(&mut self, now: Instant, bytes: u64, last_packet_number: u64) {
        self.inner.on_sent(now, bytes, last_packet_number);
    }

    fn on_ack(&mut self, now: Instant, sent: Instant, bytes: u64, app_limited: bool, rtt: &RttEstimator) {
        self.note_ack(now, sent, bytes, app_limited, rtt.min());
        self.inner.on_ack(now, sent, bytes, app_limited, rtt);
    }

    fn on_end_acks(&mut self, now: Instant, in_flight: u64, app_limited: bool, largest: Option<u64>) {
        self.in_flight = in_flight;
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
            by_delivered: self.by_delivered,
            additive: self.additive,
            mtu: self.mtu,
            min_rtt: self.min_rtt,
            in_flight: self.in_flight,
            round_start: self.round_start,
            round_ends: self.round_ends,
            round_delivered: self.round_delivered,
            round_lost: self.round_lost,
            round_app_limited: self.round_app_limited,
            rates: self.rates.clone(),
            inflight_hi: self.inflight_hi,
            growth: self.growth,
        })
    }

    fn initial_window(&self) -> u64 {
        self.inner.initial_window()
    }

    fn into_any(self: Box<Self>) -> Box<dyn Any> {
        self
    }

    fn bbr_state(&self) -> Option<BbrState> {
        self.inner.bbr_state()
    }
}
