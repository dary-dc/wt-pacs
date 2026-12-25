import unittest

import read


def frame(round_, ms, coded=1000, decoded=2000, exact=True):
    return {"kind": "frame", "round": round_, "index": 0, "codedBytes": coded, "decodedBytes": decoded, "ms": ms, "exact": exact, "copyExact": True}


class Prices(unittest.TestCase):
    def test_a_coded_arm_is_priced_by_the_coded_bytes_and_a_decoded_one_by_the_decoded(self):
        """1 ms over 1000 coded bytes and 1 ms over 2000 decoded ones: the second costs half a GiB."""
        p = read.prices([frame(0, {"D": 1.0, "copy-out": 1.0})])
        self.assertAlmostEqual(p["D"][0], 0.001 * 2**30 / 1000)
        self.assertAlmostEqual(p["copy-out"][0], p["D"][0] / 2)

    def test_the_price_is_the_median_of_the_rounds_medians(self):
        """Rounds of 1, 3 and 100 ms give 3: one slow round does not move it."""
        rows = [frame(r, {"D": ms}) for r, ms in enumerate([1.0, 3.0, 100.0])]
        mid, lo, hi = read.prices(rows)["D"]
        self.assertAlmostEqual(mid, 0.003 * 2**30 / 1000)
        self.assertLess(lo, mid)
        self.assertGreater(hi, mid)


class Exactness(unittest.TestCase):
    def test_a_frame_off_its_digest_or_its_upload_is_named(self):
        """A digest miss and an upload miss are both inexact; an unchecked frame is not."""
        rows = [frame(0, {}, exact=False), frame(0, {}, exact="unchecked"), {**frame(0, {}), "uploadExact": False}]
        self.assertEqual(len(read.inexact(rows)), 2)


if __name__ == "__main__":
    unittest.main()
