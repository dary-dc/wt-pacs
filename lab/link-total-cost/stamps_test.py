"""stamps.py on visits written here: docs/native/evidence/carrier-ask-wait.md §What is read."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stamps  # noqa: E402

T0 = 1_766_700_000_000.0  # ms since the epoch


def write_visit(root, name, arm, asks, stamped, drops=(None, None)):
    d = Path(root) / name
    d.mkdir()
    page = {"arm": arm, "decode": False, "asks": [{"at": a, "ms": m, "bytes": 1000} for a, m in asks]}
    (d / "visit.json").write_text(json.dumps({"udp_rcvbuf_errors": list(drops), "result": {"page": page, "stamps": stamped}}))


def us(ms):
    return int(ms * 1000)


class Hops(unittest.TestCase):
    def test_each_hop_is_the_first_after_the_one_before_and_they_sum_to_the_wait(self):
        """An ask's eight hops, a stray earlier stamp of each before it: the hops are its own, and sum to its wait."""
        strays = [[h, us(T0 - 5)] for h in range(1, 9)]
        own = [[h, us(T0 + 2 * h)] for h in range(1, 9)]
        with tempfile.TemporaryDirectory() as root:
            write_visit(root, "1-port-d0", "port", [(T0, 20.0)], strays + own[::-1])
            [row] = stamps.visit_rows(Path(root) / "1-port-d0")
        self.assertEqual(row["hops"]["page_post_to_on_message"], 2.0)
        self.assertEqual(row["hops"]["next_to_posted"], 2.0)
        self.assertEqual(row["hops"]["posted_to_page_receipt"], 4.0)
        self.assertEqual(len(row["hops"]), 9)
        self.assertEqual(row["sum_ms"], 20.0)

    def test_a_frame_told_to_a_reader_awake_has_no_post(self):
        """The journal's reader awake at the end: wakes mid-frame and after the receipt are not the end's: the whole runs to the receipt."""
        own = [[h, us(T0 + h)] for h in range(1, 7)] + [[7, us(T0 + 5.2)], [8, us(T0 + 5.4)], [7, us(T0 + 15)], [8, us(T0 + 15.1)]]
        with tempfile.TemporaryDirectory() as root:
            write_visit(root, "1-journal-d0", "journal", [(T0, 10.0)], own)
            [row] = stamps.visit_rows(Path(root) / "1-journal-d0")
        self.assertEqual(row["hops"]["whole_to_page_receipt"], 4.0)
        self.assertNotIn("next_to_posted", row["hops"])

    def test_an_ask_the_carrier_did_not_stamp_has_no_hops(self):
        """The socket's arm: the wait counted, no hops, none stamped, and the visit's datagrams dropped."""
        with tempfile.TemporaryDirectory() as root:
            write_visit(root, "1-ws-d0", "ws", [(T0, 10.0), (T0 + 400, 12.0), (T0 + 800, 30.0)], [], (70, 95))
            rows = stamps.visit_rows(Path(root) / "1-ws-d0")
        s = stamps.summary(rows)["ws d0"]
        self.assertEqual((s["asks"], s["stamped"], s["ask_ms_median"], s["visits_drops"]), (3, 0, 12.0, [25]))


if __name__ == "__main__":
    unittest.main()
