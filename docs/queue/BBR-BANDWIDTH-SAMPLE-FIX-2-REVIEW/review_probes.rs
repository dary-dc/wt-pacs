
#[cfg(test)]
mod review_probes {
    use super::*;

    const MTU: u64 = 1200;
    const GAP: Duration = Duration::from_micros(100);
    const ONE_WAY: Duration = Duration::from_millis(5);

    fn link() -> u64 {
        BandwidthEstimation::bw_from_delta(MTU, GAP).unwrap()
    }

    /// **A sender faster than the link estimates the link**: two packets sent per `GAP` (24 MB/s) into a 12 MB/s
    /// link (one packet out per `GAP`), each packet acknowledged on its own, 10 ms base RTT, 40 ms of sends: the
    /// estimate is within 10 % of 12 MB/s, so the ack interval must bind.
    #[test]
    fn a_sender_faster_than_the_link_estimates_the_link() {
        let start = Instant::now();
        let mut bw = BandwidthEstimation::default();
        let n = 800u32;
        let sent: Vec<Instant> = (0..n).map(|p| start + GAP * (p / 2)).collect();
        let mut out = start;
        let acks: Vec<Instant> = sent
            .iter()
            .map(|&s| {
                out = out.max(s + ONE_WAY) + GAP;
                out + ONE_WAY
            })
            .collect();
        let (mut next_send, mut next_ack) = (0usize, 0usize);
        while next_ack < n as usize {
            if next_send < n as usize && sent[next_send] <= acks[next_ack] {
                bw.on_sent(sent[next_send], MTU);
                next_send += 1;
            } else {
                bw.on_ack(acks[next_ack], sent[next_ack], MTU, 0, false);
                bw.end_acks(0, false);
                next_ack += 1;
            }
        }
        let estimate = bw.get_estimate();
        assert!(estimate.abs_diff(link()) * 10 <= link(), "estimate {estimate} B/s of a 12 MB/s link");
    }

    /// **Acknowledgements held for a varying time do not raise the estimate**: one packet per `GAP` at the link's
    /// rate, the receiver acknowledging each, but its acknowledgements leave in batches every 2 ms, alternately aged
    /// 1.8 ms and 0 (a held batch, then a prompt one): the estimate is within 10 % of 12 MB/s, so the send interval must
    /// bind where the ack interval shrinks.
    #[test]
    fn acknowledgements_held_for_a_varying_time_estimate_the_link() {
        let start = Instant::now();
        let mut bw = BandwidthEstimation::default();
        let n = 2000u32;
        let sent: Vec<Instant> = (0..n).map(|p| start + GAP * p).collect();
        let period = Duration::from_millis(2);
        let acks: Vec<Instant> = sent
            .iter()
            .map(|&s| {
                let gen = s + ONE_WAY + GAP - start;
                let k = (gen.as_nanos() / period.as_nanos()) as u32;
                let release = if k % 2 == 0 { period * (k + 1) } else { gen };
                start + release.max(gen) + ONE_WAY
            })
            .collect();
        let mut order: Vec<usize> = (0..n as usize).collect();
        order.sort_by_key(|&i| (acks[i], i));
        let (mut next_send, mut a) = (0usize, 0usize);
        while a < order.len() {
            let i = order[a];
            if next_send < n as usize && sent[next_send] <= acks[i] {
                bw.on_sent(sent[next_send], MTU);
                next_send += 1;
                continue;
            }
            let now = acks[i];
            while a < order.len() && acks[order[a]] == now {
                bw.on_ack(now, sent[order[a]], MTU, 0, false);
                a += 1;
            }
            bw.end_acks(0, false);
        }
        let estimate = bw.get_estimate();
        assert!(estimate.abs_diff(link()) * 10 <= link(), "estimate {estimate} B/s of a 12 MB/s link");
    }
}
