"""Probe arms on the patched crate (delivery-rate-sample.patch applied): d the ack interval alone; g the draft's
`RS.interval < C.min_rtt` rejection (quinn's RttEstimator::min); e one sample per ACK, the newest packet's (the draft's
GenerateRateSample). Usage: python3 -I arms.py ARM CRATE_DIR"""
import pathlib, sys
arm, crate = sys.argv[1], pathlib.Path(sys.argv[2])
bw = crate / "src/congestion/bbr/bw_estimation.rs"
mod = crate / "src/congestion/bbr/mod.rs"
def sub(path, a, b):
    s = path.read_text()
    assert s.count(a) == 1, (arm, a)
    path.write_text(s.replace(a, b))
if arm == "d":
    sub(bw, "send_elapsed.max(ack_elapsed),", "ack_elapsed,")
elif arm == "g":
    sub(bw, "        app_limited: bool,\n    ) {\n        self.total_acked += bytes;",
            "        app_limited: bool,\n        min_rtt: Duration,\n    ) {\n        self.total_acked += bytes;")
    sub(bw, "        if !app_limited && self.max_filter.get() < bandwidth {",
            "        if send_elapsed.max(ack_elapsed) < min_rtt {\n            return;\n        }\n        if !app_limited && self.max_filter.get() < bandwidth {")
    s = bw.read_text(); bw.write_text(s.replace("MTU, 0, false);", "MTU, 0, false, Duration::ZERO);"))
    sub(mod, ".on_ack(now, sent, bytes, self.round_count, app_limited);",
             ".on_ack(now, sent, bytes, self.round_count, app_limited, rtt.min());")
elif arm == "e":
    sub(bw, "    acked_at_last_window: u64,\n}", "    acked_at_last_window: u64,\n    pending: Option<(u64, u64, bool)>,\n}")
    sub(bw, "        if !app_limited && self.max_filter.get() < bandwidth {\n            self.max_filter.update_max(round, bandwidth);\n        }",
            "        self.pending = Some((bandwidth, round, app_limited));")
    sub(bw, "        self.acked_at_last_window = self.total_acked;",
            "        self.acked_at_last_window = self.total_acked;\n        if let Some((bandwidth, round, app_limited)) = self.pending.take() {\n            if !app_limited && self.max_filter.get() < bandwidth {\n                self.max_filter.update_max(round, bandwidth);\n            }\n        }")
else:
    sys.exit(f"no arm {arm}")
