#!/usr/bin/env python3
"""release_round.py: the arms' order, what a run again skips, what a row may hold, the certificate's key hash, the mobile round's network and data."""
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
        self.assertEqual(rr.PAIRS % 2, 0)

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


class Feel(unittest.TestCase):
    def test_each_view_goes_first_once_a_block_of_three_and_reads_while_the_series_arrives(self):
        blocks = [[p["opens"][0]["arm"] for p in rr.plan(["F"], 6, table=rr.FEEL)[b:b + 3]] for b in (0, 3)]
        self.assertEqual([sorted(b) for b in blocks], [["g1", "g8", "q24"]] * 2)
        self.assertTrue(all(load["during"] == rr.READ and load["steps"] == "whole" for load in rr.FEEL["F"]))

    def test_an_open_asks_for_its_window_and_the_rounds_lab_options(self):
        device = mock.Mock(gap_s=0, **{"state.return_value": {}})
        r = rr.Round(device, Path(self.enterContext(tempfile.TemporaryDirectory())), queue.Queue(), [], opts={"decodeAtLeastMs": 135})
        r.wait = lambda token, path, seconds: {"ok": True, "failure": None, "firstPictureMs": 1, "fillMs": 1}
        r.open(next(load for load in rr.CLOUD["C"] if load["arm"] == "g8-v0"))
        query = rr.parse_qs(rr.urlsplit(device.open.call_args[0][0]).query)
        self.assertEqual((query["window"], rr.json.loads(query["opts"][0])), (["v0"], {"decodeAtLeastMs": 135}))


REGISTRY = (Path(__file__).parent / "telephony_registry.txt").read_text()


class Mobile(unittest.TestCase):
    def test_three_arms_each_go_first_once_a_block_in_an_order_the_seed_repeats(self):
        plan = rr.plan(["D"], 6, seed="s", table=rr.MOBILE)
        for block in (plan[:3], plan[3:]):
            self.assertEqual(sorted(p["opens"][0]["arm"] for p in block), ["exact", "level", "view"])
            for p in block:
                self.assertEqual(sorted(o["arm"] for o in p["opens"]), ["exact", "level", "view"])
        self.assertEqual(plan, rr.plan(["D"], 6, seed="s", table=rr.MOBILE))
        self.assertNotEqual([p["opens"] for p in plan], [p["opens"] for p in rr.plan(["D"], 6, seed="t", table=rr.MOBILE)])

    def test_a_pair_of_three_arms_is_whole_only_with_all_three(self):
        self.assertIsNone(rr.whole([row("view", cell="D"), row("exact", cell="D")], "D", 0, rr.MOBILE))
        self.assertTrue(rr.whole([row("view", cell="D"), row("exact", cell="D"), row("level", cell="D")], "D", 0, rr.MOBILE))

    def test_the_network_is_its_technology_and_signal_and_nothing_that_names_or_places_it(self):
        self.assertEqual(rr.network(REGISTRY), {"technology": "LTE", "nrState": "CONNECTED", "lteRsrpDbm": -89, "nrSsRsrpDbm": -95})
        self.assertEqual(rr.network(""), {"technology": None, "nrState": None, "lteRsrpDbm": None, "nrSsRsrpDbm": None})
        self.assertIsNone(rr.network(REGISTRY.replace("rsrp=-89", f"rsrp={rr.UNAVAILABLE}"))["lteRsrpDbm"])

    def test_a_phone_on_wifi_is_refused(self):
        with mock.patch.object(rr.Phone, "__init__", lambda self, dial: None):
            for status, refused in (("Wifi is enabled\n", True), ("Wifi is disabled\n", False)):
                with mock.patch.object(rr.Mobile, "shell", lambda self, *a, s=status: s if a[:2] == ("cmd", "wifi") else ""):
                    if refused:
                        self.assertRaises(SystemExit, rr.Mobile, "h")
                    else:
                        rr.Mobile("h")

    def test_the_data_goes_to_the_cells_in_priority_order_in_whole_blocks(self):
        d, t, j = (rr.pair_mb(c) for c in "DTJ")
        self.assertEqual(rr.allot(["D", "T", "J"], 6, (6 * d + 6 * t + 6 * j) / 1000), {"D": 6, "T": 6, "J": 6})
        self.assertEqual(rr.allot(["D", "T", "J"], 6, (5 * d + 2 * t) / 1000), {"D": 3, "T": 6, "J": 4})
        self.assertEqual(rr.allot(["D", "T", "J"], 6, d / 1000), {"D": 0, "T": 4, "J": 0})

    def test_the_goodput_is_the_opens_bytes_over_its_session_until_the_fill(self):
        self.assertEqual(rr.goodput({"ok": True, "wireBytes": 25_000_000, "connectAtMs": 1000, "fillMs": 3000}), 100)
        self.assertIsNone(rr.goodput({"ok": False}))

    def test_the_server_its_addresses_and_the_operator_are_not_left_in_a_row(self):
        secrets = rr.server_secrets("viewer.example.org", lambda name: ("viewer.example.org", [], ["203.0.113.7"]))
        text = rr.stripped("wss://viewer.example.org:4433 at 203.0.113.7", secrets)
        self.assertEqual(text, "wss://SERVER:4433 at SERVER_ADDRESS")


if __name__ == "__main__":
    unittest.main()
