#!/usr/bin/env python3
import unittest

from floor import INITIAL_WINDOW, cell_floors, link_floor, repair_rounds, sender_floor, slow_start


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

    def test_a_warm_sender_on_a_lossy_link_pays_the_last_flight_s_repair_round(self):
        """1 MB at 20 Mbit/s, 40 ms, 1 % loss: the link's floor plus one round trip times P(a loss in the last flight)."""
        bps, rtt, loss = 20e6, 0.04, 0.01
        repair = rtt * repair_rounds(100_000 // 1200 + 1, loss)
        self.assertGreater(repair, 0.02)
        self.assertAlmostEqual(sender_floor(1_000_000, bps, rtt, loss), link_floor(1_000_000, bps, rtt, loss) + repair)

    def test_each_column_s_new_window_starts_from_its_own_controller_s_initial_window(self):
        """X on DEEP103: before ranked streams Cubic grows from 12 000 B, after them BBR starts at quinn's 240 000 B."""
        self.assertEqual(INITIAL_WINDOW["cubic-restart"], 12_000)
        self.assertEqual(INITIAL_WINDOW["bbr"], 240_000)
        floors = cell_floors(2_148_203, "DEEP103", "new", "quic")
        self.assertEqual([floors[c][0] for c in ("before", "after")], ["cubic-restart", "bbr"])
        self.assertAlmostEqual(floors["after"][1], slow_start(2_148_203, 103e6, 0.046, 240_000))
        self.assertLess(floors["after"][1] + 0.1, floors["before"][1])

    def test_a_tcp_cell_restarts_from_linux_s_initial_window(self):
        """A WebSocket ask after a silence: the restarted floor grows from 14 480 B, not QUIC's 12 000."""
        sender, _, restart = cell_floors(2_123_432, "path@146", "idle", "tcp")["before"]
        self.assertEqual(sender, "tcp")
        self.assertAlmostEqual(restart, slow_start(2_123_432, 53e6, 0.146, 14_480))


if __name__ == "__main__":
    unittest.main()
