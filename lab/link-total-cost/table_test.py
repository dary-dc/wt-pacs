"""table.py's pass bar on hand-made sittings: python3 -B lab/link-total-cost/table_test.py"""
import io
import json
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import table  # noqa: E402
from wakes_test import FILL, write_visit  # noqa: E402


class Table(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "device-arms.txt").write_text("clk_tck=100\n")
        self.sbnd = self.root / "s.sbnd"
        with open(self.sbnd, "wb") as f:
            f.write(b"SBND" + struct.pack("<III", 1, 0, 3))
            for i in range(3):
                f.write(struct.pack("<QI", 52 + i * 1000, 1000))

    def tearDown(self):
        self.tmp.cleanup()

    def sitting(self, cpu: dict, ask: dict, rounds=2):
        """Every arm of table.py's in each round and decode, `cpu` ticks and `ask` ms by arm."""
        for rnd in range(1, rounds + 1):
            for d in (0, 1):
                for arm in ("wt", "ws", "port", "journal"):
                    write_visit(self.root, f"{rnd}-{arm}-d{d}", (0, 0), [ask[arm]] * 3, {}, cpu=cpu[arm] + d)

    def heat(self, name: str, tenths: int):
        p = self.root / name / "visit.json"
        v = json.loads(p.read_text())
        v["battery"] = [f"level:80 temperature:{tenths}", ""]
        p.write_text(json.dumps(v))

    def verdict(self) -> str:
        with redirect_stdout(io.StringIO()) as out:
            table.main(str(self.root), str(self.sbnd))
        return out.getvalue().strip().splitlines()[-1]

    def test_the_socket_within_both_halves_keeps_it(self):
        """The socket at 1.10 × wt's processor and its asked frame at 1.10 × wt's: on the bar."""
        self.sitting({"wt": 100, "ws": 110, "port": 120, "journal": 90}, {"wt": 20, "ws": 22, "port": 30, "journal": 30})
        self.assertTrue(self.verdict().startswith("ws stays on the bar"), self.verdict())

    def test_a_late_asked_frame_puts_the_socket_off_and_names_the_cheaper_leader(self):
        """The socket's frame over both 1.10 × and + 1 ms: off the bar, and the journal leads by its processor."""
        self.sitting({"wt": 100, "ws": 100, "port": 120, "journal": 90}, {"wt": 20, "ws": 23, "port": 30, "journal": 30})
        v = self.verdict()
        self.assertIn("ws is off the bar", v)
        self.assertTrue(v.endswith("journal leads, the lower processor a GiB decode on"), v)

    def test_a_millisecond_is_allowed_where_a_tenth_is_less(self):
        """wt's 5 ms and the socket's 5.9: within + 1 ms though over 1.10 ×."""
        self.sitting({"wt": 100, "ws": 100, "port": 100, "journal": 100}, {"wt": 5, "ws": 5.9, "port": 9, "journal": 9})
        self.assertTrue(self.verdict().startswith("ws stays on the bar"), self.verdict())

    def test_processor_over_a_tenth_puts_the_socket_off(self):
        """The socket at 1.12 × wt's processor in every round: off the bar."""
        self.sitting({"wt": 100, "ws": 112, "port": 130, "journal": 120}, {"wt": 20, "ws": 20, "port": 20, "journal": 20})
        v = self.verdict()
        self.assertIn("processor decode off", v)
        self.assertTrue(v.endswith("journal leads, the lower processor a GiB decode on"), v)

    def test_a_visit_started_hot_is_not_counted(self):
        """A visit started above 40 °C is a miss, so its arm has one round and nothing is decided."""
        self.sitting({"wt": 100, "ws": 100, "port": 100, "journal": 100}, {"wt": 20, "ws": 20, "port": 20, "journal": 20})
        self.heat("2-ws-d1", 401)
        self.assertEqual(self.verdict(), "not decided: under two counted rounds for ws decode on")

    def test_each_ratio_is_to_its_own_rounds_base(self):
        """wt 100 then 200, the socket 105 then 210: 1.05 in each round, not 210 / 100."""
        for rnd, (wt, ws) in enumerate([(100, 105), (200, 210)], 1):
            write_visit(self.root, f"{rnd}-wt-d0", (0, 0), [1, 1, 1], {}, cpu=wt)
            write_visit(self.root, f"{rnd}-ws-d0", (0, 0), [1, 1, 1], {}, cpu=ws)
        rows = []
        for d in sorted(self.root.glob("*-*-d0")):
            r = table.wakes.visit_row(d, 100, FILL)
            r["counted"] = True
            rows.append(r)
        self.assertEqual(table.cells(rows)["ws", False]["range"], (1.05, 1.05))


if __name__ == "__main__":
    unittest.main()
