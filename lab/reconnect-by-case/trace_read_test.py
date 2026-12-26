#!/usr/bin/env python3
import unittest

import trace_read as tr


def line(t, text):
    return (t, f"2026-12-26T00:00:00Z TRACE {text}")


class Estimator(unittest.TestCase):
    def test_one_sample_across_a_5_s_outage_lifts_a_30_ms_smoothed_rtt_to_about_650_ms(self):
        """As quinn's RttEstimator: a first sample sets smoothed, a later one weighs 1/8 less its capped ACK delay."""
        rtt = tr.Rtt()
        rtt.update(0, 0.030)
        rtt.update(0.025, 5.031)
        self.assertAlmostEqual(rtt.smoothed, (7 * 0.030 + 5.006) / 8)

    def test_a_migration_to_another_address_starts_a_new_estimator_and_a_port_change_keeps_it(self):
        """The trace's samples follow the path: kept on a port change, new on another address (PathData::new)."""
        def after(remote):
            stream = [line(0.0, "got Initial packet (51 bytes) from [::ffff:10.1.0.2]:5000 using id a"),
                      line(0.1, "send{space=Data pn=1}: x"),
                      line(0.13, "recv{space=Data pn=1}: quinn_proto::connection: got frame Ack(Ack { largest: 1, delay: 0,"),
                      line(5.0, "send{space=Data pn=2}: x"),
                      line(5.1, f"recv{{space=Data pn=2}}: quinn_proto::connection: migration initiated remote={remote}"),
                      line(5.2, "recv{space=Data pn=3}: quinn_proto::connection: got frame Ack(Ack { largest: 2, delay: 0,")]
            return [v for _, k, v in tr.connection_events(stream) if k == "sample"][-1][1]
        self.assertAlmostEqual(after("[::ffff:10.2.0.2]:6000"), 0.2)
        self.assertAlmostEqual(after("[::ffff:10.1.0.2]:6000"), (7 * 0.03 + 0.2) / 8)

    def test_the_trace_s_ack_delay_of_625501_is_capped_at_25_ms_so_the_outage_lifts_smoothed_rtt(self):
        """Through connection_events, the trace's `delay: 625501` (5.004 s) is capped at max_ack_delay as mod.rs 1542 does:
        uncapped, the sample would lose the outage and smoothed would stay near 30 ms."""
        stream = [line(0.0, "got Initial packet (51 bytes) from [::ffff:10.1.0.2]:5000 using id a"),
                  line(0.1, "send{space=Data pn=1}: x"),
                  line(0.13, "recv{space=Data pn=1}: quinn_proto::connection: got frame Ack(Ack { largest: 1, delay: 0,"),
                  line(0.2, "send{space=Data pn=2}: x"),
                  line(5.23, "recv{space=Data pn=2}: quinn_proto::connection: got frame Ack(Ack { largest: 2, delay: 625501,")]
        smoothed = [v for _, k, v in tr.connection_events(stream) if k == "sample"][-1][1]
        self.assertAlmostEqual(smoothed, (7 * 0.03 + 5.03 - 0.025) / 8)



class Change(unittest.TestCase):
    def test_wifi_s_return_is_the_change_as_both_down_is_and_a_later_step_is_not(self):
        start = "1000000000\t5\tstart appears E-os fill settle_ms=0\n"
        back = [start, "2500000000\t6\twifi_appears\n", "7500000000\t7\tcell_default_removed\n"]
        down = [start, "3000000000\t6\tboth_down\n", "8000000000\t7\tcell_back\n"]
        self.assertEqual(tr.change_at(back), 2.5)
        self.assertEqual(tr.change_at(down), 3.0)

    def test_a_wait_is_the_longest_gap_from_the_change_less_the_longest_before(self):
        self.assertAlmostEqual(tr.added_wait([0.0, 0.24, 0.48, 0.72, 1.20, 1.44], 0.50), 0.48 - 0.24)


class AfterMove(unittest.TestCase):
    def test_bytes_count_from_the_migration_not_from_the_change_and_only_inside_each_window(self):
        events = [(9.9, "sent", 1000), (10.01, "sent", 50), (10.02, "migration", "remote=[::ffff:10.1.0.2]:5"), (10.03, "sent", 100),
                  (10.06, "validated", ""), (10.07, "pacing", ""), (10.20, "sent", 10), (10.40, "sent", 1)]
        row = tr.after_move(events, 10.0)
        self.assertEqual((row["migration_ms"], row["validated_ms"], row["pacing_in_0.3s"]), (20.0, 40.0, 1))
        self.assertEqual((row["bytes_in_0.1s"], row["bytes_in_0.2s"], row["bytes_in_0.3s"]), (100, 110, 110))


if __name__ == "__main__":
    unittest.main()
