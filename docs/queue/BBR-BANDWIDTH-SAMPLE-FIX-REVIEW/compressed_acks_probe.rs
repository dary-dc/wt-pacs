mod review_compressed {
    use super::*;
    /// Review probe: 12 MB/s, sends paced one per 100 µs (bursts of two at one `now` in arm "pairs"), ACK frames of 2 packets
    /// held by the receiver and released 10 at a time, 10 µs apart, every 2 ms.
    fn run(pairs: bool) -> u64 {
        let gap = Duration::from_micros(100);
        let start = Instant::now();
        let mut bw = BandwidthEstimation::default();
        let mut i: u32 = 0;
        while i < 2000 {
            let t = if pairs { i - i % 2 } else { i };
            bw.on_sent(start + gap * t, 1200);
            if i >= 120 && i % 20 == 19 {
                let base = start + gap * i;
                for f in 0..10u32 {
                    let now = base + Duration::from_micros(10) * f;
                    for _ in 0..2 { bw.on_ack(now, now, 1200, 0, false); }
                    bw.end_acks(0, false);
                }
            }
            i += 1;
        }
        bw.get_estimate()
    }
    #[test]
    fn compressed_acks() {
        println!("REVIEW paced-singles {} B/s, paired-sends {} B/s, link 12000000 B/s", run(false), run(true));
    }
}
