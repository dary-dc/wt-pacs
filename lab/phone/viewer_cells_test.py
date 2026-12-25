#!/usr/bin/env python3
import argparse
import contextlib
import io
import itertools
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
from unittest import mock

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

    def test_each_block_puts_every_arm_first_once_and_the_origins_take_turns(self):
        """A block of as many pairs as the cell has arms leads with each arm once; each arm's opens alternate which origin goes first."""
        opens = v.plan(["D"], 6, ["lab", "second"], "s")
        firsts = [next(o for o in opens if o["cell"] == "D" and o["pair"] == p and o["place"] == 0) for p in range(6)]
        for block in (firsts[:3], firsts[3:]):
            self.assertEqual(sorted(o["arm"] for o in block), ["exact", "level", "view"])
        self.assertEqual([o["origin"] for o in firsts], ["lab", "second"] * 3)
        pair = sorted((o for o in opens if o["cell"] == "D" and o["pair"] == 1), key=lambda o: o["place"])
        self.assertEqual([o["arm"] for o in pair[0::2]], [o["arm"] for o in pair[1::2]])

    def test_warm_ups_first_one_an_origin_a_client(self):
        """The warm-ups lead, one view open per origin per client, before any counted cell."""
        opens = v.plan(["J"], 2, ["lab", "second"], "s")
        warm = [o for o in opens if o["cell"] == "warm-up"]
        self.assertEqual(opens[:len(warm)], warm)
        self.assertEqual(sorted((o["origin"], o["client"]) for o in warm), [("lab", "ts"), ("lab", "ws"), ("second", "ts"), ("second", "ws")])

    def test_exact_decode_reads_each_series_cold_then_cached(self):
        """Cell E opens each series cold and then cached, side by side, so no other open's wipe empties the cache between them."""
        opens = v.plan(["E"], 4, ["lab"], "s", ["a1", "c1", "b1"])
        for p in range(4):
            pair = sorted((o for o in opens if o["cell"] == "E" and o["pair"] == p), key=lambda o: o["place"])
            self.assertEqual([o["arm"] for o in pair], ["cold", "cached"] * 3)
            self.assertEqual([o["series"] for o in pair[0::2]], [o["series"] for o in pair[1::2]])
            self.assertEqual(sorted(o["series"] for o in pair[0::2]), ["a1", "b1", "c1"])
        self.assertGreater(len({next(o["series"] for o in opens if o["cell"] == "E" and o["pair"] == p) for p in range(4)}), 1)

    def test_frame_memory_pairs_hold_every_arm_on_every_series_and_lead_with_each_arm(self):
        """Each pair of M opens both arms on each series once; each block of two pairs leads with each arm once."""
        opens = v.plan(["M"], 6, ["lab"], "s", ["a1", "b1"])
        for p in range(6):
            got = sorted((o["arm"], o["series"]) for o in opens if o["cell"] == "M" and o["pair"] == p)
            self.assertEqual(got, sorted((a, s) for a in ("shared", "transferred") for s in ("a1", "b1")))
        firsts = [next(o["arm"] for o in opens if o["cell"] == "M" and o["pair"] == p and o["place"] == 0) for p in range(6)]
        for block in range(3):
            self.assertEqual(sorted(firsts[2 * block:2 * block + 2]), ["shared", "transferred"])

    def test_controller_cell_opens_its_servers_in_every_order_once_a_block(self):
        """Cell C: each pair one open a server, each block of six pairs every order of the three once, its own arm as warm-up."""
        servers = ["bbr", "bbr-bound", "cubic-restart"]
        p = v.plan(["C"], 12, servers, "s", ["dbts_a1"])
        self.assertEqual([o["origin"] for o in p[:3]], servers)
        self.assertEqual({o["arm"] for o in p}, {"jump"})
        orders = [tuple(o["origin"] for o in p if o["cell"] == "C" and o["pair"] == k) for k in range(12)]
        for block in (orders[:6], orders[6:]):
            self.assertEqual(sorted(block), sorted(itertools.permutations(servers)))
        self.assertNotEqual(orders[:6], orders[6:], "each block's orders shuffled again")

    def test_keep_alive_cell_opens_its_two_servers_in_both_orders_each_block_and_warms_up_without_the_hold(self):
        """Cell K: each pair one open a server, each block of two pairs both orders once; its warm-up presses Lossless with no hold."""
        servers = ["off", "on"]
        p = v.plan(["K"], 6, servers, "s", ["dbts_a1"])
        self.assertEqual([(o["origin"], o["steps"]) for o in p[:2]], [("off", "p0"), ("on", "p0")])
        self.assertEqual({o["steps"] for o in p if o["cell"] == "K"}, {"h120,p0"})
        orders = [tuple(o["origin"] for o in p if o["cell"] == "K" and o["pair"] == k) for k in range(6)]
        for block in (orders[:2], orders[2:4], orders[4:]):
            self.assertEqual(sorted(block), [("off", "on"), ("on", "off")])
        firsts = {tuple(o["origin"] for o in v.plan(["K"], 20, servers, "s") if o["cell"] == "K" and o["pair"] == k) for k in range(0, 20, 2)}
        self.assertEqual(len(firsts), 2, "the seed, not the pair's number, picks which server leads a block")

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

    def test_the_controller_cell_reads_the_exact_series(self):
        self.assertIn("delivery=exact", v.page_url("https://h", v.CELLS["C"][0], "dbts_a1", "n"))
        self.assertEqual(v.CELLS["C"][0]["during"], "j40")

    def test_frame_memory_arms_differ_by_pixels_alone(self):
        """Both of M's arms pass the lab's opts, so both take the lab's path; only `pixels` differs."""
        shared, transferred = (v.page_url("https://h", a, "b1", "n") for a in (v.CELLS["M"][1], v.CELLS["M"][0]))
        self.assertEqual(shared, "https://h/?series=b1&opts=%7B%22pixels%22%3A%22shared%22%7D&run=n")
        self.assertEqual(transferred, "https://h/?series=b1&opts=%7B%7D&run=n")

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
        """A scroll's waits are its phase's slice of the report's steps; a step with no wait passed by unpainted; 100 ms is not over."""
        steps = [[0, 20, 5]] + [[k, k, w] for k, w in enumerate([10, 100, 150, None, 30], start=1)]
        row = {"firstPictureMs": 900.0, "fillMs": 1500.0, "report": {"steps": steps},
               "phases": [{"step": "f106", "from": 1, "to": 6, "presses": []}, {"step": "p0", "from": 6, "to": 6, "presses": [{"ms": 42.0}]}]}
        m = v.measures(row)
        self.assertEqual(m["scroll: median wait, ms"], 65)
        self.assertEqual(m["scroll: longest wait, ms"], 150)
        self.assertEqual(m["scroll: steps over 100 ms"], 1)
        self.assertEqual(m["scroll: frames passed by unpainted"], 1)
        self.assertEqual(m["Lossless on frame 0, ms"], 42.0)
        self.assertEqual((m["first picture, ms"], m["fill of the window, ms"]), (900.0, 1500.0))

    def test_pss_sums_each_renderer_in_either_dumpsys_form(self):
        """`TOTAL PSS:` of the app summary, else the table's TOTAL row, one a process; nothing read is None, not 0."""
        dumps = ("pid 11\n** MEMINFO in pid 11 [x] **\n        TOTAL    51200    40000\n App Summary\n           TOTAL PSS:   51234   TOTAL RSS: 9\n"
                 "pid 12\n                TOTAL   20480    1000\n")
        self.assertEqual(v.total_pss_kib(dumps), 51234 + 20480)
        self.assertIsNone(v.total_pss_kib("pid 13\nNo process found for: 13\n"))
        self.assertIsNone(v.total_pss_kib(""))

    def test_sampling_keeps_each_answer_and_a_failed_one_as_none(self):
        answers = iter([100, OSError("adb"), 300])

        def pss():
            a = next(answers, 300)
            if isinstance(a, Exception):
                raise a
            return a
        rows, stop = v.sampling(pss, every_s=0.01)
        while len(rows) < 3:
            v.time.sleep(0.01)
        stop()
        self.assertEqual([kib for _, kib in rows[:3]], [100, None, 300])
        self.assertEqual([t for t, _ in rows], sorted(t for t, _ in rows))

    def test_an_interval_for_the_median_covers_95_percent_or_is_none(self):
        """6 to 8 differences: the extremes (96.9 to 99.2 %); 9: the second from each end (96.1 %); 5: none (93.8 %)."""
        self.assertEqual(v.median_interval([3, -1, 4, 1, 5, 9]), (-1, 9))
        self.assertEqual(v.median_interval([3, -1, 4, 1, 5, 9, 2, 6]), (-1, 9))
        self.assertEqual(v.median_interval([3, -1, 4, 1, 5, 9, 2, 6, 0]), (0, 6))
        self.assertIsNone(v.median_interval([1, 2, 3, 4, 5]))

    def test_frame_memory_rule_keeps_shared_only_when_lower_in_every_pair_and_no_slower(self):
        """Shared lower in all six pairs and its fill not shown slower: stays. One pair the other way, a tie, a killed shared
        renderer, or a fill slower in every pair: goes. Five pairs, or five with both fills: nothing."""
        def rows(shared_mib, fill_shared=1000, kill=None, pairs=6):
            out = []
            for p in range(pairs):
                for name, mib, fill in (("transferred", 900, 1000), ("shared", shared_mib[p], fill_shared)):
                    r = {"kind": "open", "cell": "M", "pair": p, "origin": "lab", "series": "b1", "arm": name, "ok": True,
                         "pss": [[0, 100 * 1024], [1, mib * 1024]], "report": {"fillMs": fill}}
                    if kill == (p, name):
                        r.update(ok=False, failure="Target crashed", report=None)
                    out.append(r)
            return out
        verdict = lambda opens: v.frame_memory_rule(opens)[0]
        self.assertTrue(verdict(rows([800] * 6)).endswith("shared stays"))
        self.assertTrue(verdict(rows([800] * 5 + [950])).endswith("shared goes"))
        self.assertTrue(verdict(rows([800] * 6, kill=(2, "shared"))).endswith("shared goes"))
        self.assertTrue(verdict(rows([800] * 6, fill_shared=1100)).endswith("shared goes"))
        self.assertTrue(verdict(rows([800] * 6, pairs=5)).endswith("rules nothing"))
        self.assertTrue(verdict(rows([900] * 6)).endswith("shared goes"))
        self.assertTrue(verdict(rows([800] * 6, kill=(0, "transferred"))).endswith("under 6 pairs with both fills, rules nothing"))

    def test_crossover_is_the_cold_bits_over_the_cached_decode(self):
        """2 MB a frame cold (the link's 15 frames, not the page's 20), 90 ms a frame cached at three decoders: 16 Mbit over
        30 ms, 533 Mbit/s."""
        opens = [{"cell": "E", "origin": "lab", "series": "b1", "arm": "cold", "ok": True,
                  "report": {"view": {"bytes": 30e6, "linkFrames": 15, "decodeMs": {"exact": 50}}, "frames": {"received": 20},
                             "device": {"cores": 8}}},
                 {"cell": "E", "origin": "lab", "series": "b1", "arm": "cached", "ok": True,
                  "report": {"view": {"bytes": 0, "decodeMs": {"exact": 90}}, "frames": {"received": 15}, "device": {"cores": 8}}}]
        self.assertIn("crossover 533 Mbit/s", v.crossover(opens)[0])

    def test_frame_memory_rule_reads_each_pairs_first_counted_open_and_the_fill_by_its_lower_bound(self):
        """A pair's arm is its first open that passed or was killed: a later open, or an earlier failed one not killed,
        does not move it. A pair with both renderers killed is void, not a loss. A fill interval straddling zero keeps
        shared."""
        def m(pair, arm, mib, fill=1000, ok=True, failure=None):
            return {"kind": "open", "cell": "M", "pair": pair, "origin": "lab", "series": "b1", "arm": arm, "ok": ok, "failure": failure,
                    "pss": [[0, 100 * 1024], [1, mib * 1024]], "report": {"fillMs": fill}}
        six = [r for p in range(6) for r in (m(p, "transferred", 900), m(p, "shared", 800))]
        verdict = lambda opens: v.frame_memory_rule(opens)[0]
        self.assertTrue(verdict(six + [m(0, "shared", 950)]).endswith("shared stays"))
        self.assertTrue(verdict([m(0, "shared", 950, ok=False, failure="x")] + six).endswith("shared stays"))
        killed = [m(6, a, 0, ok=False, failure="Target crashed") for a in ("transferred", "shared")]
        self.assertRegex(verdict(six + killed), r"^M b1 on lab: 6 pairs \(1 void.*shared stays$")
        straddling = [r for p, d in enumerate((-50, 10, 20, 30, 40, 50)) for r in (m(p, "transferred", 900), m(p, "shared", 800, 1000 + d))]
        self.assertTrue(verdict(straddling).endswith("interval -50 to 50; shared stays"))

    def test_decoders_are_the_cores_up_to_three(self):
        """client/transport/downloader.js's count: two cores, two decoders; eight, three; none given, three."""
        row = lambda cores: {"report": {"device": {"cores": cores} if cores else {}}}
        self.assertEqual([v.decoders(row(c)) for c in (2, 8, None)], [2, 3, 3])

    def test_decode_predictions_test_the_pages_three_refutations(self):
        """dbts_b1's cached decode inside 78–109 ms holds and outside refutes; the volumes' decode a megapixel over 25 %
        apart refutes it as constant; a cold dbts_b1 open's decode floor over 0.8 of its fill refutes, another series' is
        only counted."""
        def e(series, arm, ms, fill=1000, frames=10, cores=8):
            return {"cell": "E", "origin": "lab", "series": series, "arm": arm, "ok": True,
                    "report": {"view": {"decodeMs": {"exact": ms}}, "frames": {"received": frames}, "fillMs": fill, "device": {"cores": cores}}}
        per_mpix = 9.0
        same = [e(s, "cached", per_mpix * v.MEGAPIXELS[s]) for s in v.MEGAPIXELS]
        lines = v.decode_predictions(same + [e("dbts_b1", "cold", 90, fill=1000), e("dbts_a1", "cold", 90, fill=100)])
        self.assertEqual(lines[0], "E dbts_b1 on lab: cached decode a frame, median 77 ms, outside 78–109: refuted")
        self.assertTrue(lines[1].endswith("most over least 0%: holds"))
        self.assertEqual(lines[2], "E dbts_a1 on lab: cold decode floor ÷ fill, median 3.00, most 3.00, over 0.8 in 1 of 1")
        self.assertEqual(lines[3], "E dbts_b1 on lab: cold decode floor ÷ fill, median 0.30, most 0.30, over 0.8 in 0 of 1: holds")
        apart = [e("dbts_b1", "cached", 90), e("dbts_a1", "cached", 1.26 * 90 / v.MEGAPIXELS["dbts_b1"] * v.MEGAPIXELS["dbts_a1"]),
                 e("dbts_c1", "cached", 90 / v.MEGAPIXELS["dbts_b1"] * v.MEGAPIXELS["dbts_c1"]), e("dbts_b1", "cold", 90, fill=300)]
        lines = v.decode_predictions(apart)
        self.assertTrue(lines[0].endswith("inside 78–109: holds"))
        self.assertTrue(lines[1].endswith("most over least 26%: refuted as constant"))
        self.assertTrue(lines[2].endswith("over 0.8 in 1 of 1: refuted"))

    def test_memory_measures_carry_the_sampling_gaps(self):
        """The renderers' PSS sampled at 0, 1.2, 2.2 and 4.2 s: a median gap of 1 s, the longest 2 s."""
        row = {"cell": "M", "firstPictureMs": 1, "fillMs": 2, "phases": [], "report": {"fillMs": 2},
               "pss": [[0, 1], [1.2, 2], [2.2, None], [4.2, 3]]}
        m = v.measures(row)
        self.assertAlmostEqual(m["PSS samples: median gap, s"], 1.2)
        self.assertAlmostEqual(m["PSS samples: longest gap, s"], 2.0)

    def test_the_phone_sums_chromes_renderers_and_no_other_apps(self):
        """Run on a `ps` listing holding Chrome's renderer, its GPU process and another app's WebView renderer, the
        phone's command reads only Chrome's renderer."""
        bin_ = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, bin_)
        listing = ("  PID NAME\n 101 com.android.chrome\n 102 com.android.chrome:sandboxed_process0:org.chromium.content.app.SandboxedProcessService0:0\n"
                   " 103 com.android.chrome:privileged_process0\n 104 com.google.android.webview:sandboxed_process0:org.chromium.content.app.SandboxedProcessService0:0\n"
                   " 105 com.example.app:sandboxed_process0\n")
        for name, body in (("ps", f"cat <<'EOF'\n{listing}EOF"), ("dumpsys", 'echo "TOTAL PSS: $2"')):
            with open(os.path.join(bin_, name), "w") as f:
                f.write(f"#!/bin/sh\n{body}\n")
            os.chmod(os.path.join(bin_, name), 0o755)
        out = subprocess.run(["sh", "-c", v.RENDERERS_PSS_SH], capture_output=True, text=True, env={"PATH": f"{bin_}:/usr/bin:/bin"}).stdout
        self.assertEqual(v.total_pss_kib(out), 102)

    def test_wire_counts_the_opens_own_bytes(self):
        rows = [{"kind": "open", "report": {"view": {"bytes": 3e6}}}, {"kind": "open", "failure": "x"}, {"kind": "start"}]
        self.assertEqual(v.wire_mb(rows), 3.0)


class Evaluate(unittest.TestCase):
    def test_a_missing_context_is_retried_and_other_errors_are_not(self):
        """Chrome lists a tab before its page's context exists: that answer is retried, any other exception raised at once."""
        answers = [{"exceptionDetails": {"text": v.CONTEXT_LOST}}, {"result": {"value": 7}}]
        page = mock.Mock(call=lambda *a, **k: answers.pop(0))
        with mock.patch.object(v.time, "sleep"):
            self.assertEqual(v.evaluate(page, "x"), 7)
        page = mock.Mock(call=lambda *a, **k: {"exceptionDetails": {"text": "Uncaught"}})
        with self.assertRaises(RuntimeError):
            v.evaluate(page, "x")


END_REPORT = {"fillMs": 1400, "steps": [[0, 0, 5]], "view": {"bytes": 9e6, "at": 5000}, "series": {"delivery": "view"}}


class FakePage:
    """The page an open drives, answering each of the driver's expressions as the viewer would."""

    def __init__(self, wiped_left=0, viewer=True, seen=None, report=END_REPORT, step=None, at_loss=None, step_s=0):
        self.calls, self.wiped_left, self.viewer, self.report, self.at_loss, self.step_s = [], wiped_left, viewer, report, at_loss, step_s
        self.step = step or {"step": "j20", "from": 0, "to": 1, "presses": []}
        self.seen = seen or {"firstPictureMs": 900.0, "fillMs": 1500.0, "errors": [], "hidden": False}

    def call(self, method, **params):
        self.calls.append((method, params))
        if method != "Runtime.evaluate":
            return {}
        e = params["expression"]
        answers = {v.WIPE_JS: self.wiped_left, "globalThis.__cells?.watching === true": self.viewer, v.LOADED_JS: '"wt-pacs series" at /?run=n',
                 "__cells": self.seen, v.FILL_VIEW_JS: {"bytes": 2.5e6, "at": 1420}, v.PAGE_BYTES_JS: 1000}
        if e in answers:
            return {"result": {"value": answers[e]}}
        if "__cells.lossWanted = true" in e:
            return {"result": {"value": self.at_loss}}
        if e.startswith("(async () =>") and not e.endswith("return await report(); })()"):
            time.sleep(self.step_s)
        if e.startswith("(async () =>"):
            return {"result": {"value": self.report if e.endswith("return await report(); })()") else self.step}}
        return {"result": {"value": True}}


class FakeBrowser:
    port = 1

    def __init__(self, wifi=False):
        self.urls, self.wifi, self.pss_calls, self.switched = [], wifi, 0, []

    def switch_wifi(self, what):
        self.switched.append(what)

    def setting(self, name):
        return "0"

    def pss(self):
        self.pss_calls += 1
        return 1024

    def open(self, url):
        self.urls.append(url)

    def state(self):
        return {"wifi": self.wifi}

    def version(self):
        return None

    def network_events(self):
        return []

    def radio_over(self, seconds):
        self.held = seconds
        return {"chromeUid": 10245, "lines": []}


def opened(page, arm=v.WARM_UPS[0], browser=None):
    browser = browser or FakeBrowser()
    tabs = lambda port: [{"id": "mine", "url": u, "webSocketDebuggerUrl": "ws://mine"} for u in browser.urls]
    with mock.patch.object(v.devtools, "tabs", tabs), mock.patch.object(v.devtools, "Page", lambda url, timeout: page):
        return v.run_open(browser, "https://h", arm, None)


class Open(unittest.TestCase):
    def test_an_open_wipes_its_origin_and_loads_with_the_cache_off(self):
        """The tab's HTTP cache is off before the viewer loads; storage left after the wipe fails the open."""
        page = FakePage()
        self.assertTrue(opened(page)["ok"])
        methods = [m for m, p in page.calls if m != "Runtime.evaluate"]
        self.assertLess(methods.index("Network.setCacheDisabled"), methods.index("Page.navigate"))
        self.assertIn(("Network.setCacheDisabled", {"cacheDisabled": True}), page.calls)
        row = opened(FakePage(wiped_left=1))
        self.assertFalse(row["ok"])
        self.assertIn("not emptied", row["failure"])

    def test_a_cached_open_keeps_the_origins_storage_and_fails_unless_every_frame_came_from_it(self):
        """E's cached arm runs no wipe; a report with fewer frames from the cache than received fails the open."""
        page = FakePage(report={**END_REPORT, "view": {"fromCache": 15}, "frames": {"received": 15}})
        self.assertTrue(opened(page, v.CELLS["E"][1])["ok"])
        self.assertNotIn(v.WIPE_JS, [p.get("expression") for _, p in page.calls])
        row = opened(FakePage(report={**END_REPORT, "view": {"fromCache": 3}, "frames": {"received": 15}}), v.CELLS["E"][1])
        self.assertEqual(row["failure"], "not from the cache: 3 of 15 frames")

    def test_a_memory_open_samples_the_renderers_from_before_the_navigation(self):
        page = FakePage()
        browser = FakeBrowser()
        row = opened(page, v.CELLS["M"][1], browser)
        self.assertTrue(row["ok"])
        self.assertGreaterEqual(browser.pss_calls, 1)
        self.assertEqual(row["pss"][0][1], 1024)
        self.assertNotIn("pss", opened(FakePage()))

    def test_the_view_bytes_at_the_fill_are_kept_beside_the_ends(self):
        """The row keeps the report read when the fill was seen, apart from the one read at the end of the open."""
        row = opened(FakePage())
        self.assertEqual(row["fillView"], {"bytes": 2.5e6, "at": 1420})
        self.assertEqual(row["report"]["view"]["bytes"], 9e6)
        self.assertAlmostEqual(v.goodput(row), 2.5e6 * 8 / 1400e3)

    def test_a_report_without_steps_is_named_with_its_schema(self):
        """A viewer whose report has no steps fails the open by that cause and its schema, before any step is timed."""
        row = opened(FakePage(step={"schema": 3}))
        self.assertTrue(row["failure"].startswith(v.NO_STEPS))
        self.assertIn("schema 3", row["failure"])

    def test_a_page_that_is_not_the_viewer_is_named(self):
        """On a host whose / is its list, the open fails saying which page loaded."""
        row = opened(FakePage(viewer=False))
        self.assertTrue(row["failure"].startswith(v.NOT_THE_VIEWER))
        self.assertIn("wt-pacs series", row["failure"])

    def test_a_garbled_answer_fails_the_open_not_the_run(self):
        row = opened(FakePage(seen={"errors": [], "hidden": False}))
        self.assertFalse(row["ok"])


class Hold(unittest.TestCase):
    def test_a_hold_leaves_the_page_alone_and_the_press_follows_it(self):
        """`h120,p0`: the hold drives the phone, not the page, for 120 s; then Lossless is pressed on the page; both phases kept in order."""
        page, browser = FakePage(step={"step": "p0", "from": 1, "to": 2, "presses": [{"ms": 300.0, "filled": True}]}), FakeBrowser()
        row = opened(page, arm=v.CELLS["K"][0], browser=browser)
        self.assertTrue(row["ok"], row["failure"])
        self.assertEqual(browser.held, 120)
        self.assertEqual([ph["step"] for ph in row["phases"]], ["h120", "p0"])
        self.assertEqual(row["phases"][0]["radio"]["chromeUid"], 10245)
        self.assertLessEqual(row["phases"][0]["fromMs"], row["phases"][0]["toMs"])
        steps = [p["expression"] for m, p in page.calls if m == "Runtime.evaluate" and '"h120"' in p["expression"]]
        self.assertEqual(steps, [], "the hold sent nothing to the page")

    def test_the_phone_counts_its_radios_on_battery_over_the_hold_and_keeps_only_their_lines(self):
        """On the phone: the charger taken away before batterystats is reset, given back after it is read, even when the
        read fails; of the dump only the radio and network lines and the uid headings are kept."""
        dump = ("Statistics since last charge:\n  Time on battery: 2m 0s 3ms (100.0%) realtime\n  Screen on: 2m 0s 1ms (100.0%) 0x\n"
                "  Mobile radio active: 41s 200ms (34.3%) 6x\n  Mobile network: 12.0KB received, 3.0KB sent (packets 20 received, 18 sent)\n"
                "  Wake lock com.example.private:sync realtime\n  u0a245:\n    Wi-Fi network: 0B received, 0B sent (packets 0 received, 0 sent)\n")
        calls, failing = [], []

        def shell(*args):
            calls.append(" ".join(args))
            if args == ("dumpsys", "batterystats") and failing:
                raise subprocess.TimeoutExpired("adb", 60)
            return {"dumpsys package com.android.chrome": "    userId=10245\n", "dumpsys batterystats": dump}.get(" ".join(args), "")
        phone = v.Phone.__new__(v.Phone)
        phone.shell = shell
        with mock.patch.object(v.time, "sleep") as slept:
            got = phone.radio_over(120)
        slept.assert_called_once_with(120)
        self.assertEqual(calls[1:], ["dumpsys battery unplug", "dumpsys batterystats --reset", "dumpsys batterystats", "dumpsys battery reset"])
        self.assertEqual(got["chromeUid"], 10245)
        self.assertEqual(got["lines"], ["Time on battery: 2m 0s 3ms (100.0%) realtime", "Screen on: 2m 0s 1ms (100.0%) 0x",
                                        "Mobile radio active: 41s 200ms (34.3%) 6x",
                                        "Mobile network: 12.0KB received, 3.0KB sent (packets 20 received, 18 sent)", "u0a245:",
                                        "Wi-Fi network: 0B received, 0B sent (packets 0 received, 0 sent)"])
        failing.append(True)
        with mock.patch.object(v.time, "sleep"), self.assertRaises(subprocess.TimeoutExpired):
            phone.radio_over(120)
        self.assertEqual(calls[-1], "dumpsys battery reset")


class Switch(unittest.TestCase):
    def test_wifi_is_switched_on_schedule_and_left_enabled(self):
        """The schedule's switches in order, each timed; one left early by the open's end still leaves Wi-Fi enabled."""
        b = FakeBrowser()
        done = v.switching(b, ((0.01, "disable"), (0.02, "enable")))
        time.sleep(0.2)
        self.assertEqual([s["what"] for s in done()], ["disable", "enable"])
        self.assertEqual(b.switched, ["disable", "enable"])
        for gone in (((0.0, "disable"), (30, "enable")), ((30, "disable"), (40, "enable"))):
            b = FakeBrowser()
            done = v.switching(b, gone)
            time.sleep(0.1)
            done()
            self.assertEqual(b.switched[-1], "enable")

    def test_each_switch_keeps_when_its_command_was_issued_and_returned(self):
        """The command's own time is bounded: issued before it ran, returned after."""
        b = FakeBrowser()
        b.switch_wifi = lambda what: (time.sleep(0.05), b.switched.append(what))
        done = v.switching(b, ((0.0, "disable"),))
        time.sleep(0.3)
        first = done()[0]
        self.assertGreaterEqual(first["s"] - first["issued"], 0.05)

    def test_on_demand_opens_without_a_fill_and_carries_its_preset(self):
        """S's on-demand arm waits for the first picture alone, names its preset in the URL, and keeps its switches."""
        b = FakeBrowser()
        page = FakePage(seen={"firstPictureMs": 900.0, "fillMs": None, "errors": [], "hidden": False})
        with mock.patch.object(v, "WIFI_SWITCH", ()):
            row = opened(page, {**v.CELLS["S"][1], "switch": ((0.0, "disable"), (0.0, "enable"))}, b)
        self.assertTrue(row["ok"], row.get("failure"))
        self.assertIsNone(row["fillMs"])
        self.assertFalse([p for m, p in page.calls if "__cells.fillMs !== null" in p.get("expression", "")], "no wait for a fill")
        self.assertEqual(b.switched, ["disable", "enable"])
        self.assertEqual([s["what"] for s in row["switches"]], ["disable", "enable"])
        url = next(p["url"] for m, p in page.calls if m == "Page.navigate")
        self.assertIn("preset=on-demand", url)
        self.assertIn("preset=nearby", v.page_url("https://h", v.CELLS["S"][0], None, "n"))

    def test_across_the_switch_reads_the_steps_from_wifi_off_to_the_walks_end(self):
        """Waits before Wi-Fi off are the baseline; the steps painted are those after it until one waits over 100 ms or goes unpainted."""
        steps = [[1000 + 937 * k, k + 1, 20] for k in range(40)]
        steps[10][2], steps[12][2], steps[30][2], steps[38][2] = 60, 2400, None, 900
        row = {"phases": [{"step": "f937", "from": 0, "to": 40, "startMs": 1000, "presses": []}],
               "switches": [{"what": "disable", "issued": 7.9, "s": 8.0}, {"what": "enable", "issued": 19.9, "s": 20.0}],
               "report": {"steps": steps, "errors": {"session": 1}}}
        m = v.across_switch(row)
        self.assertEqual(m["S: longest wait before the switch, ms"], 20)
        self.assertEqual(m["S: longest wait across it, ms"], 2400)
        self.assertEqual(m["S: steps across it over 100 ms"], 2)
        self.assertEqual(m["S: steps across it passed by unpainted"], 1)
        self.assertEqual(m["S: steps painted after Wi-Fi off"], 3)
        self.assertEqual(m["S: errors"], 1)
        self.assertEqual(v.across_switch({**row, "switches": [{"what": "disable", "issued": 7.9, "s": 8.0}]}), {"S: switches done": 1})
        steps[11][2] = None
        self.assertEqual(v.across_switch(row)["S: steps painted after Wi-Fi off"], 2, "an unpainted step ends the steps painted")

    def test_a_wait_asked_while_the_switch_ran_is_counted_after_it(self):
        """The split is at the command's issue, not its return: a step asked between the two counts across the switch."""
        steps = [[1000 + 160 * k, k + 1, 20] for k in range(60)]
        steps[41][2] = 2400
        row = {"phases": [{"step": "f160", "from": 0, "to": 60, "startMs": 1000, "presses": []}],
               "switches": [{"what": "disable", "issued": 6.4, "s": 6.9}, {"what": "enable", "issued": 8.0, "s": 8.2}],
               "report": {"steps": steps}}
        m = v.across_switch(row)
        self.assertEqual((steps[41][0] - 1000) / 1000, 6.56)
        self.assertEqual((m["S: longest wait before the switch, ms"], m["S: longest wait across it, ms"]), (20, 2400))


def poll_at(t, **view):
    bytes_, frames = (1.0e6, 3) if t <= 10_100 else (1.4e6, 4) if t <= 10_600 else (2.0e6, 6)
    slow = 60 if t == 10_900 else 0
    return {"view": {"at": t + 8 + slow - 8710, "window": 16, "linkFrames": frames, "linkOwed": 13, "decodedAhead": 2, "bytes": bytes_, **view},
            "openMs": t + 10 + slow - 8710, "nowMs": t + 15 + slow - 8710, "slice": 1, "hostMs": [t, t + 20 + slow]}


def owed_row(arm="nearby", loss=(10_220, 10_400), clocks=(10, 30), **view):
    """Polls every 100 ms from 10 000 on this host's ms, each 20 ms long but 10 900's, 80 ms with the page's clock off its middle; one frame arrives after 10 100 and two after 10 600; Wi-Fi's
    address gone between 10 220 and 10 400, its clock checks 10 ms apart within 30 ms of spreads, the steps' clock 8 710 ms behind this host's."""
    return {"cell": "O", "arm": arm, "ok": True, "firstPictureMs": 900, "polls": [poll_at(t, **view) for t in range(10_000, 12_001, 100)],
            "loss": {"hostMs": list(loss), "lines": ["Deleted 30: wlan0    inet 192.0.2.7/24 scope global wlan0"], "clocksApart": clocks},
            "switches": [{"what": "disable", "issuedMs": 10_050, "returnedMs": 10_110}, {"what": "enable", "issuedMs": 22_050, "returnedMs": 22_100}],
            "phases": [{"step": "f937", "from": 0, "to": 4, "startMs": 1000, "presses": []}],
            "report": {"steps": [[1000, 1, 20], [1937, 2, 400], [2874, 3, None], [3811, 4, 30]], "errors": {}}}


def ip_rows(event_ms, receipt_ms, zone_ms=3_600_000, interface="wlan0", family="inet 192.0.2.7/24"):
    """`ip -timestamp monitor`'s lines for an address removal at `event_ms` on the phone's clock, stamped in a zone `zone_ms` ahead of UTC."""
    local = event_ms + zone_ms
    stamp = time.strftime("%a %b %e %H:%M:%S %Y", time.gmtime(local // 1000)) + f" {int(local % 1000 * 1000)} usec"
    return [{"source": "ip", "line": f"Timestamp: {stamp}", "host_ms": receipt_ms},
            {"source": "ip", "line": f"Deleted 30: {interface}    {family} scope global {interface}", "host_ms": receipt_ms},
            {"source": "ip", "line": "       valid_lft forever preferred_lft forever", "host_ms": receipt_ms}]


HOST = 1_766_000_000_000
# The phone's clock 3 s behind this host's, read between two host reads 20 ms apart: host − phone is 2 990 to 3 010 ms.
CLOCK = {"source": "clock", "phone_ms": HOST - 2990, "host_before_ms": HOST, "host_after_ms": HOST + 20}


class FramesOwed(unittest.TestCase):
    def test_a_round_is_valid_only_with_a_frame_owed_at_the_loss_by_the_count_bound(self):
        """Void: no loss, no time of it, no poll surely before it or surely RESIDUE_DRAIN_S after it, no count, or no frame
        owed at the first poll that did not arrive by the second; bytes landing across the loss do not void it."""
        self.assertIsNone(v.void(owed_row()))
        self.assertEqual(v.void({**owed_row(), "polls": []}), "no loss")
        self.assertEqual(v.void({**owed_row(), "switches": []}), "no loss")
        self.assertEqual(v.void({**owed_row(), "loss": None}), "no time of the loss in the phone's events")
        self.assertEqual(v.void(owed_row(loss=(10_010, 10_100))), "no read of the view on both sides of the loss")
        self.assertEqual(v.void(owed_row(loss=(11_700, 11_850))), "no read of the view on both sides of the loss")
        self.assertEqual(v.void(owed_row(linkOwed=None)), "no count of the frames owed")
        self.assertEqual(v.void(owed_row(linkFrames=None)), "no count of the frames owed")
        self.assertEqual(v.void(owed_row(linkOwed=0)), "no frame surely owed")
        self.assertIsNone(v.void(owed_row(loss=(10_150, 10_400))), "a frame came across the loss from 10 000's poll; 12 of 13 were still owed")
        self.assertIsNone(v.void(owed_row("on-demand", window=1)), "on demand's window is one frame; what is owed decides")

    def test_the_polls_either_side_of_the_loss_are_taken_at_its_bounds(self):
        """A poll ending at the loss's earliest is before it; one starting RESIDUE_DRAIN_S after its latest is after it;
        a millisecond either way takes the next poll out, across which the one frame owed arrives."""
        self.assertIsNone(v.void(owed_row(loss=(10_220, 10_400), linkOwed=1)))
        self.assertEqual(v.void(owed_row(loss=(10_219, 10_400), linkOwed=1)), "no frame surely owed")
        self.assertEqual(v.void(owed_row(loss=(10_220, 10_401), linkOwed=1)), "no frame surely owed")
        self.assertEqual([p["hostMs"][0] for p in v.around_loss(owed_row())], [10_200, 10_600])

    def test_the_loss_is_placed_on_the_steps_clock_with_its_error_and_the_bytes_return(self):
        """The loss's middle less the page's clock from the shortest poll; its error the loss's half width and that poll's half
        time; the margin and what was owed from the last poll before it; the bytes' return bounded from the polls."""
        m = v.across_loss(owed_row())
        self.assertEqual(m["O: the loss on the steps' clock, error, ms"], 90 + 10)
        self.assertEqual((m["O: longest wait before the switch, ms"], m["O: longest wait across it, ms"]), (20, 400))
        self.assertEqual((m["O: steps across it over 100 ms"], m["O: steps across it passed by unpainted"]), (1, 1))
        self.assertEqual((m["O: frames owed at the loss, at least"], m["O: frames owed at the poll before the loss"]), (13, 13))
        self.assertEqual((m["O: window at the loss"], m["O: frames decoded ahead at the loss"]), (16, 2))
        self.assertEqual(v.across_loss(owed_row(loss=(10_150, 10_400)))["O: frames owed at the loss, at least"], 12)
        self.assertEqual((m["O: the command's own time, ms"], m["O: Wi-Fi's address gone, after the command returned, ms"]), (60, 200))
        self.assertEqual(m["O: the loss, after the first picture, ms"], 1600 + 5 - 900)
        self.assertEqual((m["O: no bytes after the loss, at least, ms"], m["O: bytes again after the loss, at most, ms"]), (200, 10_720 - 10_220))
        self.assertNotIn("O: steps painted after Wi-Fi off", m)

    def test_on_demands_loss_is_timed_from_frame_8s_ask(self):
        row = owed_row("on-demand")
        row["report"]["steps"][3][1] = 8
        self.assertEqual(v.across_loss(row)["O: Wi-Fi off, after frame 8's ask, ms"], 1600 - 3811)

    def test_wifis_address_removal_is_read_from_the_phones_events_on_this_hosts_clock(self):
        """The `ip -timestamp` stamp, its zone taken from its receipt, through the nearest clock check: within that check's
        spread, and no later than the receipt; another interface's, one received before the command, or one with no stamp is not it."""
        event = HOST + 5000.5
        got = v.loss_at([CLOCK, *ip_rows(event - 3000, event + 15)], HOST + 1000)
        self.assertEqual([round(x) for x in got["hostMs"]], [round(event - 10), round(event + 10)])
        self.assertEqual(round(v.loss_at([CLOCK, *ip_rows(event - 3000, event + 3)], HOST)["hostMs"][1]), round(event + 3), "the receipt bounds it")
        self.assertEqual(round(v.loss_at([CLOCK, *ip_rows(event - 3000, event + 50, zone_ms=-5 * 3_600_000)], HOST)["hostMs"][0]), round(event - 10))
        self.assertIsNone(v.loss_at([CLOCK, *ip_rows(event - 3000, event + 15, interface="rmnet0")], HOST))
        self.assertIsNone(v.loss_at([CLOCK, *ip_rows(event - 3000, event + 15)], event + 16), "received before the command")
        self.assertIsNone(v.loss_at([CLOCK, ip_rows(event - 3000, event + 15)[1]], HOST), "no stamp")
        self.assertIsNone(v.loss_at(ip_rows(event - 3000, event + 15), HOST), "no clock check")
        far = {**CLOCK, "phone_ms": CLOCK["phone_ms"] + 60_000 - 40, "host_before_ms": HOST + 60_000, "host_after_ms": HOST + 60_100}
        self.assertEqual(round(v.loss_at([far, CLOCK, *ip_rows(event - 3000, event + 50)], HOST)["hostMs"][0]), round(event - 10), "the nearest check")

    def test_the_loss_runs_from_wifis_first_address_removal_to_its_last_within_a_second(self):
        """The emulator removes its IPv6 addresses, then its IPv4 one 35–103 ms later: the loss spans them; a removal received
        over ADDRESSES_GONE_S after the first is another loss's."""
        event = HOST + 5000
        six, four, later = (ip_rows(event - 3000 + d, event + d + 15, family=f) for d, f in
                            ((0, "inet6 fec0::1/64"), (90, "inet 10.0.2.16/24"), (1100, "inet 10.0.2.17/24")))
        got = v.loss_at([CLOCK, *six, *four, *later], HOST)
        self.assertEqual([round(x) for x in got["hostMs"]], [event - 10, event + 100])
        self.assertEqual([line.split()[4] for line in got["lines"]], ["fec0::1/64", "10.0.2.16/24"])

    def test_frames_asked_after_the_loss_are_not_owed_at_it(self):
        """What was owed is read at the poll before the loss: asks made after it, owed at the poll after, count for nothing."""
        row = owed_row(linkOwed=0)
        row["polls"] = [{**p, "view": {**p["view"], "linkOwed": 5}} if p["hostMs"][0] >= 10_600 else p for p in row["polls"]]
        self.assertEqual(v.void(row), "no frame surely owed")

    def test_the_frames_arrived_between_the_two_polls_are_taken_off_what_was_owed(self):
        """Two owed, one arrives across the loss: one still owed, valid; two arrive: none surely owed, void."""
        self.assertIsNone(v.void(owed_row(loss=(10_150, 10_400), linkOwed=2)))
        self.assertEqual(v.across_loss(owed_row(loss=(10_150, 10_400), linkOwed=2))["O: frames owed at the loss, at least"], 1)
        self.assertEqual(v.void(owed_row(loss=(10_220, 10_450), linkOwed=2)), "no frame surely owed")

    def test_a_loss_whose_clock_cannot_be_trusted_is_void(self):
        """An interval whose earliest is past its latest, no clock check on each side, or checks whose offsets are further
        apart than their spreads allow (the phone's clock stepped) void the round; offsets apart by their spreads are kept."""
        self.assertEqual(v.void(owed_row(loss=(10_401, 10_400))), "the loss's interval is inverted")
        self.assertIsNone(v.void(owed_row(loss=(10_400, 10_400))))
        self.assertEqual(v.void(owed_row(clocks=None)), "no clock check on each side of the loss")
        self.assertEqual(v.void(owed_row(clocks=(31, 30))), "the phone's clock moved across the loss")
        self.assertIsNone(v.void(owed_row(clocks=(30, 30))))

    def test_the_clock_checks_either_side_of_the_removals_are_compared(self):
        """The last check ending before the first removal's receipt and the first starting after the last's: their offsets'
        distance and their half spreads summed; None without one on each side."""
        event = HOST + 5000
        later = {"source": "clock", "phone_ms": HOST + 10_000 - 2990 + 25, "host_before_ms": HOST + 10_000, "host_after_ms": HOST + 10_040}
        farther = {**later, "phone_ms": later["phone_ms"] + 500, "host_before_ms": HOST + 20_000, "host_after_ms": HOST + 20_040}
        earlier = {**CLOCK, "phone_ms": CLOCK["phone_ms"] - 10_400, "host_before_ms": HOST - 10_000, "host_after_ms": HOST - 9_980}
        got = v.loss_at([earlier, CLOCK, later, farther, *ip_rows(event - 3000, event + 15)], HOST)
        self.assertEqual(got["clocksApart"], [15, 30])
        self.assertIsNone(v.loss_at([CLOCK, *ip_rows(event - 3000, event + 15)], HOST)["clocksApart"])
        self.assertIsNone(v.loss_at([later, *ip_rows(event - 3000, event + 15)], HOST)["clocksApart"])

    def test_a_removal_is_stamped_only_by_the_line_just_before_it(self):
        """A stamp followed by another line, then a removal, leaves that removal unstamped."""
        event = HOST + 5000
        stamp, removal, rest = ip_rows(event - 3000, event + 15)
        self.assertIsNone(v.loss_at([CLOCK, stamp, rest, removal], HOST))

    def test_the_rule_counts_void_rounds_apart_and_gives_nearbys_verdict_from_ten_valid(self):
        """Void rounds are named and left out of the verdict; nearby rides out the loss with 9 of 10 valid unharmed."""
        clean = owed_row()
        clean["report"]["steps"] = [[1000 + 937 * k, k + 1, 20] for k in range(4)]
        opens = [clean] * 9 + [owed_row()] + [owed_row(linkOwed=0)] * 2 + [owed_row("on-demand")]
        lines = v.owed_rule(opens)
        self.assertEqual(lines[0], "O nearby: 10 valid; 0 failed after the loss; 2 void: 2 no frame surely owed; 0 missed before it")
        self.assertTrue(lines[1].endswith("9 of 10: rides out the loss"), lines[1])
        self.assertTrue(v.owed_rule([clean] * 8 + [owed_row()] * 2)[1].endswith("8 of 10: pays the loss"))
        self.assertTrue(v.owed_rule([clean] * 9)[1].endswith("no verdict"))
        self.assertEqual(lines[2], "O on-demand: 1 valid; 0 failed after the loss; 0 void; 0 missed before it")
        self.assertIn("unpainted in 1 of 1", lines[3])

    def test_an_open_failed_after_the_disable_counts_against_its_arm_and_one_failed_before_it_is_a_miss(self):
        """A failure seen at or after the disable was issued enters the verdict, whatever its void reason: nearby's as not
        riding out, on demand's as a step unpainted, listed by failure; one seen before it is a miss, listed by reason."""
        clean = owed_row()
        clean["report"]["steps"] = [[1000 + 937 * k, k + 1, 20] for k in range(4)]
        broke = {**owed_row(), "ok": False, "failure": "error: the session was lost", "failedMs": 10_050, "polls": []}
        early = {**owed_row(), "ok": False, "failure": "the first picture: timed out", "failedMs": 10_049}
        self.assertEqual([v.failed_after_loss(r) for r in (broke, early, {**early, "switches": []}, clean)], [True, False, False, False])
        lines = v.owed_rule([clean] * 9 + [broke] + [early] * 3)
        self.assertEqual(lines[0], "O nearby: 9 valid; 1 failed after the loss: 1 error: the session was lost; 0 void; "
                                   "3 missed before it: 3 the first picture: timed out")
        self.assertTrue(lines[1].endswith("9 of 10: rides out the loss"), lines[1])
        self.assertTrue(v.owed_rule([clean] * 9 + [broke] * 2)[1].endswith("first 10 counted of 11: 9 of 10: rides out the loss"))
        demand = v.owed_rule([{**owed_row("on-demand"), "report": clean["report"]}] + [{**broke, "arm": "on-demand"}])
        self.assertIn("unpainted in 1 of 2", demand[1])
        rows = [{**clean, "kind": "open"}] * 9 + [{**owed_row("on-demand"), "kind": "open"}] * 10
        self.assertFalse(v.owed_enough(rows + [{**early, "kind": "open"}]))
        self.assertTrue(v.owed_enough(rows + [{**broke, "kind": "open"}]))

    def test_nearbys_verdict_is_read_on_its_first_ten_counted_and_two_not_riding_out_decide_it_early(self):
        """Run order fixes the ten: later opens do not move it either way; under ten counted, two that did not ride out
        (failed after the loss or harmed) read pays the loss, one reads no verdict."""
        clean = owed_row()
        clean["report"]["steps"] = [[1000 + 937 * k, k + 1, 20] for k in range(4)]
        broke = {**owed_row(), "ok": False, "failure": "error: the session was lost", "failedMs": 10_050, "polls": []}
        verdict = lambda opens: v.owed_rule(opens)[1].split(": ", 1)[1]
        self.assertEqual(verdict([clean] * 9 + [owed_row()] * 5), "9 of 10: rides out the loss")
        self.assertEqual(verdict([owed_row()] * 2 + [clean] * 12), "8 of 10: pays the loss")
        self.assertEqual(verdict([clean] * 8 + [broke] * 2 + [clean] * 4), "8 of 10: pays the loss")
        unpainted = owed_row()
        unpainted["report"]["steps"] = [[1000, 1, 20], [1937, 2, 30], [2874, 3, None], [3811, 4, 30]]
        self.assertEqual(verdict([clean] * 3 + [unpainted] * 2), "3 of 5: pays the loss")
        slow = owed_row()
        slow["report"]["steps"] = [[1000, 1, 20], [1937, 2, 400], [2874, 3, 30], [3811, 4, 30]]
        self.assertEqual(verdict([clean] * 3 + [slow] * 2), "3 of 5: pays the loss")
        self.assertEqual(verdict([clean] * 3 + [broke] * 2), "3 of 5: pays the loss")
        self.assertEqual(verdict([clean] * 3 + [broke, owed_row()]), "3 of 5: pays the loss")
        self.assertEqual(verdict([clean] * 3 + [broke]), "3 of 4: fewer than 10 counted: no verdict")
        self.assertEqual(verdict([clean] * 3 + [owed_row(linkOwed=0)] * 2 + [broke]), "3 of 4: fewer than 10 counted: no verdict")
        self.assertIn("first 4 counted of 4", v.owed_rule([clean] * 3 + [broke])[1])

    def test_a_failure_read_at_the_opens_end_after_the_loss_is_stamped_and_counted(self):
        """A page found hidden once the walk is over, read with no exception, fails the open with its failure's time
        after the disable, so it counts in its arm."""
        b = FakeBrowser()
        later = time.time() * 1000 + 60_000
        b.network_events = lambda: [{**CLOCK, "host_before_ms": later, "host_after_ms": later + 20}, *ip_rows(later - 3000, later + 15)]
        seen = {"firstPictureMs": 900.0, "fillMs": None, "errors": [], "hidden": True}
        page = FakePage(seen=seen, at_loss=poll_at(0), step_s=0.3)
        row = opened(page, {**v.CELLS["O"][0], "loss": "true", "cell": "O"}, b)
        self.assertEqual(row["failure"], "the page was hidden")
        self.assertTrue(v.failed_after_loss(row))
        self.assertTrue(v.counted(row))

    def test_a_view_not_read_in_the_poll_after_the_loss_voids_the_round(self):
        """The report reuses the view's last answer when its call fails: an `after` poll whose view is older than the
        poll's own span is void; one read inside it is kept."""
        row = owed_row()
        _, after = v.around_loss(row)
        span = after["hostMs"][1] - after["hostMs"][0]
        after["view"] = {**after["view"], "at": after["openMs"] - span}
        self.assertIsNone(v.void(row))
        after["view"] = {**after["view"], "at": after["openMs"] - span - 1}
        self.assertEqual(v.void(row), "the view after the loss was not read in its poll")
        after["view"] = {**after["view"], "at": None}
        self.assertEqual(v.void(row), "the view after the loss was not read in its poll")

    def test_the_run_stops_once_each_arm_has_ten_valid_opens(self):
        rows = [{**owed_row(), "kind": "open"}] * 10 + [{**owed_row("on-demand"), "kind": "open"}] * 9
        self.assertFalse(v.owed_enough(rows))
        self.assertFalse(v.owed_enough(rows + [{**owed_row("on-demand", linkOwed=0), "kind": "open"}]), "a void open does not count")
        self.assertTrue(v.owed_enough(rows + [{**owed_row("on-demand"), "kind": "open"}]))

    def test_wifi_goes_off_once_the_condition_holds_and_the_view_is_polled_from_before_it_until_wifi_is_back(self):
        """The condition is polled on a connection of its own; one poll before the disable, then one about every poll_s
        until the enable back_s after the disable, each bracketed by this host's clock."""
        b, order = FakeBrowser(), []
        b.switch_wifi = lambda what: order.append(what)
        answers = iter([False, False, True])

        class Loss:
            def call(self, method, **params):
                if "__cells.lossWanted = true" in params["expression"]:
                    order.append("poll")
                    return {"result": {"value": poll_at(0)}}
                return {"result": {"value": next(answers)}}

        with mock.patch.object(v.devtools, "Page", lambda url, timeout: Loss()):
            got = v.losing(b, "ws://x", "cond", back_s=0.25, poll_s=0.05)
            time.sleep(0.5)
            got = got()
        self.assertEqual((order[:2], order[-1]), (["poll", "disable"], "enable"))
        self.assertIn(order.count("poll"), range(4, 7), order)
        self.assertLessEqual(got["polls"][0]["hostMs"][1], got["switches"][0]["issuedMs"])
        self.assertAlmostEqual(got["switches"][1]["issuedMs"] - got["switches"][0]["issuedMs"], 250, delta=60)
        self.assertTrue(all(a <= b for p in got["polls"] for a, b in [p["hostMs"]]))

    def test_a_loss_never_reached_leaves_wifi_enabled_and_no_poll(self):
        b = FakeBrowser()

        class Never:
            def call(self, method, **params):
                return {"result": {"value": False}}

        with mock.patch.object(v.devtools, "Page", lambda url, timeout: Never()):
            got = v.losing(b, "ws://x", "cond")
            time.sleep(0.1)
            got = got()
        self.assertEqual(got["polls"], [])
        self.assertEqual(b.switched, ["enable"])
        self.assertEqual(v.void({**owed_row(), **got}), "no loss")

    def test_an_owed_open_that_fails_after_the_loss_keeps_its_polls_switches_and_loss(self):
        """A step that raises once Wi-Fi is off fails the open with its polls, both switches, the loss and the failure's
        time after the disable in the row."""
        b = FakeBrowser()
        later = time.time() * 1000 + 60_000
        b.network_events = lambda: [{**CLOCK, "host_before_ms": later, "host_after_ms": later + 20}, *ip_rows(later - 3000, later + 15)]
        page = FakePage(seen={"firstPictureMs": 900.0, "fillMs": None, "errors": [], "hidden": False}, at_loss=poll_at(0), step_s=0.3, step={"schema": 3})
        row = opened(page, {**v.CELLS["O"][0], "loss": "true", "cell": "O"}, b)
        self.assertTrue(row["failure"].startswith(v.NO_STEPS))
        self.assertTrue(row["polls"])
        self.assertEqual([s["what"] for s in row["switches"]], ["disable", "enable"])
        self.assertEqual(row["loss"]["lines"][0].split()[2], "wlan0")
        self.assertTrue(v.failed_after_loss(row))

    def test_the_opens_own_failure_is_kept_over_the_losss(self):
        """The loss's join gives its failure to a row that has none, and leaves one the open already had."""
        got = {"polls": [], "switches": [], "failure": "the loss: timed out"}
        row = {"failure": "error: the session was lost"}
        v.keep_loss(row, got, list)
        self.assertEqual(row["failure"], "error: the session was lost")
        row = {}
        v.keep_loss(row, got, list)
        self.assertEqual((row["failure"], row["loss"]), ("the loss: timed out", None))

    def test_an_open_that_fails_while_the_last_poll_before_the_loss_is_read_is_a_miss(self):
        """The failure's time is taken when it is seen: a disable the loss's thread issues after it, its poll in flight,
        leaves the open a miss before the loss."""
        page = FakePage(seen={"firstPictureMs": 900.0, "fillMs": None, "errors": [], "hidden": False}, step={"schema": 3})

        class SlowPoll:
            def call(self, method, **params):
                if "__cells.lossWanted = true" in params["expression"]:
                    time.sleep(0.5)
                    return {"result": {"value": poll_at(0)}}
                return {"result": {"value": True}}

        b, pages = FakeBrowser(), iter([page, SlowPoll()])
        tabs = lambda port: [{"id": "mine", "url": u, "webSocketDebuggerUrl": "ws://mine"} for u in b.urls]
        with mock.patch.object(v.devtools, "tabs", tabs), mock.patch.object(v.devtools, "Page", lambda url, timeout: next(pages)):
            row = v.run_open(b, "https://h", {**v.CELLS["O"][0], "loss": "true", "cell": "O"}, None)
        self.assertEqual(b.switched, ["disable", "enable"])
        self.assertFalse(v.failed_after_loss(row))

    def test_an_owed_open_waits_for_no_fill_and_keeps_its_polls_switches_and_loss(self):
        """Cell O's nearby starts its walk at the first picture, not the fill; the polls, both switches and the loss read
        from the phone's events after the disable are in the row."""
        b = FakeBrowser()
        later = time.time() * 1000 + 60_000
        b.network_events = lambda: [{**CLOCK, "host_before_ms": later, "host_after_ms": later + 20}, *ip_rows(later - 3000, later + 15)]
        page = FakePage(seen={"firstPictureMs": 900.0, "fillMs": None, "errors": [], "hidden": False}, at_loss=poll_at(0), step_s=0.3)
        row = opened(page, {**v.CELLS["O"][0], "loss": "true"}, b)
        self.assertTrue(row["ok"], row.get("failure"))
        self.assertFalse([p for m, p in page.calls if "__cells.fillMs !== null" in p.get("expression", "")], "no wait for a fill")
        self.assertEqual(row["polls"][0]["view"], poll_at(0)["view"])
        self.assertEqual(b.switched, ["disable", "enable"])
        self.assertEqual(row["loss"]["lines"][0].split()[2], "wlan0")
        self.assertIn("preset=nearby", next(p["url"] for m, p in page.calls if m == "Page.navigate"))


class Drive(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.out = os.path.join(self.dir, "rows.jsonl")
        self.addCleanup(shutil.rmtree, self.dir)

    def drive(self, run_open, phone_wifi=False, tabs=lambda port: [], **flags):
        a = argparse.Namespace(origin=["lab=https://h"], out=self.out, cells="J", pairs=1, seed="s", series=None, most_mb=2000,
                               desktop=True, port=1, adb="adb", wifi=False, read=None)
        a.__dict__.update(flags)
        opens = []

        def counted(browser, base, arm, series):
            opens.append(arm["arm"])
            return run_open(len(opens))

        with mock.patch.object(v, "Desktop", lambda port: FakeBrowser(phone_wifi)), mock.patch.object(v, "run_open", counted), \
             mock.patch.object(v.devtools, "tabs", tabs), mock.patch.object(v, "GAP_S", 0), contextlib.redirect_stdout(io.StringIO()):
            v.drive(a)
        return opens

    def test_a_cell_of_servers_runs_alone(self):
        """C and K name servers by their origins, so either beside another cell is refused before any open."""
        for cells in ("C,J", "K,J", "C,K"):
            with self.assertRaises(SystemExit) as e:
                self.drive(lambda k: {"ok": True, "failure": None}, cells=cells)
            self.assertIn("alone", str(e.exception))

    def test_a_rerun_opens_only_what_has_no_passing_row(self):
        """Rerun on the same rows, the failed opens are opened again and the passed ones are not."""
        self.drive(lambda k: {"ok": k % 2 == 0, "failure": None if k % 2 == 0 else "x"})
        failed = [o["arm"] for o in v.plan(["J"], 1, ["lab"], "s")][0::2]
        self.assertEqual(self.drive(lambda k: {"ok": True, "failure": None}), failed)

    def test_four_failures_in_a_row_stop_the_run(self):
        self.assertEqual(len(self.drive(lambda k: {"ok": False, "failure": "x"}, pairs=3)), v.FAILED_IN_A_ROW)

    def test_no_open_starts_past_the_data_budget(self):
        """Once the opens' bytes pass --most-mb, no further open starts."""
        opens = self.drive(lambda k: {"ok": True, "failure": None, "report": {"view": {"bytes": 6e6}}}, most_mb=10)
        self.assertEqual(len(opens), 2)

    def test_the_viewer_missing_refuses_the_run(self):
        with self.assertRaises(SystemExit) as e:
            self.drive(lambda k: {"ok": False, "failure": f"{v.NOT_THE_VIEWER}: \"wt-pacs series\" at /"})
        self.assertIn("--series", str(e.exception))

    def test_a_client_without_steps_refuses_the_run_in_plain_words(self):
        """An open on a client older than telemetry schema 4 stops the run, naming the cause and the remedy, not a TypeError."""
        with self.assertRaises(SystemExit) as e:
            self.drive(lambda k: {"ok": False, "failure": f"{v.NO_STEPS} (its schema 3): the deploy's client is older"})
        self.assertIn("deploy a newer client", str(e.exception))

    def test_devtools_that_do_not_answer_refuse_the_run_in_plain_words(self):
        """Chrome's DevTools silent at the start, or at an open after one row, stop the run with the remedy; the row written is kept."""
        def silent(port):
            raise urllib.error.URLError("timed out")
        with self.assertRaises(SystemExit) as e:
            self.drive(lambda k: {"ok": True, "failure": None}, tabs=silent)
        self.assertIn("bring Chrome to the front", str(e.exception))

        def second_silent(k):
            if k == 2:
                raise urllib.error.URLError("timed out")
            return {"ok": True, "failure": None}
        with self.assertRaises(SystemExit) as e:
            self.drive(second_silent)
        self.assertIn("bring Chrome to the front", str(e.exception))
        with open(self.out) as f:
            self.assertEqual(sum('"kind": "open"' in line for line in f), 1)

    def test_a_hot_battery_pauses_the_pair_until_cool_and_says_so(self):
        """Over 40 °C at a pair's start: no open until under 38 °C, and the pause is a row; at 40 °C or none read, no pause."""
        temps = iter([41, 39, 37.5])
        hot = FakeBrowser()
        hot.state = lambda: {"batteryC": next(temps)}
        rows, slept = [], []
        v.cool_down(hot, rows.append, slept.append)
        self.assertEqual(len(slept), 2)
        self.assertEqual((rows[0]["kind"], rows[0]["batteryC"]), ("pause", [41, 37.5]))
        for c in (40, None):
            calm, rows, read = FakeBrowser(), [], iter([c, 30])
            calm.state = lambda: {"batteryC": next(read)}
            v.cool_down(calm, rows.append, slept.append)
            self.assertEqual(rows, [])

    def test_the_battery_is_read_at_each_pairs_start(self):
        """One check a pair (the warm-ups are pair 0 of their own cell), none between a pair's opens."""
        checks = []
        with mock.patch.object(v, "cool_down", lambda browser, write: checks.append(1)):
            opens = self.drive(lambda k: {"ok": True, "failure": None}, pairs=3)
        self.assertEqual((len(checks), len(opens)), (4, 8))

    def test_switch_cell_runs_alone_on_wifi(self):
        """Cell S switches Wi-Fi itself: refused without --wifi or beside another cell; alone with --wifi it runs, the setting read."""
        ok = lambda k: {"ok": True, "failure": None}
        for flags in ({"cells": "S"}, {"cells": "S,J", "wifi": True}):
            with self.assertRaises(SystemExit):
                self.drive(ok, phone_wifi=True, **flags)
        self.assertEqual(sorted(self.drive(ok, phone_wifi=True, cells="S", wifi=True)[-2:]), ["nearby", "on-demand"])
        with open(self.out) as f:
            self.assertIn('"mobileDataAlwaysOn": "0"', f.readline())

    def test_controller_cell_runs_alone(self):
        """Cell C's origins are servers, not hosts: refused beside another cell."""
        with self.assertRaises(SystemExit):
            self.drive(lambda k: {"ok": True, "failure": None}, cells="C,J")
        self.assertEqual(self.drive(lambda k: {"ok": True, "failure": None}, cells="C"), ["jump", "jump"])

    def test_wifi_on_refuses_the_run(self):
        """The cells are cellular: a phone with Wi-Fi on is refused unless --wifi says so."""
        with self.assertRaises(SystemExit):
            self.drive(lambda k: {"ok": True, "failure": None}, phone_wifi=True)
        self.assertEqual(len(self.drive(lambda k: {"ok": True, "failure": None}, phone_wifi=True, wifi=True)), 4)


NODE = r"""
const { choice, download } = await import(process.env.TELEMETRY);
const store = new Map();
globalThis.localStorage = { clear: () => store.clear(), setItem: (k, x) => store.set(k, String(x)), getItem: (k) => store.get(k) ?? null };
store.set("wt-pacs.telemetry-breaks", "send");
globalThis.caches = { keys: async () => ["c"], delete: async () => true };
const files = new Map([["frames", 1]]);
Object.defineProperty(globalThis, "navigator", { configurable: true, value: { storage: { getDirectory: async () => ({
  async *entries() { yield* [...files].map(([k]) => [k]); }, removeEntry: async (k) => files.delete(k) }) } } });
const left = await eval(process.env.WIPE);

let saved = 0;
globalThis.HTMLAnchorElement = class { click() { saved += 1; } };
const observers = [];
globalThis.MutationObserver = class { constructor(f) { this.f = f; observers.push(this); } observe() {} disconnect() {} };
const on = {};
let made = 0;
const el = { status: { textContent: "filling" }, number: { textContent: "1 / 20" } };
el.report = { click: () => download({ visit: "v", made: ++made }, document) };
globalThis.document = { visibilityState: "visible", addEventListener: (t, f) => (on[t] = f), getElementById: (id) => el[id],
  createElement: () => new HTMLAnchorElement() };
globalThis.addEventListener = () => {};
eval(process.env.SEEN);
on.readystatechange();
el.status.textContent = "view · fill 120 ms";
observers[1].f();
el.report.click();
console.log(JSON.stringify({ left, choice: choice(localStorage), saved, fill: await __cells.fillReport, report: await __cells.report }));
"""


@unittest.skipUnless(shutil.which("node"), "node")
class PageScripts(unittest.TestCase):
    def test_the_page_keeps_its_reports_and_sends_none(self):
        """Against the product's own telemetry.js: the wipe leaves the choice *keep*, nothing is saved, and the report the fill
        asks lands in its own slot, the next one in the step's."""
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
        env = {**os.environ, "WIPE": v.WIPE_JS, "SEEN": v.SEEN, "TELEMETRY": "file://" + os.path.abspath(os.path.join(root, "client/viewer/telemetry.js"))}
        r = subprocess.run(["node", "--input-type=module", "-e", NODE], env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        got = json.loads(r.stdout)
        self.assertEqual((got["left"], got["choice"], got["saved"]), (0, False, 0))
        self.assertEqual((got["fill"]["made"], got["report"]["made"]), (1, 2))


if __name__ == "__main__":
    unittest.main()
