#!/usr/bin/env python3
import unittest

from floor import link_floor, repair_rounds, sender_floor, slow_start


class Floors(unittest.TestCase):
    def test_link_floor_is_one_round_trip_plus_bytes_at_the_rate_loss_leaves(self):
        """1 MB at 80 Mbit/s with 20 % loss over a 50 ms round trip: 0.05 + 8e6 / 64e6 s."""
        self.assertAlmostEqual(link_floor(1_000_000, 80e6, 0.05, 0.2), 0.175)

    def test_a_transfer_inside_the_initial_window_costs_one_round_trip_and_its_bytes(self):
        """6 000 B fit in a 12 000 B window: no slow-start round is added."""
        self.assertAlmostEqual(slow_start(6_000, 10e6, 0.1, 12_000), 0.1 + 6_000 * 8 / 10e6)

    def test_slow_start_adds_a_round_trip_per_doubling_until_the_window_holds_the_bdp(self):
        """BDP 125 000 B (10 Mbit/s, 100 ms): four rounds of 12k, 24k, 48k, 96k, then the 420k left at the rate."""
        size = 600_000
        t = slow_start(size, 10e6, 0.1, 12_000)
        expected = 0.05 + 4 * 0.1 + (size - 180_000) * 8 / 10e6 + 0.05
        self.assertAlmostEqual(t, expected)

    def test_a_large_bdp_link_is_bound_by_round_trips_not_bytes(self):
        """2 MB over 1 Gbit/s and 100 ms: the bytes alone are 16 ms, slow start takes 8 round trips."""
        self.assertGreater(slow_start(2_000_000, 1e9, 0.1, 12_000), 0.8)

    def test_no_loss_no_repair(self):
        """Repair rounds are zero without loss."""
        self.assertEqual(repair_rounds(500, 0.0), 0.0)

    def test_repair_is_about_one_round_when_the_last_flight_surely_loses_one(self):
        """500 packets at 3 %: a loss in the last flight is near certain; its repair rarely loses again."""
        self.assertAlmostEqual(repair_rounds(500, 0.03), 1.0, delta=0.4)
        self.assertGreater(repair_rounds(500, 0.03), 1.0)

    def test_the_sender_floor_is_never_below_the_link_floor(self):
        """Every term the sender adds is a cost, never a gain."""
        for size in (10_000, 464_000, 2_150_000, 23_200_000):
            for bps, rtt, loss in ((90e6, 0.002, 0), (20e6, 0.04, 0.01), (40e6, 0.261, 0.03)):
                self.assertGreaterEqual(sender_floor(size, bps, rtt, loss) + 1e-9, link_floor(size, bps, rtt, loss))


if __name__ == "__main__":
    unittest.main()
