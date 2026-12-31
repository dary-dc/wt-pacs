use std::fmt::{Debug, Display, Formatter};

use super::min_max::MinMax;
use crate::{Duration, Instant};

#[derive(Clone, Debug, Default)]
pub(crate) struct BandwidthEstimation {
    total_acked: u64,
    prev_total_acked: u64,
    acked_time: Option<Instant>,
    prev_acked_time: Option<Instant>,
    total_sent: u64,
    prev_total_sent: u64,
    sent_time: Option<Instant>,
    prev_sent_time: Option<Instant>,
    max_filter: MinMax,
    acked_at_last_window: u64,
}

impl BandwidthEstimation {
    pub(crate) fn on_sent(&mut self, now: Instant, bytes: u64) {
        self.prev_total_sent = self.total_sent;
        self.total_sent += bytes;
        self.prev_sent_time = self.sent_time;
        self.sent_time = Some(now);
    }

    pub(crate) fn on_ack(
        &mut self,
        now: Instant,
        _sent: Instant,
        bytes: u64,
        round: u64,
        app_limited: bool,
    ) {
        // The packets of one ACK frame share `now`: the ack rate spans frames, not packets.
        if self.acked_time != Some(now) {
            self.prev_total_acked = self.total_acked;
            self.prev_acked_time = self.acked_time;
            self.acked_time = Some(now);
        }
        self.total_acked += bytes;

        let prev_sent_time = match self.prev_sent_time {
            Some(prev_sent_time) => prev_sent_time,
            None => return,
        };

        let send_rate = match self.sent_time {
            Some(sent_time) if sent_time > prev_sent_time => Self::bw_from_delta(
                self.total_sent - self.prev_total_sent,
                sent_time - prev_sent_time,
            )
            .unwrap_or(0),
            _ => u64::MAX, // will take the min of send and ack, so this is just a skip
        };

        let ack_rate = match self.prev_acked_time {
            Some(prev_acked_time) => Self::bw_from_delta(
                self.total_acked - self.prev_total_acked,
                now - prev_acked_time,
            )
            .unwrap_or(0),
            None => 0,
        };

        let bandwidth = send_rate.min(ack_rate);
        if !app_limited && self.max_filter.get() < bandwidth {
            self.max_filter.update_max(round, bandwidth);
        }
    }

    pub(crate) fn bytes_acked_this_window(&self) -> u64 {
        self.total_acked - self.acked_at_last_window
    }

    pub(crate) fn end_acks(&mut self, _current_round: u64, _app_limited: bool) {
        self.acked_at_last_window = self.total_acked;
    }

    pub(crate) fn get_estimate(&self) -> u64 {
        self.max_filter.get()
    }

    pub(crate) const fn bw_from_delta(bytes: u64, delta: Duration) -> Option<u64> {
        let window_duration_ns = delta.as_nanos();
        if window_duration_ns == 0 {
            return None;
        }
        let b_ns = bytes * 1_000_000_000;
        let bytes_per_second = b_ns / (window_duration_ns as u64);
        Some(bytes_per_second)
    }
}

impl Display for BandwidthEstimation {
    fn fmt(&self, f: &mut Formatter<'_>) -> std::fmt::Result {
        write!(
            f,
            "{:.3} MB/s",
            self.get_estimate() as f32 / (1024 * 1024) as f32
        )
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// **ACK frames of two packets at a steady rate estimate that rate**: one packet sent every 100 µs, each frame
    /// acknowledging two at one `now`, gives an estimate within 10 % of 12 MB/s, not half of it.
    #[test]
    fn ack_frames_of_two_packets_estimate_the_steady_rate() {
        const MTU: u64 = 1200;
        const RTT_GAPS: u32 = 100;
        let gap = Duration::from_micros(100);
        let rate = BandwidthEstimation::bw_from_delta(MTU, gap).unwrap();
        let start = Instant::now();
        let mut bw = BandwidthEstimation::default();
        for i in 0..4 * RTT_GAPS {
            let now = start + gap * (i - i % 2);
            bw.on_sent(now, MTU);
            if i > RTT_GAPS && i % 2 == 1 {
                for _ in 0..2 {
                    bw.on_ack(now, now, MTU, 0, false);
                }
                bw.end_acks(0, false);
            }
        }
        let estimate = bw.get_estimate();
        assert!(
            estimate.abs_diff(rate) * 10 <= rate,
            "estimate {estimate} B/s of a steady {rate} B/s"
        );
    }
}
