import unittest

from frames_read import frames, read


def phase(loop, paints):
    return {"name": "wheel", "shown": 3, "longStarts": [], "longGaps": [], "span": 1000.0, "frames": loop,
            "frameGaps": [b - a for a, b in zip(loop, loop[1:])], "paints": paints}


class FramesReadTest(unittest.TestCase):
    def test_a_paint_is_superseded_by_a_later_one_before_the_same_frame(self):
        """Two paints between the same two frames supersede the first; one per frame interval supersedes none."""
        self.assertEqual(frames(phase([0.0, 16.0, 32.0, 48.0], [1.0, 5.0, 20.0, 40.0]))["superseded"], 1)
        self.assertEqual(frames(phase([0.0, 16.0, 32.0, 48.0], [1.0, 20.0, 40.0]))["superseded"], 0)

    def test_a_paint_on_a_frame_lands_before_it(self):
        """A paint stamped at a frame's own time counts as landed before that frame, not after it."""
        self.assertEqual(frames(phase([0.0, 16.0, 32.0], [10.0, 16.0]))["superseded"], 1)

    def test_paints_count_and_gaps(self):
        """The paints' count and their p95 gap are read beside the loop's."""
        r = frames(phase([0.0, 16.0, 32.0], [0.0, 10.0, 40.0]))
        self.assertEqual((r["frames"], r["paints"], r["paint_p95_ms"], r["frame_p95_ms"]), (3, 3, 30.0, 16.0))

    def test_a_page_without_the_view_worker_has_no_paints(self):
        """The empty page's paints are null, not zero."""
        r = frames(phase([0.0, 16.0], None))
        self.assertEqual((r["paints"], r["superseded"]), (None, None))

    def test_a_phase_with_no_paint_counts_zero(self):
        """A view worker that painted nothing in the phase gives zero paints, not null."""
        self.assertEqual(frames(phase([0.0, 16.0], []))["paints"], 0)

    def test_an_unpainted_visit_is_kept_as_missed(self):
        """A visit that never painted is a row of its own, not dropped."""
        rows = read([{"runtime": "iOS-26-2", "round": 1, "arm": "still", "probe": "window", "result": "timeout"}])
        self.assertEqual((rows[0]["phase"], rows[0]["missed"]), ("none", "timeout"))


if __name__ == "__main__":
    unittest.main()
