#!/usr/bin/env python3
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import viewer_cells as v  # noqa: E402


class Plan(unittest.TestCase):
    def test_each_pair_holds_every_origin_arm_once(self):
        """Every pair of a cell opens each arm on each origin exactly once, so the hosts share the pair's hour."""
        opens = v.plan(["D"], 4, ["lab", "second"], "s")
        for p in range(4):
            got = sorted((o["origin"], o["arm"]) for o in opens if o["cell"] == "D" and o["pair"] == p)
            self.assertEqual(got, sorted((o, a["arm"]) for o in ("lab", "second") for a in v.CELLS["D"]))
            self.assertEqual(sorted(o["place"] for o in opens if o["cell"] == "D" and o["pair"] == p), list(range(6)))

    def test_seed_fixes_the_order_and_pairs_differ(self):
        """The same seed gives the same order; the pairs are not all in one order."""
        a, b = v.plan(["T"], 6, ["lab", "second"], "s"), v.plan(["T"], 6, ["lab", "second"], "s")
        self.assertEqual(a, b)
        orders = {tuple((o["origin"], o["arm"]) for o in a if o["cell"] == "T" and o["pair"] == p) for p in range(6)}
        self.assertGreater(len(orders), 1)

    def test_warm_ups_first_one_an_origin_a_client(self):
        """The warm-ups lead, one view open per origin per client, before any counted cell."""
        opens = v.plan(["J"], 2, ["lab", "second"], "s")
        warm = [o for o in opens if o["cell"] == "warm-up"]
        self.assertEqual(opens[:len(warm)], warm)
        self.assertEqual(sorted((o["origin"], o["client"]) for o in warm), [("lab", "ts"), ("lab", "ws"), ("second", "ts"), ("second", "ws")])

    def test_an_unknown_cell_is_refused(self):
        with self.assertRaises(SystemExit):
            v.plan(["Q"], 1, ["lab"], "s")


class Url(unittest.TestCase):
    def test_the_arm_by_the_viewers_own_parameters(self):
        """An arm is only the product's own `client` and `delivery`, plus the open's nonce; no lab parameter."""
        url = v.page_url("https://h", v.CELLS["T"][1], None, "n1")
        self.assertEqual(url, "https://h/?client=ws&run=n1")
        self.assertEqual(v.page_url("https://h", v.CELLS["D"][2], "s1", "n2"), "https://h/?series=s1&delivery=level&run=n2")
        self.assertEqual(v.page_url("https://h", v.CELLS["T"][0], None, "n3"), "https://h/?run=n3")

    def test_an_origin_is_a_scheme_and_host_only(self):
        self.assertEqual(v.parse_origin("lab=https://a.example:8443"), ("lab", "https://a.example:8443"))
        for bad in ("lab=https://a.example/x", "https://a.example", "Lab=https://a.example"):
            with self.assertRaises(ValueError):
                v.parse_origin(bad)


class Tab(unittest.TestCase):
    def test_own_tab_is_new_and_carries_the_nonce(self):
        """A tab listed before the open, even one showing the nonce, is never taken; nor a new tab without it."""
        listing = [
            {"id": "old", "url": "https://h/viewer-cells-n1", "webSocketDebuggerUrl": "ws://old"},
            {"id": "other", "url": "https://h/", "webSocketDebuggerUrl": "ws://other"},
            {"id": "mine", "url": "https://h/viewer-cells-n1", "webSocketDebuggerUrl": "ws://mine"},
        ]
        self.assertEqual(v.own_target({"old"}, listing, "n1")["id"], "mine")
        self.assertIsNone(v.own_target({"old", "mine"}, listing, "n1"))


class Rows(unittest.TestCase):
    def test_no_host_name_in_a_row(self):
        """Each origin's host is written as its name, wherever in the row it appears."""
        row = {"failure": "refused: https://pacs.example.org/series/x answered 404", "report": {"errors": {"pacs.example.org": 1}}}
        text = json.dumps(v.named(row, {"lab": "https://pacs.example.org"}))
        self.assertNotIn("pacs.example.org", text)
        self.assertIn("https://lab/series/x", text)

    def test_radio_reads_the_data_sim_and_drops_unavailable(self):
        registry = ("Phone Id=0 mDataRegState=1(OUT_OF_SERVICE) getRilDataRadioTechnology=13(LTE)\n"
                    "Phone Id=1 mDataRegState=0(IN_SERVICE) getRilDataRadioTechnology=20(NR) nrState=CONNECTED "
                    "CellSignalStrengthLte: rssi=-60 rsrp=-95 ssRsrp = 2147483647")
        self.assertEqual(v.radio(registry), {"technology": "NR", "nrState": "CONNECTED", "lteRsrpDbm": -95, "nrSsRsrpDbm": None})

    def test_measures_from_the_reports_own_steps(self):
        """A scroll's waits are its phase's slice of the report's steps; a step with no wait passed by unpainted."""
        steps = [[0, 20, 5]] + [[k, k, w] for k, w in enumerate([10, 20, 150, None, 30], start=1)]
        row = {"firstPictureMs": 900.0, "fillMs": 1500.0, "report": {"steps": steps},
               "phases": [{"step": "f106", "from": 1, "to": 6, "presses": []}, {"step": "p0", "from": 6, "to": 6, "presses": [{"ms": 42.0}]}]}
        m = v.measures(row)
        self.assertEqual(m["scroll: median wait, ms"], 25)
        self.assertEqual(m["scroll: longest wait, ms"], 150)
        self.assertEqual(m["scroll: steps over 100 ms"], 1)
        self.assertEqual(m["scroll: frames passed by unpainted"], 1)
        self.assertEqual(m["Lossless on frame 0, ms"], 42.0)
        self.assertEqual((m["first picture, ms"], m["fill of the window, ms"]), (900.0, 1500.0))

    def test_wire_counts_the_opens_own_bytes(self):
        rows = [{"kind": "open", "report": {"view": {"bytes": 3e6}}}, {"kind": "open", "failure": "x"}, {"kind": "start"}]
        self.assertEqual(v.wire_mb(rows), 3.0)


if __name__ == "__main__":
    unittest.main()
