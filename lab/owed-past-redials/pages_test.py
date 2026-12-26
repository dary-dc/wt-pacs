"""pages.py's plan and its reading on hand-made rows. BY_CASE names the directory holding by_case.py."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.environ["BY_CASE"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import by_case as bc  # noqa: E402
import pages  # noqa: E402


def page_row(n, variant, cycle, frames, why=None):
    result = None if why else {"clock": [{"wall": 0, "at": 0}], "issuedAt": 0,
                               "frames": [{"at": 100 * i} for i in range(frames)], "resumedAt": []}
    row = {"try": n, "round": 0, "kind": "silent", "arm": "page", "variant": variant, "cycle": cycle,
           "start": {"default": "WIFI"}, "network": "wifi", "result": result, "cuts": f"{n}.cuts"}
    if why:
        row["why"] = why
    return row


def cut_line(at_ms):
    ns = int(at_ms * 1e6)
    return f"{ns} {ns} {ns} {ns} 0\n"


class Plan(unittest.TestCase):
    def test_each_round_holds_every_variant_and_cycle_once_in_its_own_order(self):
        """Every round tries both variants in both cycles once, and the seed changes the order between rounds."""
        plan = pages.orders(bc.CYCLES, 15, 20261226)
        self.assertTrue(all(sorted(o) == sorted((v, c) for c in bc.CYCLES for v in pages.VARIANTS) for o in plan))
        self.assertGreater(len({tuple(o) for o in plan}), 1)


class Read(unittest.TestCase):
    def read(self, rows):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "rows"))
            for row in rows:
                with open(os.path.join(d, "rows", row["cuts"]), "w") as f:
                    f.write(cut_line(1000) + cut_line(21000))
            with open(os.path.join(d, "tries.jsonl"), "w") as f:
                f.write(json.dumps({"kind": "silent", "plan": []}) + "\n" + "".join(json.dumps(r) + "\n" for r in rows))
            out = io.StringIO()
            with redirect_stdout(out):
                pages.read(type("A", (), {"dir": d})(), bc)
            return [json.loads(line) for line in out.getvalue().splitlines()]

    def test_a_fix_try_short_of_its_frames_or_unfinished_refutes_the_fix(self):
        """A fix try with fewer frames than its cycle, or not done in 120 s, is failed and the verdict says the fix does not end every try."""
        lines = self.read([page_row(0, "release", "fill", 20), page_row(1, "fix", "fill", 60),
                           page_row(2, "fix", "read", 30), page_row(3, "fix", "fill", 0, why="not done in 120 s")])
        cells = {(x["cycle"], x["variant"]): x for x in lines if "variant" in x and "tries" in x}
        self.assertEqual(cells[("fill", "release")]["failed"], 1)
        self.assertEqual(cells[("fill", "fix")]["failed"], 1)
        self.assertEqual(cells[("read", "fix")]["failed"], 1)
        self.assertEqual(lines[-1], {"verdict": "the fix does not end every try", "fix_failed": 2, "fix_tries": 3})

    def test_whole_fix_tries_end_every_try(self):
        """Fix tries with every frame whole give the verdict that the fix ends every try, whatever the release did."""
        lines = self.read([page_row(0, "release", "fill", 20), page_row(1, "fix", "fill", 60), page_row(2, "fix", "read", 40)])
        self.assertEqual(lines[-1]["verdict"], "the fix ends every try")


if __name__ == "__main__":
    unittest.main()
