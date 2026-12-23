"""read.py's rule on rows made to each outcome."""
import json, os, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read


def rows(times):
    """Rows for {(link, arm): [ms, ...]}, each a counted visit."""
    return [{"link": l, "arm": a, "round": k, "totalMs": ms, "bytes": read.BYTES, "protocol": "h2"}
            for (l, a), v in times.items() for k, ms in enumerate(v)]


class Rule(unittest.TestCase):
    def test_collapse_needs_four_times_the_median_and_no_overlap(self):
        """×4 of the median with a's minimum above b's maximum is a collapse; one overlapping visit makes it not decided."""
        self.assertEqual(read.compare([4000, 4100, 4200], [900, 1000, 1100])[0], "collapse")
        self.assertEqual(read.compare([1050, 4100, 4200], [900, 1000, 1100])[0], "not decided")
        self.assertEqual(read.compare([3900, 3950, 3990], [990, 1000, 1000])[0], "not decided")
        self.assertEqual(read.compare([1400], [1000])[0], "tie")
        self.assertEqual(read.compare([1600], [1000])[0], "not decided")

    def test_the_predicted_outcome_reads_as_predicted(self):
        """Offload collapsing on BUNDLE and HOST, nothing on WIRE: V1 and V3 hold, V2 does not, H not refuted, A/A ties."""
        t = {}
        for l in ("BUNDLE", "HOST", "WIRE"):
            slow = l != "WIRE"
            t.update({(l, "Wb"): [30000, 31000] if slow else [1500, 1600], (l, "Wr"): [32000, 33000] if slow else [1400, 1500],
                      (l, "Wbo"): [1500, 1600], (l, "Wro"): [1400, 1500], (l, "H"): [1700, 1800]})
        t[("HOST", "HH")] = [1750, 1850]
        got, _ = read.readings(rows(t))
        v = read.verdicts(got)
        self.assertEqual(list(v.values()), [True, True, False, False, True])

    def test_a_reader_loss_on_wire_is_v2(self):
        """W collapsing against H on WIRE is V2, whatever BUNDLE and HOST show."""
        t = {("WIRE", "Wb"): [9000, 9100], ("WIRE", "H"): [1700, 1800]}
        self.assertTrue(read.verdicts(read.readings(rows(t))[0])["V2 WIRE W collapses against H"])

    def test_misses_are_not_counted_and_capped_visits_count_at_the_cap(self):
        """An error, short bytes or an H visit not on h2 is a miss; a capped visit counts at 150 s."""
        r = rows({("HOST", "H"): [1000]}) + [
            {"link": "HOST", "arm": "H", "round": 1, "totalMs": 900, "bytes": read.BYTES, "protocol": "http/1.1"},
            {"link": "HOST", "arm": "Wb", "round": 0, "error": "x"},
            {"link": "HOST", "arm": "Wb", "round": 1, "totalMs": 5, "bytes": 10},
            {"link": "HOST", "arm": "Wb", "round": 2, "capped": True, "error": "no last byte"}]
        t, misses = read.readings(r)
        self.assertEqual(t, {("HOST", "H"): [1000], ("HOST", "Wb"): [read.CAP_MS]})
        self.assertEqual(len(misses), 4)


if __name__ == "__main__":
    unittest.main()
