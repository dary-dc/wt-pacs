import unittest

import summary


def row(tap, step_tap=(), keys=(), step_waits=()):
    return {"label": "release g1 200 1", "n": 50, "step_ms": 200, "cached_all": True, "errors": [], "refills": [{}, {"per_s": 9, "decode_ms": [100]}],
            "cine": [{"i": 0, "tick": 0, "end": 5}, {"i": 2, "tick": 460, "end": 470}], "tap": list(tap), "step_tap": list(step_tap),
            "keys": list(keys), "step_waits": list(step_waits), "link_frames": 0}


class Counts(unittest.TestCase):
    def test_a_tick_fired_over_50_ms_past_its_due_is_counted_late_and_its_worst_kept(self):
        r = summary.run(row([{"k": "tick", "t": 0, "due": 0}, {"k": "tick", "t": 260, "due": 200}, {"k": "tick", "t": 450, "due": 400}]))
        self.assertEqual((r["clock_late"], r["clock_worst_ms"]), (1, 60))

    def test_a_late_step_counts_as_owed_only_when_its_frame_landed_after_its_key(self):
        keys = [{"i": 1, "t": 100}, {"i": 2, "t": 300}, {"i": 3, "t": 500}]
        landed = [{"k": "in", "i": 1, "t": 90, "stamps": {}}, {"k": "in", "i": 2, "t": 380, "stamps": {}}, {"k": "in", "i": 3, "t": 520, "stamps": {}}]
        r = summary.run(row([], landed, keys, [80, 90, 20]))
        self.assertEqual(r["steps_late_owed"], 1)

    def test_rows_without_the_clock_or_the_steps_tap_read_as_none_late(self):
        r = summary.run({k: v for k, v in row([]).items() if k not in ("step_tap", "keys")})
        self.assertEqual((r["clock_late"], r["steps_late_owed"]), (0, 0))


if __name__ == "__main__":
    unittest.main()
