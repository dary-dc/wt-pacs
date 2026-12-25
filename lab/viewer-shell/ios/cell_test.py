"""cell.py against made rows: each outcome of docs/app/evidence/iphone-cell.md §The table is reached, and only by its cause."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cell  # noqa: E402

WEB = "/x/com.apple.WebKit.WebContent.xpc/com.apple.WebKit.WebContent"


def fill_page(n=56, inexact=0, worst=0, error=None):
    reads = [{"i": i, "worst": worst} for i in (0, 28, 55, 55)]
    page = {"n": n, "received": n, "exact": n - inexact, "inexact": inexact, "readbacks": reads}
    return {**page, "error": error} if error else page


def steps_row(painted=300, silence=400, decode=40.0):
    steps = [{"frame": k + 2, "paintedMs": painted, "decodeMs": decode} for k in range(14)]
    return {"n": 56, "steps": steps, "jump": {"frame": 56, "paintedMs": painted, "decodeMs": decode}, "silenceMs": silence}


class Sitting:
    """A made sitting: a round of each arm on each series, every visit as given."""

    def __init__(self, web_mb={"app": 500, "safari": 500}, fill=None, steps=None, extra=(), drop=(), back=None,
                 device="phone", series=("dbts_a1",), web_mb_b_max=None):
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / "mem").mkdir()
        visits, reports = [], []
        for name in series:
            mb = web_mb_b_max if name == "dbts_b_max" and web_mb_b_max else web_mb
            for arm in ("app", "safari"):
                for kind in ("fill", "steps"):
                    t = f"{name}-r1-{arm}-{kind}"
                    visits.append({"token": t, "series": name, "round": 1, "order": 1, "arm": arm, "visit": kind,
                                   "device": device, "memory": f"mem/{t}.tsv"})
                    reports.append({"token": t, "kind": "hello"})
                    if kind == "fill":
                        reports.append({"token": t, "kind": "row", "page": (fill or {}).get(arm, fill_page())})
                    else:
                        reports.append({"token": t, "kind": "row", **(steps or {}).get(arm, steps_row())})
                        ret = {"awayMs": 30500, "asked": {"frame": 28, "paintedMs": 200, "decodeMs": 40.0}}
                        reports.append({"token": t, "kind": "return", **(back or {}).get(arm, ret)})
                    (self.dir / "mem" / f"{t}.tsv").write_text(
                        f"0 10 1000 {WEB}\n1 10 1000 {WEB}\n1 20 {mb[arm] * 10**6} {WEB}\n2 20 {mb[arm] * 10**6 // 2} {WEB}\n")
        reports = [r for r in reports if (r["token"], r["kind"]) not in drop] + [dict(r) for r in extra]
        (self.dir / "visits.jsonl").write_text("".join(json.dumps(v) + "\n" for v in visits))
        (self.dir / "reports.jsonl").write_text("".join(json.dumps(r) + "\n" for r in reports))

    def verdict(self):
        f = io.StringIO()
        with redirect_stdout(f):
            cell.report(self.dir)
        return f.getvalue().splitlines()[-1]


class Reader(unittest.TestCase):
    def test_as_the_emulator(self):
        """The same peak in both arms, every visit clean: row 7."""
        self.assertTrue(Sitting().verdict().startswith("verdict: row 7,"))

    def test_kill_by_the_shells_note(self):
        """The shell's note that its web process ended is a kill, whatever else the visit gave."""
        s = Sitting(extra=[{"token": "dbts_a1-r1-app-fill", "kind": "terminated"}])
        self.assertTrue(s.verdict().startswith("verdict: row 1,"))

    def test_kill_by_a_second_hello(self):
        """A page that says hello twice in one visit was reopened: a kill."""
        s = Sitting(extra=[{"token": "dbts_a1-r1-app-steps", "kind": "hello"}])
        self.assertTrue(s.verdict().startswith("verdict: row 1,"))

    def test_safari_killed_alone_is_not_the_page_kept(self):
        """Safari's kill does not refute the page kept by itself; its round gives no ratio, so this sitting reaches none."""
        s = Sitting(extra=[{"token": "dbts_a1-r1-safari-fill", "kind": "terminated"}])
        self.assertEqual(s.verdict(), "verdict: none reached (no row of the table holds on the counted visits)")

    def test_freeze_by_silence(self):
        """The view worker silent 10 s after a step is a freeze."""
        s = Sitting(steps={"app": steps_row(silence=25_000)})
        self.assertTrue(s.verdict().startswith("verdict: row 2,"))

    def test_freeze_by_a_step_never_painted(self):
        """The frame owed when the steps stop, not painted within 20 s, is a freeze."""
        row = steps_row()
        row["steps"][-1]["paintedMs"] = None
        self.assertTrue(Sitting(steps={"app": row}).verdict().startswith("verdict: row 2,"))

    def test_an_overtaken_step_is_skipped_not_frozen(self):
        """A step the next one overtook, never painted, is counted as skipped and freezes nothing."""
        row = steps_row()
        row["steps"][3]["paintedMs"] = None
        self.assertTrue(Sitting(steps={"app": row}).verdict().startswith("verdict: row 7,"))

    def test_a_read_back_missing_from_a_whole_fill(self):
        """Every frame received, yet a read-back's frame never arrived: painted ≠ decoded, not a window."""
        page = fill_page()
        page["readbacks"][1] = {"i": 28, "error": "never arrived"}
        self.assertTrue(Sitting(fill={"app": page}).verdict().startswith("verdict: row 4,"))

    def test_a_fill_stopped_short_is_not_a_window(self):
        """25 of 56 received, all exact, the fill never ended: painted ≠ decoded, not the page's window."""
        page = {"n": 56, "received": 25, "exact": 25, "inexact": 0,
                "readbacks": [{"i": 0, "worst": 0}, {"i": 28, "error": "never arrived"}, {"i": 55, "error": "never arrived"}]}
        self.assertTrue(Sitting(fill={"app": page}).verdict().startswith("verdict: row 4,"))

    def test_a_window_short_of_the_series_is_exact(self):
        """A fill that holds 9 of 53 frames, each exact, its read-backs past the window never arrived: exact."""
        page = {"n": 53, "received": 9, "exact": 9, "inexact": 0, "fillMs": 4797,
                "readbacks": [{"i": 0, "worst": 0}, {"i": 26, "error": "never arrived"}, {"i": 52, "error": "never arrived"}]}
        self.assertTrue(Sitting(fill={"app": page, "safari": page}).verdict().startswith("verdict: row 7,"))

    def test_stall(self):
        """A silence of 2 to 10 s decides nothing: row 3."""
        self.assertTrue(Sitting(steps={"app": steps_row(silence=4_000)}).verdict().startswith("verdict: row 3,"))

    def test_altered_frame(self):
        """A frame not exact by its digest is painted ≠ decoded, not a freeze, even when the check also stopped short."""
        s = Sitting(fill={"app": fill_page(inexact=1, error="no result in 300 s")})
        self.assertTrue(s.verdict().startswith("verdict: row 4,"))

    def test_read_back_off(self):
        """A read-back one level off is painted ≠ decoded."""
        self.assertTrue(Sitting(fill={"app": fill_page(worst=1)}).verdict().startswith("verdict: row 4,"))

    def test_slow_decode(self):
        """A median decode over 500 ms a frame on the only thread: row 5."""
        self.assertTrue(Sitting(steps={"app": steps_row(decode=650.0)}).verdict().startswith("verdict: row 5,"))

    def test_far_above(self):
        """The page kept's web content peak 1.6 × Safari's: row 6."""
        self.assertTrue(Sitting(web_mb={"app": 800, "safari": 500}).verdict().startswith("verdict: row 6,"))

    def test_between(self):
        """1.2 ×: row 8."""
        self.assertTrue(Sitting(web_mb={"app": 600, "safari": 500}).verdict().startswith("verdict: row 8,"))

    def test_memory_counts_only_new_processes(self):
        """A web process alive at the first sample is another's, not the visit's."""
        s = Sitting()
        m = cell.memory(s.dir / "mem" / "dbts_a1-r1-app-fill.tsv")
        self.assertEqual(m, {"web": 500 * 10**6, "sum": 500 * 10**6})


    def test_jetsam_names_the_arms(self):
        """A jetsam report is listed with the arms' processes it killed, and another app's kill is not one of them."""
        s = Sitting()
        (s.dir / "jetsam").mkdir()
        body = {"processes": [{"name": "com.apple.WebKit.WebContent", "reason": "per-process-limit"}, {"name": "Mail", "reason": "vm-pageshortage"}, {"name": "Shell"}]}
        (s.dir / "jetsam" / "JetsamEvent-2026-12-26.ips").write_text('{"bug_type":"298"}\n' + json.dumps(body))
        self.assertEqual(list(cell.jetsam(s.dir / "jetsam")), [("JetsamEvent-2026-12-26.ips", ["com.apple.WebKit.WebContent (per-process-limit)"])])
    def test_a_hello_after_the_visit_is_not_a_kill(self):
        """A restored tab's hello under an old token, after its visit ended, is not that visit's kill."""
        s = Sitting(extra=[{"token": "dbts_a1-r1-app-fill", "kind": "hello", "got": 999_000}])
        visits = [json.loads(l) for l in (s.dir / "visits.jsonl").read_text().splitlines()]
        for v in visits:
            v.update(start=100, end=200)
        (s.dir / "visits.jsonl").write_text("".join(json.dumps(v) + "\n" for v in visits))
        self.assertTrue(s.verdict().startswith("verdict: row 7,"))


    def test_kill_by_a_row_never_sent(self):
        """A visit that said hello and never sent its row was killed: the only sign of a Safari kill with no reopen."""
        s = Sitting(drop={("dbts_a1-r1-app-steps", "row")})
        self.assertTrue(s.verdict().startswith("verdict: row 1,"))

    def test_kill_before_the_hello_counts(self):
        """The shell's note with no hello before it is a kill, never a void: a kill counts."""
        s = Sitting(drop={("dbts_a1-r1-app-fill", "hello")}, extra=[{"token": "dbts_a1-r1-app-fill", "kind": "terminated"}])
        self.assertTrue(s.verdict().startswith("verdict: row 1,"))

    def test_a_step_not_taken_voids_the_visit(self):
        """A step the page did not take voids its visit, and a void visit's stall is not counted."""
        row = steps_row(silence=4_000)
        row["steps"][0]["taken"] = False
        self.assertTrue(Sitting(steps={"app": row}).verdict().startswith("verdict: row 7,"))

    def test_an_away_under_30_s_voids_the_visit(self):
        """A return after under 30 s away voids its visit, and a void visit's stall is not counted."""
        s = Sitting(steps={"app": steps_row(silence=4_000)},
                    back={"app": {"awayMs": 29_000, "asked": {"frame": 28, "paintedMs": 200, "decodeMs": 40.0}}})
        self.assertTrue(s.verdict().startswith("verdict: row 7,"))

    def test_a_return_that_failed_voids_the_visit(self):
        """A return that reports an error voids its visit, and a void visit's stall is not counted."""
        s = Sitting(steps={"app": steps_row(silence=4_000)}, back={"app": {"error": "not hidden", "awayMs": 31_000}})
        self.assertTrue(s.verdict().startswith("verdict: row 7,"))

    def test_the_returns_frame_never_painted_is_a_freeze(self):
        """The frame asked at the return, never painted, is a freeze."""
        s = Sitting(back={"app": {"awayMs": 30_500, "asked": {"frame": 28, "paintedMs": None, "decodeMs": None}}})
        self.assertTrue(s.verdict().startswith("verdict: row 2,"))

    def test_a_paint_over_20_s_is_a_freeze(self):
        """A step painted after more than 20 s is a freeze; at 20 s it is not."""
        self.assertTrue(Sitting(steps={"app": steps_row(painted=20_001)}).verdict().startswith("verdict: row 2,"))
        self.assertTrue(Sitting(steps={"app": steps_row(painted=20_000)}).verdict().startswith("verdict: row 7,"))

    def test_silence_bounds(self):
        """2 s of silence is a stall and 10 s a freeze; just under each is the row before."""
        for ms, row in ((1_999, 7), (2_000, 3), (9_999, 3), (10_000, 2)):
            self.assertTrue(Sitting(steps={"app": steps_row(silence=ms)}).verdict().startswith(f"verdict: row {row},"), ms)

    def test_ratio_bounds(self):
        """1.05 × is as the emulator and 1.50 × between; just above each is the row after."""
        for mb, row in ((525, 7), (526, 8), (750, 8), (751, 6)):
            self.assertTrue(Sitting(web_mb={"app": mb, "safari": 500}).verdict().startswith(f"verdict: row {row},"), mb)

    def test_the_ratio_is_read_on_dbts_a1_only(self):
        """dbts_b_max's peak is its window's: a far ratio there moves nothing."""
        s = Sitting(series=("dbts_a1", "dbts_b_max"), web_mb_b_max={"app": 900, "safari": 500})
        self.assertTrue(s.verdict().startswith("verdict: row 7,"))

    def test_the_pages_process_is_the_largest_new_one(self):
        """Of the web processes started in the visit, the page's is the one with the largest peak, not the newest."""
        path = Path(tempfile.mkdtemp()) / "m.tsv"
        path.write_text(f"0 10 1000 {WEB}\n1 20 700000000 {WEB}\n2 30 80000000 {WEB}\n3 20 600000000 {WEB}\n3 30 90000000 {WEB}\n")
        self.assertEqual(cell.memory(path)["web"], 700_000_000)

    def test_not_a_phone_reads_rows_1_to_4_only(self):
        """On a simulator's rows a slow decode and a far ratio are not read, and no verdict past row 4 is printed."""
        s = Sitting(device="simulator", web_mb={"app": 800, "safari": 500}, steps={"app": steps_row(decode=650.0)})
        self.assertEqual(s.verdict(), "verdict: none of rows 1–4 reached")

    def test_not_a_phone_still_reaches_a_kill(self):
        """On a simulator's rows a kill is still row 1."""
        s = Sitting(device="simulator", extra=[{"token": "dbts_a1-r1-app-fill", "kind": "terminated"}])
        self.assertTrue(s.verdict().startswith("verdict: row 1,"))


if __name__ == "__main__":
    unittest.main()
