#!/usr/bin/env python3
"""tour.py: what each part's card is told about its series, and a missing series refused by name before anything starts."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import tour


def series(dir, *ids, frames=50):
    for id in ids:
        (dir / f"{id}.sbnd").write_bytes(b"x" * (1000 if "-q" in id else 4000))
        meta = {"frameCount": frames, **({"exactSeries": id.split("-q")[0]} if "-q" in id else {})}
        (dir / f"{id}.metadata.json").write_text(json.dumps(meta))


class Plan(unittest.TestCase):
    def test_a_card_names_the_bytes_of_the_series_delivered_and_of_the_exact_one(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            series(d, "dbts_b1", "dbts_b1-level", "dbts_b1-q8-g1")
            view, level, exact = tour.plan(d, {2, 3, 4})
        self.assertEqual((view["bytes"], view["exactBytes"]), (1000, 4000))
        self.assertEqual((level["bytes"], level["query"]["delivery"]), (4000, "level"))
        self.assertEqual((exact["bytes"], exact["query"]["delivery"]), (4000, "exact"))
        self.assertIn("50 slices", view["words"])

    def test_a_card_says_its_setting_once_apart_and_its_words_none_of_it(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            series(d, "dbts_b1", "dbts_b1-level", "dbts_b1-q8-g1", "dbts_b1-q24-g16", "uscine_crc1", "uscine_crc1-q8-g8")
            parts = tour.plan(d)
        self.assertEqual([p["name"] for p in parts], ["light view", "fine view", "preview first", "lossless only", "ultrasound clip"])
        for p in parts:
            self.assertTrue(p["setting"])
            self.assertNotRegex(p["words"], r"\b[QG] ?\d|quantizer|group|digest|AV1|HTJ2K")

    def test_a_missing_series_is_refused_by_name(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            series(d, "dbts_b1", "dbts_b1-q8-g1")
            with self.assertRaisesRegex(SystemExit, "no dbts_b1-level in"):
                tour.plan(d, {2, 3})
            with self.assertRaisesRegex(SystemExit, "no dbts_b1-q24-g16, dbts_b1-level, uscine_crc1-q8-g8 in"):
                tour.plan(d)

    def test_the_parts_left_out_need_no_series(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            series(d, "dbts_b1", "dbts_b1-q8-g1")
            self.assertEqual([p["k"] for p in tour.plan(d, {2, 4})], [2, 4])


class WalkTab(unittest.TestCase):
    def test_the_tab_is_this_walk_s_own_even_after_an_earlier_walk_s(self):
        tabs = [{"type": "page", "url": f"http://127.0.0.1:8765/lab/devices/tour.html?round={t}", "webSocketDebuggerUrl": t} for t in ("old", "new")]
        with mock.patch("urllib.request.urlopen") as get:
            get.return_value.__enter__.return_value.read.return_value = json.dumps(tabs).encode()
            self.assertEqual(tour.walk_tab("http://x", "new"), "new")


if __name__ == "__main__":
    unittest.main()
