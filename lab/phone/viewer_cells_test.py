#!/usr/bin/env python3
import argparse
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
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

    def __init__(self, wiped_left=0, viewer=True, seen=None):
        self.calls, self.wiped_left, self.viewer = [], wiped_left, viewer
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
        if e.startswith("(async () =>"):
            return {"result": {"value": END_REPORT if e.endswith("return await report(); })()") else {"step": "j20", "from": 0, "to": 1, "presses": []}}}
        return {"result": {"value": True}}


class FakeBrowser:
    port = 1

    def __init__(self, wifi=False):
        self.urls, self.wifi = [], wifi

    def open(self, url):
        self.urls.append(url)

    def state(self):
        return {"wifi": self.wifi}

    def version(self):
        return None


def opened(page, arm=v.WARM_UPS[0]):
    browser = FakeBrowser()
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

    def test_the_view_bytes_at_the_fill_are_kept_beside_the_ends(self):
        """The row keeps the report read when the fill was seen, apart from the one read at the end of the open."""
        row = opened(FakePage())
        self.assertEqual(row["fillView"], {"bytes": 2.5e6, "at": 1420})
        self.assertEqual(row["report"]["view"]["bytes"], 9e6)
        self.assertAlmostEqual(v.goodput(row), 2.5e6 * 8 / 1400e3)

    def test_a_page_that_is_not_the_viewer_is_named(self):
        """On a host whose / is its list, the open fails saying which page loaded."""
        row = opened(FakePage(viewer=False))
        self.assertTrue(row["failure"].startswith(v.NOT_THE_VIEWER))
        self.assertIn("wt-pacs series", row["failure"])

    def test_a_garbled_answer_fails_the_open_not_the_run(self):
        row = opened(FakePage(seen={"errors": [], "hidden": False}))
        self.assertFalse(row["ok"])


class Drive(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.out = os.path.join(self.dir, "rows.jsonl")
        self.addCleanup(shutil.rmtree, self.dir)

    def drive(self, run_open, phone_wifi=False, **flags):
        a = argparse.Namespace(origin=["lab=https://h"], out=self.out, cells="J", pairs=1, seed="s", series=None, most_mb=2000,
                               desktop=True, port=1, adb="adb", wifi=False, read=None)
        a.__dict__.update(flags)
        opens = []

        def counted(browser, base, arm, series):
            opens.append(arm["arm"])
            return run_open(len(opens))

        with mock.patch.object(v, "Desktop", lambda port: FakeBrowser(phone_wifi)), mock.patch.object(v, "run_open", counted), \
             mock.patch.object(v, "GAP_S", 0), contextlib.redirect_stdout(io.StringIO()):
            v.drive(a)
        return opens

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

    def test_wifi_on_refuses_the_run(self):
        """The cells are cellular: a phone with Wi-Fi on is refused unless --wifi says so."""
        with self.assertRaises(SystemExit):
            self.drive(lambda k: {"ok": True, "failure": None}, phone_wifi=True)
        self.assertEqual(len(self.drive(lambda k: {"ok": True, "failure": None}, phone_wifi=True, wifi=True)), 4)


NODE = r"""
const { choice, download } = await import(process.env.TELEMETRY);
const store = new Map();
globalThis.localStorage = { clear: () => store.clear(), setItem: (k, x) => store.set(k, String(x)), getItem: (k) => store.get(k) ?? null };
store.set("wt-pacs.telemetry-steps", "send");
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
