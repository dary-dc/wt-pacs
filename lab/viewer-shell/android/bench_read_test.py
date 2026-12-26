import unittest

from bench_read import verdict


def load(ms: dict, saturation: int, isolated: bool = True) -> dict:
    return {"isolated": isolated, "bench": {"failure": None, "reading": {"codecs": {"htj2k": {"effectiveMs": ms, "saturation": saturation}}}}}


CHROME = [load({"1": 50, "2": 28, "3": 30}, 2), load({"1": 52, "2": 30, "3": 30}, 2)]


class Verdict(unittest.TestCase):
    def test_within_the_band_at_every_count_is_a_tie(self):
        """Every count within 10 % of the Chrome loads' mean, and the same saturation count, is a tie."""
        self.assertEqual(verdict(load({"1": 54, "2": 31, "3": 32}, 2), CHROME)["outcome"], "tie")

    def test_slower_past_the_band_at_the_saturation_count_or_another_saturation_is_a_gap(self):
        """More than 10 % slower at Chrome's saturation count, or saturating at another count, is a gap."""
        self.assertEqual(verdict(load({"1": 51, "2": 33, "3": 30}, 2), CHROME)["outcome"], "gap")
        self.assertEqual(verdict(load({"1": 51, "2": 29, "3": 30}, 3), CHROME)["outcome"], "gap")

    def test_past_the_band_elsewhere_or_faster_is_undecided_not_a_gap(self):
        """Slower past the band only at a count that is not the saturation count, or faster past it anywhere, the
        saturation count included, is neither the page's tie nor its gap."""
        self.assertEqual(verdict(load({"1": 60, "2": 29, "3": 30}, 2), CHROME)["outcome"], "undecided")
        self.assertEqual(verdict(load({"1": 40, "2": 29, "3": 30}, 2), CHROME)["outcome"], "undecided")
        self.assertEqual(verdict(load({"1": 51, "2": 20, "3": 30}, 2), CHROME)["outcome"], "undecided")

    def test_one_codecs_gap_is_the_loads_and_an_undecided_codec_keeps_it_from_a_tie(self):
        """The load is a gap when any codec is; a tie only when every codec is."""
        def two(a, b):
            return {"isolated": True, "bench": {"failure": None, "reading": {"codecs": {"htj2k": a, "view": b}}}}
        tie = {"effectiveMs": {"1": 51, "2": 29, "3": 30}, "saturation": 2}
        chromes = [two(tie, tie)]
        self.assertEqual(verdict(two(tie, {"effectiveMs": {"1": 51, "2": 40, "3": 30}, "saturation": 2}), chromes)["outcome"], "gap")
        self.assertEqual(verdict(two(tie, {"effectiveMs": {"1": 70, "2": 29, "3": 30}, "saturation": 2}), chromes)["outcome"], "undecided")

    def test_the_phones_first_three_loads_read_undecided(self):
        """The 2026-12-25 sitting's A4 loads (effective ms a frame, 1 to 4 decoders; saturation None is none up to 4):
        HTJ2K never saturates and the view is within the band at 3, so neither tie nor gap."""
        def a4(htj2k, view):
            return {"isolated": True, "bench": {"failure": None, "reading": {"codecs": {
                "htj2k": {"effectiveMs": dict(zip("1234", htj2k)), "saturation": None},
                "view": {"effectiveMs": dict(zip("1234", view)), "saturation": 3}}}}}
        chromes = [a4((68.2, 31.4, 25.0, 20.2), (86.7, 48.9, 38.5, 42.0)), a4((96.0, 49.5, 33.2, 28.9), (123.8, 62.8, 50.7, 58.0))]
        got = verdict(a4((59.5, 37.2, 28.6, 24.9), (145.8, 62.7, 48.1, 56.7)), chromes)
        self.assertEqual(got["outcome"], "undecided")
        self.assertEqual({c: v["outcome"] for c, v in got["codecs"].items()}, {"htj2k": "undecided", "view": "undecided"})

    def test_not_isolated_is_a_result(self):
        """A web view load that stopped at isolation is reported as not isolated, not dropped."""
        stopped = {"isolated": False, "userAgent": "Chrome/133", "bench": {"failure": "not cross-origin isolated", "rows": []}}
        self.assertEqual(verdict(stopped, CHROME)["outcome"], "not isolated")


if __name__ == "__main__":
    unittest.main()
