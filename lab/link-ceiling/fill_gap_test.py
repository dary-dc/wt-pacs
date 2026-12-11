#!/usr/bin/env python3
import math
import unittest

from fill_gap import cubic_fill, goodput
from floor import sender_floor

SIZE, BPS, RTT = 34_277_351, 53e6, 0.117


class FillGap(unittest.TestCase):
    def test_with_no_loss_the_model_is_floor_py_s_new_window_floor(self):
        """A queue nothing overflows leaves slow start alone: the parts sum to floor.py's figure within 10 ms."""
        parts = cubic_fill(SIZE, BPS, RTT, math.inf, 12_000)
        self.assertEqual(parts["repair"] + parts["below"] + parts["tail"], 0)
        self.assertAlmostEqual(sum(parts.values()), sender_floor(SIZE, BPS, RTT, 0, "new", 12_000), delta=0.010)

    def test_a_queue_that_overflows_costs_repair_and_time_below_the_cap(self):
        """With no buffer, slow start's overshoot is lost and re-sent, and Cubic's 0.7 cut leaves the link idle."""
        parts = cubic_fill(SIZE, BPS, RTT, 0, 12_000)
        self.assertGreater(parts["repair"], 0)
        self.assertGreater(parts["below"], 0.5)

    def test_the_bytes_part_is_the_transfer_at_the_rate(self):
        """Repairs are counted apart, so the bytes part is the payload once."""
        self.assertAlmostEqual(cubic_fill(SIZE, BPS, RTT, 0, 12_000)["bytes"], SIZE * 8 / BPS)

    def test_headers_leave_less_than_the_tool_s_payload_rate_and_larger_datagrams_more(self):
        """40 B a 1 200 B datagram is 3.3 % off the tool's 52.95 Mbit/s; 1 452 B datagrams carry more."""
        self.assertAlmostEqual(goodput(1200, 40, False), 52.95e6 * 1160 / 1200)
        self.assertGreater(goodput(1452, 30, True), goodput(1200, 40, True))


if __name__ == "__main__":
    unittest.main()
