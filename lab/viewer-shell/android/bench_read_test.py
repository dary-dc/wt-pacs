import unittest

from bench_read import verdict


def load(ms: dict, saturation: int, isolated: bool = True) -> dict:
    return {"isolated": isolated, "bench": {"failure": None, "reading": {"codecs": {"htj2k": {"effectiveMs": ms, "saturation": saturation}}}}}


CHROME = [load({"1": 50, "2": 28, "3": 30}, 2), load({"1": 52, "2": 30, "3": 30}, 2)]


class Verdict(unittest.TestCase):
    def test_within_the_band_at_every_count_is_a_tie(self):
        """Every count within 10 % of the Chrome loads' mean, and the same saturation count, is a tie."""
        self.assertEqual(verdict(load({"1": 54, "2": 31, "3": 32}, 2), CHROME)["outcome"], "tie")

    def test_slower_past_the_band_or_another_saturation_is_a_gap(self):
        """More than 10 % slower at any count, or saturating at another count, is a gap."""
        self.assertEqual(verdict(load({"1": 51, "2": 33, "3": 30}, 2), CHROME)["outcome"], "gap")
        self.assertEqual(verdict(load({"1": 51, "2": 29, "3": 30}, 3), CHROME)["outcome"], "gap")

    def test_not_isolated_is_a_result(self):
        """A web view load that stopped at isolation is reported as not isolated, not dropped."""
        stopped = {"isolated": False, "userAgent": "Chrome/133", "bench": {"failure": "not cross-origin isolated", "rows": []}}
        self.assertEqual(verdict(stopped, CHROME)["outcome"], "not isolated")


if __name__ == "__main__":
    unittest.main()
