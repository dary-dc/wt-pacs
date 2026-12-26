import unittest

from port_wait_read import cells, verdict


def row(join, rnd, waits, count=None, runtime="iOS-26-2"):
    rows = [[kind, i, ms, 0] for i, ms in enumerate(waits) for kind in ("ask", "frame")]
    phases = [{"name": "warm", "rows": [["ask", 0, 99.0, 0]]}, {"name": "idle", "rows": rows}]
    return {"runtime": runtime, "round": rnd, "join": join, "result": {"page": {"count": count or len(waits), "phases": phases}}}


class PortWaitReadTest(unittest.TestCase):
    def test_a_round_gives_one_median_per_kind_and_the_warm_phase_none(self):
        """Each round's waits become one median per kind; the warm phase's rows are never counted."""
        by, misses = cells([row("port", 1, [1.0, 2.0, 9.0]), row("port", 2, [3.0, 3.0, 3.0])])
        self.assertEqual((by[("iOS-26-2", "idle", "frame", "port")], misses), ([2.0, 3.0], []))
        self.assertNotIn(("iOS-26-2", "warm", "ask", "port"), by)

    def test_a_lost_message_and_a_timeout_are_misses(self):
        """A phase short of its count, and a visit with no page result, are each named as a miss."""
        timeout = {"runtime": "iOS-26-2", "round": 1, "join": "page", "result": "timeout"}
        _, misses = cells([row("port", 1, [1.0, 2.0], count=3), timeout])
        self.assertEqual(len(misses), 3)

    def test_the_port_is_beyond_noise_only_past_the_widest_spread_and_the_floor(self):
        """An excess counts only when it passes both the floor and either arm's spread of round medians."""
        by = {("r", "idle", "frame", "port"): [3.0, 3.2, 3.1], ("r", "idle", "frame", "page"): [1.0, 1.1, 1.2]}
        self.assertEqual(verdict(by, "r", "idle", "frame"), {"excess": 2.0, "noise": 0.5, "beyond": True})
        by[("r", "idle", "frame", "page")] = [0.0, 1.1, 2.5]
        self.assertFalse(verdict(by, "r", "idle", "frame")["beyond"])
        by[("r", "idle", "frame", "port")] = [1.4, 1.5, 1.4]
        by[("r", "idle", "frame", "page")] = [1.0, 1.1, 1.0]
        self.assertFalse(verdict(by, "r", "idle", "frame")["beyond"])


if __name__ == "__main__":
    unittest.main()
