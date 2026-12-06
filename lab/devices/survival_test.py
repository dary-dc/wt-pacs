#!/usr/bin/env python3
"""survival.py: each derived reading (owed at t0, noticed, back, false re-dial, withheld) from a made-up record, the cells' plans, what a run again skips."""
import json
import tempfile
import unittest
from pathlib import Path

import survival as sv

T0 = 100_000


def sample(at, arrivals=(), refusals=(), resumes=(), withheld=0, fill=None, quality=None):
    return {"at": at, "arrivals": [list(a) for a in arrivals], "refusals": [list(r) for r in refusals], "withheld": withheld,
            "view": {"resumedAt": list(resumes), "closed": None, "inFlight": 0, "recycledAt": []}, "exact": None,
            "have": 0, "fillMs": fill, "quality": quality}


def record(samples, cut=True, held_s=0, events=(), frames=50):
    return {"samples": samples, "t0Page": T0, "heldS": held_s, "cut": cut, "events": list(events), "frames": frames}


class Derived(unittest.TestCase):
    def test_frames_are_owed_only_with_one_arrived_in_the_second_before_t0_and_the_fill_not_whole(self):
        just = [(k, T0 - 500) for k in range(10)]
        self.assertTrue(sv.owed_at(T0, just, 50))
        self.assertFalse(sv.owed_at(T0, [(k, T0 - 1500) for k in range(10)], 50))
        self.assertFalse(sv.owed_at(T0, [(k, T0 - 500) for k in range(50)], 50))

    def test_noticed_is_the_first_resume_after_t0_and_back_the_first_frame_after_it(self):
        r = sv.derived(record([sample(T0 - 100, [(9, T0 - 200)], resumes=[T0 - 50_000]),
                               sample(T0 + 4000, [(10, T0 + 1000), (11, T0 + 3900)], resumes=[T0 - 50_000, T0 + 3000])]))
        self.assertEqual((r["noticedMs"], r["backMs"]), (3000, 3900))
        self.assertEqual(r["resumesAfterT0"], [3000])

    def test_a_refusal_before_any_resume_is_when_it_was_noticed(self):
        r = sv.derived(record([sample(T0 + 9000, refusals=[(12, T0 + 8000, True, False, "lost")])], held_s=60))
        self.assertEqual(r["noticedMs"], 8000)
        self.assertIsNone(r["backMs"])

    def test_back_waits_for_the_link_held_down_whatever_arrives_during_it(self):
        r = sv.derived(record([sample(T0 + 70_000, [(10, T0 + 5000), (11, T0 + 62_000)], resumes=[T0 + 3000])], held_s=60))
        self.assertEqual(r["backMs"], 62_000)

    def test_a_resume_with_no_network_change_before_it_is_a_false_redial_only_where_nothing_was_cut(self):
        s = [sample(T0 + 30_000, resumes=[T0 + 5000, T0 + 20_000])]
        changed = [("connection:cellular", T0 + 15_000)]
        self.assertEqual(sv.derived(record(s, cut=False, events=changed))["falseRedials"], 1)
        self.assertEqual(sv.derived(record(s, cut=False))["falseRedials"], 2)
        self.assertEqual(sv.derived(record(s, cut=True))["falseRedials"], 0)

    def test_withheld_frames_are_those_refused_twice_and_a_first_loss_is_kept_apart(self):
        refusals = [(12, T0 + 8000, True, False, "lost"), (13, T0 + 8000, True, False, "lost"), (12, T0 + 8100, True, True, "lost")]
        r = sv.derived(record([sample(T0 + 9000, refusals=refusals, withheld=1)]))
        self.assertEqual((r["withheld"], r["withheldFrames"], r["failedOnce"]), (1, [12], [12, 13]))

    def test_the_fill_completed_only_when_the_last_sample_says_so(self):
        self.assertFalse(sv.derived(record([sample(T0 + 1, fill=10), sample(T0 + 2)]))["fillCompleted"])
        self.assertTrue(sv.derived(record([sample(T0 + 1), sample(T0 + 2, fill=90_000)]))["fillCompleted"])

    def test_a_pressed_slice_is_timed_lossless_from_the_link_back(self):
        s = [sample(T0 + 5000, quality="waiting"), sample(T0 + 12_000, quality="waiting"), sample(T0 + 14_500, quality="lossless")]
        r = sv.derived(record(s, held_s=11, events=[("press", T0 + 1000)]))
        self.assertEqual(r["losslessAfterHeldMs"], 3500)


class Plan(unittest.TestCase):
    def test_each_outage_runs_twice_in_the_protocols_order(self):
        self.assertEqual([r["length"] for r in sv.runs(["O"])], [60, 10, 300, 300, 10, 60])

    def test_a_radio_comes_back_after_the_outage_and_the_press_falls_inside_it(self):
        self.assertEqual(sv.CELLS["O"]["actions"](60), [(0, "off"), (60, "wifi")])
        self.assertEqual(sv.CELLS["O-press"]["actions"](10), [(0, "off"), (1, "press"), (11, "wifi")])

    def test_four_handovers_twenty_seconds_apart(self):
        self.assertEqual([at for at, _ in sv.CELLS["H3"]["actions"](None)], [0, 20, 40, 60])

    def test_only_the_cells_with_no_cut_count_false_redials(self):
        self.assertEqual({c for c, spec in sv.CELLS.items() if not spec["cut"]}, {"L", "L-doze", "I", "S"})

    def test_a_run_already_in_the_rows_is_not_run_again(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "rows.jsonl").write_text('{"kind": "run", "cell": "O", "run": 0, "ok": true, "owedAtT0": true}\n')
            run = sv.Run(None, None, Path(d), [], None)
            self.assertTrue(run.done("O", 0))
            self.assertFalse(run.done("O", 1))
            self.assertFalse(run.done("H1", 0))

    def test_a_void_run_is_run_again_but_a_run_at_the_fills_end_owes_nothing(self):
        """survival-device.md: a run with nothing owed at t0, or not ok (wipe failed, no trigger), is void and is run again."""
        rows = [{"kind": "run", "cell": "O", "run": 0, "ok": True, "owedAtT0": False},
                {"kind": "run", "cell": "O", "run": 1, "ok": False, "owedAtT0": True},
                {"kind": "run", "cell": "H1", "run": 0, "ok": False, "owedAtT0": None, "failure": "the trigger never came"},
                {"kind": "run", "cell": "H3", "run": 0, "ok": True, "owedAtT0": False},
                {"kind": "run", "cell": "O-press", "run": 0, "ok": True, "owedAtT0": False},
                {"kind": "run", "cell": "I", "run": 0, "ok": True, "owedAtT0": False}]
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            run = sv.Run(None, None, Path(d), [], None)
            self.assertEqual([run.done(r["cell"], r["run"]) for r in rows], [False, False, False, False, True, True])

    def test_a_row_keeps_no_secret(self):
        with tempfile.TemporaryDirectory() as d:
            run = sv.Run(None, None, Path(d), [("FAKESERIAL", "PHONE")], None)
            run.write({"kind": "run", "where": "FAKESERIAL at 192.168.1.7"})
            self.assertEqual(run.rows[-1]["where"], "PHONE at ADDRESS")


if __name__ == "__main__":
    unittest.main()
