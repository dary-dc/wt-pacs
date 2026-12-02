#!/usr/bin/env python3
"""release_round.py: the arms' order, what a run again skips, what a row may hold, the certificate's key hash."""
import base64
import hashlib
import queue
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import release_round as rr


def row(arm, pair=0, attempt=0, ok=True, cell="T"):
    return {"kind": "open", "cell": cell, "pair": pair, "attempt": attempt, "arm": arm, "ok": ok}


class Plan(unittest.TestCase):
    def test_the_arms_alternate_abba_and_each_goes_first_as_often(self):
        firsts = [p["opens"][0]["arm"] for p in rr.plan(["G-jump"], 4)]
        self.assertEqual(firsts, ["g8", "g1", "g8", "g1"])
        for pairs in rr.PAIRS.values():
            self.assertEqual(pairs % 2, 0)

    def test_a_reopen_always_follows_its_first_open_whose_store_is_kept(self):
        for p in rr.plan(["K"], 4):
            self.assertEqual([(o["arm"], o["wipe"]) for o in p["opens"]], [("first", False), ("reopen", True)])

    def test_every_other_open_leaves_an_empty_store(self):
        self.assertTrue(all(o["wipe"] for p in rr.plan([c for c in rr.CELLS if c != "K"], 2) for o in p["opens"]))


class Whole(unittest.TestCase):
    def test_a_pair_is_whole_only_when_one_attempt_passed_in_both_arms(self):
        a, b = "webtransport", "websocket"
        self.assertIsNone(rr.whole([row(a)], "T", 0))
        self.assertIsNone(rr.whole([row(a), row(b, ok=False), row(b, attempt=1)], "T", 0))
        self.assertIsNone(rr.whole([row(a), row(b)], "T", 1))
        self.assertTrue(rr.whole([row(a), row(b)], "T", 0))


class Stripped(unittest.TestCase):
    def test_no_secret_private_address_or_mac_is_left_and_a_version_is(self):
        text = rr.stripped("dial https://192.168.7.9:4433 at 10.1.2.3 from R5SERIAL, aa:bb:cc:dd:ee:ff, Chrome 158.0.8127.88, 127.0.0.1", [("R5SERIAL", "PHONE")])
        self.assertEqual(text, "dial https://ADDRESS:4433 at ADDRESS from PHONE, MAC, Chrome 158.0.8127.88, 127.0.0.1")


class Certificate(unittest.TestCase):
    def test_the_key_hash_is_of_the_public_key_structure_alone(self):
        spki = bytes.fromhex("3059301306072a8648ce3d020106082a8648ce3d030107034200") + bytes(range(65))
        pem = "-----BEGIN CERTIFICATE-----\n" + base64.b64encode(b"before" + spki + b"after").decode() + "\n-----END CERTIFICATE-----\n"
        self.assertEqual(rr.spki_hash(pem), base64.b64encode(hashlib.sha256(spki).digest()).decode())


class Pair(unittest.TestCase):
    def round(self, results):
        device = mock.Mock(gap_s=0, **{"state.return_value": {}})
        r = rr.Round(device, Path(self.enterContext(tempfile.TemporaryDirectory())), queue.Queue(), [])
        r.wipe = mock.Mock(return_value=True)
        answers = iter(results)
        r.wait = lambda token, path, seconds: {"ok": True} if path == "/round/wiped" else next(answers)
        return r

    ok = {"ok": True, "failure": None, "firstPictureMs": 1, "fillMs": 1}
    bad = {"ok": False, "failure": "no"}

    def test_a_failed_open_takes_the_whole_pair_again(self):
        r = self.round([self.ok, self.bad, self.ok, self.ok])
        self.assertTrue(r.pair("T", 0, rr.CELLS["T"]))
        self.assertEqual([(x["attempt"], x["arm"], x["ok"]) for x in r.rows],
                         [(0, "webtransport", True), (0, "websocket", False), (1, "webtransport", True), (1, "websocket", True)])

    def test_the_round_stops_after_opens_failed_in_a_row(self):
        r = self.round([self.bad] * 9)
        r.pair("T", 0, rr.CELLS["T"])
        with self.assertRaises(SystemExit):
            r.pair("T", 1, rr.CELLS["T"])
        self.assertEqual(len(r.rows), rr.FAILED_IN_A_ROW)

    def test_an_answer_of_another_open_is_not_this_ones(self):
        r = rr.Round(mock.Mock(), Path(self.enterContext(tempfile.TemporaryDirectory())), queue.Queue(), [])
        r.answers.put(("old", "/round/result", {"ok": False}))
        r.answers.put(("new", "/round/result", {"ok": True}))
        self.assertEqual(r.wait("new", "/round/result", 1), {"ok": True})


if __name__ == "__main__":
    unittest.main()
