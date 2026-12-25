"""native_gain.py's reading, on hand-made rows for both kinds of arm."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import native_gain as ng  # noqa: E402

HEAD = "t_us\tevent\tframe\tbytes\tnote\n"


def rust_rows(lines):
    return HEAD + "".join(f"{int(t * 1000)}\t{e}\t{'-' if f is None else f}\t-\t{n}\n" for t, e, f, n in lines)


def read_cycle_rust(loss_wait):
    """A paced reader, frames 0..8 then the jump to 40..42, Wi-Fi lost at 7900 ms and back at 19900 ms."""
    lines = [(0, "dial", None, "conn=0")]
    for i in range(9):
        lines += [(i * 1000 + 1000, "due", i, ""), (i * 1000, "ask", i, "")]
        lines.append((i * 1000 + (50 if i < 8 else loss_wait), "last_byte", i, ""))
    lines += [(7900, "switch", None, "off"), (8000 + loss_wait, "dial", None, "conn=1")]
    j = 8000 + loss_wait
    lines += [(j, "jump", 40, ""), (j, "due", 40, ""), (j, "ask", 40, ""), (j + 80, "last_byte", 40, "")]
    for k, i in enumerate((41, 42), 1):
        lines += [(j + k * 1000, "ask", i, ""), (j + k * 1000 + 1000, "due", i, ""), (j + k * 1000 + 40, "last_byte", i, "")]
    lines.append((19900, "switch", None, "on"))
    return rust_rows(lines)


class Reading(unittest.TestCase):
    def test_a_loss_adds_the_longest_gap_over_it_less_the_usual_gap_before(self):
        """Frames every 1000 ms; frame 8 whole 400 ms after its ask instead of 50: the loss adds 350 ms."""
        t = ng.from_rust(ng.rust_events_text(read_cycle_rust(400)))
        m = ng.moments(t, "read")
        self.assertEqual(m["usual"], 1000)
        self.assertEqual(m["loss_read"], 350)
        self.assertEqual(m["loss_after_ask"], 900)

    def test_the_jump_is_timed_from_its_own_ask_and_is_not_counted_late(self):
        """Frame 40 is due at the jump and whole 80 ms later: its wait is 80 ms and no frame is late."""
        m = ng.moments(ng.from_rust(ng.rust_events_text(read_cycle_rust(400))), "read")
        self.assertEqual(m["jump"], 80)
        self.assertEqual((m["late"], m["late_ms"]), (0, 0))

    def test_a_frame_whole_after_its_due_time_is_late_by_the_difference(self):
        """Frame 8 whole 1300 ms after its ask, due 1000 ms after it: one frame late by 300 ms."""
        m = ng.moments(ng.from_rust(ng.rust_events_text(read_cycle_rust(1300))), "read")
        self.assertEqual((m["late"], m["late_ms"]), (1, 300))

    def test_the_page_and_the_client_are_read_by_one_rule(self):
        """The same arrivals as the page's result give the same moments as the client's rows."""
        rust = ng.moments(ng.from_rust(ng.rust_events_text(read_cycle_rust(400))), "read")
        frames = [{"i": i, "at": 10_000 + i * 1000 + (50 if i < 8 else 400), "askedAt": 10_000 + i * 1000} for i in range(9)]
        j = 10_000 + 8400
        frames += [{"i": 40, "at": j + 80, "askedAt": j}]
        frames += [{"i": i, "at": j + k * 1000 + 40, "askedAt": j + k * 1000} for k, i in enumerate((41, 42), 1)]
        row = {"result": {"issuedAt": 10_000, "frames": frames, "resumedAt": [18_200]},
               "switches": [{"at": 17_900}, {"at": 29_900}]}
        page = ng.moments(ng.from_page(row), "read")
        self.assertEqual(page, rust)

    def test_the_page_sees_a_network_at_a_change_to_one_not_at_its_loss(self):
        """The page's `change` to none is not a network seen; its `change` to cellular and its dial ready after the loss are."""
        row = {"result": {"issuedAt": 0, "frames": [{"i": 0, "at": 50, "askedAt": 0}, {"i": 1, "at": 1400, "askedAt": 1000}],
                          "resumedAt": [1300], "events": [{"kind": "dial-ready", "at": 10}, {"kind": "change", "at": 950, "link": {"type": "none"}},
                                                          {"kind": "change", "at": 1200, "link": {"type": "cellular"}},
                                                          {"kind": "dial-ready", "at": 1250}]},
               "switches": [{"at": 900}, {"at": 5000}]}
        m = ng.moments(ng.from_page(row), "fill")
        self.assertEqual((m["seen"], m["ready"]), (300, 350))

    def test_a_fill_has_no_jump_and_reads_its_loss_alone(self):
        """A fill's frames 20 ms apart, a 600 ms hole at the loss, done before Wi-Fi is back: the loss adds 580 ms; the
        network seen 310 ms and the new connection up 320 ms after it."""
        lines = [(0, "fill", 0, "")] + [(100 + 20 * i, "last_byte", i, "") for i in range(5)]
        lines += [(190, "switch", None, "off"), (500, "change", None, "os"), (510, "handshake", None, "conn=1 1rtt"),
                  (780, "last_byte", 5, ""), (800, "last_byte", 6, "")]
        m = ng.moments(ng.from_rust(ng.rust_events_text(rust_rows(lines))), "fill")
        self.assertEqual(m, {"loss_fill": 580, "usual": 20, "seen": 310, "ready": 320})
        self.assertIsNone(ng.moments(ng.from_rust(ng.rust_events_text(rust_rows(lines[:-3]))), "read"))


class Verdict(unittest.TestCase):
    def test_most_rounds_decide_and_a_split_does_not(self):
        """Eight rounds: 6 at -150 ms is native shorter, 6 within 100 ms a tie, 6 at +150 page shorter, 4-4 undecided."""
        self.assertEqual(ng.verdict([-150] * 6 + [0, 0]), "native shorter")
        self.assertEqual(ng.verdict([50] * 6 + [-300, 300]), "tie")
        self.assertEqual(ng.verdict([150] * 6 + [0, 0]), "page shorter")
        self.assertEqual(ng.verdict([-150] * 4 + [0] * 4), "not decided at this n")
        self.assertEqual(ng.verdict([]), "not decided at this n")

    def test_a_try_started_off_wifi_or_with_cellular_up_or_failed_is_void(self):
        """Void: cellular up before the drop, a page started on cellular, a client that did not exit 0."""
        self.assertEqual(ng.void({"arm": "native", "cellular_up": True, "exit": 0}), "cellular up before the drop")
        self.assertEqual(ng.void({"arm": "page", "result": {}, "network": "cellular"}), "started on cellular")
        self.assertEqual(ng.void({"arm": "migrate", "exit": 1}), "exit 1")
        self.assertIsNone(ng.void({"arm": "page", "result": {}, "network": "wifi"}))


class Plan(unittest.TestCase):
    def test_each_round_holds_each_arm_and_cycle_once_in_a_seeded_order(self):
        """Every round is the eight tries once; the same seed gives the same order, and rounds differ."""
        a, b = ng.orders(8, 7), ng.orders(8, 7)
        self.assertEqual(a, b)
        for o in a:
            self.assertEqual(sorted(o), sorted((arm, c) for arm in ng.ARMS for c in ng.CYCLES))
        self.assertGreater(len({tuple(o) for o in a}), 1)

    def test_the_client_switches_on_its_own_clock_and_reads_as_the_page_does(self):
        """Read: the pace, one ahead, the jump, Wi-Fi off at 7900 ms and on 12 s later; fill: one ask, off at 300 ms."""
        read = ng.client_args("migrate", "read", "https://h:1/", "ab", "/r.tsv")
        self.assertIn(f"7900={ng.CUT} {ng.CUTS} now cmd wifi set-wifi-enabled disabled", read)
        self.assertIn(f"19900={ng.CUT} {ng.CUTS} now cmd wifi set-wifi-enabled enabled", read)
        self.assertEqual(read[read.index("--jump") + 1], "8:40")
        self.assertEqual(read[read.index("--mode") + 1], "migrate")
        self.assertEqual(read[read.index("--trigger") + 1], "os")
        fill = ng.client_args("native", "fill", "https://h:1/", "ab", "/r.tsv")
        self.assertEqual(fill[fill.index("--ask") + 1], "fill")
        self.assertIn(f"300={ng.CUT} {ng.CUTS} now cmd wifi set-wifi-enabled disabled", fill)
        self.assertNotIn("--jump", fill)
        self.assertIn("jump=8:40", ng.page_url("http://b", "read"))
        self.assertIn("pace=0", ng.page_url("http://b", "fill"))

    def test_read_pairs_each_rust_try_with_its_rounds_page_try(self):
        """One round of a page try and a native try: the native arm's loss is 300 ms shorter, in one pair."""
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "rows"))
            with open(os.path.join(d, "rows", "001-read-native.tsv"), "w") as f:
                f.write(read_cycle_rust(400))
            frames = [{"i": i, "at": i * 1000 + (50 if i < 8 else 700), "askedAt": i * 1000} for i in range(9)]
            frames.append({"i": 40, "at": 8800, "askedAt": 8700})
            page = {"try": 0, "round": 0, "arm": "page", "cycle": "read", "network": "wifi",
                    "result": {"issuedAt": 0, "frames": frames, "resumedAt": [8600]}, "switches": [{"at": 7900}, {"at": 19900}]}
            native = {"try": 1, "round": 0, "arm": "native", "cycle": "read", "exit": 0, "rows": "001-read-native.tsv"}
            with open(os.path.join(d, "tries.jsonl"), "w") as f:
                f.write(json.dumps({"plan": []}) + "\n" + json.dumps(page) + "\n" + json.dumps(native) + "\n")
            out = io.StringIO()
            with redirect_stdout(out):
                ng.read(type("A", (), {"dir": d}))
            lines = [json.loads(l) for l in out.getvalue().splitlines()]
            loss = next(l for l in lines if l.get("arm") == "native" and l.get("moment") == "loss_read")
            self.assertEqual((loss["n"], loss["diffs"]), (1, [-300]))

    def test_the_cutters_stamps_are_put_on_each_arms_own_clock(self):
        """The client's rows start at monotonic 5 s: a cut stamped at monotonic 12.9 s is its 7900 ms. The page's clock
        pairs put wall 1000 ms ahead of its own: a cut stamped at realtime 18 900 ms is its 17 900 ms. Placed alike, the
        two arms read alike."""
        lines = [(0, "clock", None, "monotonic_ns=5000000000")]
        rust = rust_rows(lines) + read_cycle_rust(400)[len(HEAD):]
        rust = rust.replace("7900000\tswitch", "7950000\tswitch")
        cuts = ng.cuts_text("12900000000 0 12940000000 0 0\n24900000000 0 24930000000 0 0\n")
        r = ng.moments(ng.from_rust(ng.rust_events_text(rust), cuts), "read")
        self.assertEqual((r["loss_after_ask"], r["loss_read"]), (900, 350))
        frames = [{"i": i, "at": 10_000 + i * 1000 + (50 if i < 8 else 400), "askedAt": 10_000 + i * 1000} for i in range(9)]
        j = 10_000 + 8400
        frames += [{"i": 40, "at": j + 80, "askedAt": j}]
        frames += [{"i": i, "at": j + k * 1000 + 40, "askedAt": j + k * 1000} for k, i in enumerate((41, 42), 1)]
        row = {"result": {"issuedAt": 10_000, "frames": frames, "resumedAt": [], "clock": [{"at": 0, "wall": 1000}, {"at": 5, "wall": 1005}]},
               "switches": [{"at": 17_990}, {"at": 29_990}]}
        page_cuts = ng.cuts_text(f"0 {18_900 * 10**6} 0 0 0\n0 {30_900 * 10**6} 0 0 0\n")
        p = ng.moments(ng.from_page(row, page_cuts), "read")
        self.assertEqual(p["loss_after_ask"], 900)
        self.assertEqual(p, {k: v for k, v in r.items()})

    def test_a_cut_off_its_place_or_failed_voids_the_try(self):
        """A read's loss 951 ms after frame 7's ask is off its place by more than 50 ms; 950 is not; a cut that exited 1 voids."""
        ok = [{"exit": 0}, {"exit": 0}]
        self.assertIsNone(ng.misplaced(ok, {"loss_after_ask": 950}, "read"))
        self.assertIn("951", ng.misplaced(ok, {"loss_after_ask": 951}, "read"))
        self.assertIn("849", ng.misplaced(ok, {"loss_after_ask": 849}, "read"))
        self.assertIsNone(ng.misplaced(ok, {}, "fill"))
        self.assertEqual(ng.misplaced([{"exit": 0}, {"exit": 1}], {"loss_after_ask": 900}, "read"), "a cut did not exit 0")

    def test_a_moments_gap_starts_with_the_arrival_before_it_not_earlier(self):
        """Arrivals at 0, 1000, 1050, 1100 and a moment from 1020: the gaps over it are 50 and 50, not the 1000 before it."""
        self.assertEqual(ng.longest_gap([0, 1000, 1050, 1100], 1020, float("inf")), 50)
        self.assertEqual(ng.longest_gap([0, 1000, 1050, 1100], 900, 1040), 1000)

    def test_a_difference_of_exactly_100_ms_is_not_a_tie(self):
        """-100 and +100 count as shorter and longer; -99 and +99 as ties."""
        self.assertEqual(ng.verdict([-100] * 8), "native shorter")
        self.assertEqual(ng.verdict([100] * 8), "page shorter")
        self.assertEqual(ng.verdict([-99, 99] * 4), "tie")


if __name__ == "__main__":
    unittest.main()
