#!/usr/bin/env python3
"""The deployed viewer timed on its host's own origin: cells T, D and J opened in Chrome over DevTools, each open's
measures read from the page itself, hosts interleaved within each pair. lab/phone/README.md §The viewer's cells.
Standard library only.

  viewer_cells.py --origin NAME=URL [--origin ...] --out rows.jsonl [--cells T,D,J] [--pairs 6] [--seed S]
                  [--series ID] [--most-mb 2000] [--adb ADB | --desktop] [--port 9222] [--wifi]
  viewer_cells.py --read rows.jsonl
"""
import argparse
import json
import random
import re
import shlex
import statistics
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import uuid

import devtools

CONTEXT_LOST = "Cannot find default execution context"
OPEN_S = 240
GAP_S = 5
FAILED_IN_A_ROW = 4
UNAVAILABLE = 2147483647


def arm(name, steps, client="ts", delivery="view", during=""):
    return {"arm": name, "steps": steps, "client": client, "delivery": delivery, "during": during}


# The cells of docs/phone-rows/round-3-mobile.md; a step of 106 ms is a reader's 9.4 slices a second.
CELLS = {
    "T": [arm("webtransport", "f106"), arm("websocket", "f106", client="ws")],
    "D": [arm("view", "f106"), arm("exact", "f106", delivery="exact"), arm("level", "f106", delivery="level")],
    "J": [arm("filled", "p0"), arm("filling", "", during="p0")],
}
WARM_UPS = [arm("view", "j20"), arm("websocket", "j20", client="ws")]

# Installed before the page's own scripts: what the page shows, timed from its navigation, and its report captured
# from the report button instead of saved.
SEEN = r"""(() => {
  const seen = (globalThis.__cells = { firstPictureMs: null, fillMs: null, errors: [], hidden: false, blob: null, report: null, fillReport: null });
  let fillWanted = false;
  addEventListener("error", (e) => seen.errors.push(`uncaught: ${e.message}`));
  addEventListener("unhandledrejection", (e) => seen.errors.push(`unhandled: ${e.reason?.message ?? e.reason}`));
  document.addEventListener("visibilitychange", () => document.visibilityState === "hidden" && (seen.hidden = true));
  const create = URL.createObjectURL;
  URL.createObjectURL = (blob) => ((seen.blob = blob), create(blob));
  const click = HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click = function () {
    if (!this.download.startsWith("telemetry-")) return click.call(this);
    const report = seen.blob.text().then(JSON.parse);
    if (fillWanted) (fillWanted = false), (seen.fillReport = report);
    else seen.report = report;
  };
  document.addEventListener("readystatechange", () => {
    const status = document.getElementById("status");
    const number = document.getElementById("number");
    if (!status || !number || seen.watching) return;
    seen.watching = true;
    // The slice number loses its " · …" when the frame under the hand is painted: client/viewer/screen.js, numberOf.
    const first = new MutationObserver(() => /^\d+ \/ \d+$/.test(number.textContent) && ((seen.firstPictureMs = performance.now()), first.disconnect()));
    first.observe(number, { childList: true, characterData: true, subtree: true });
    new MutationObserver(() => {
      const t = status.textContent;
      if (seen.fillMs === null && /· fill \d+ ms/.test(t)) {
        seen.fillMs = performance.now();
        fillWanted = true;
        document.getElementById("report").click();
      }
      if (/error: /.test(t)) seen.status = t.slice(t.indexOf("error: "));
    }).observe(status, { childList: true, characterData: true, subtree: true });
  });
})()"""

PAGE_JS = r"""
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (done, ms, what) => {
  for (const t0 = performance.now(); !(await done()); await sleep(20)) if (performance.now() - t0 > ms) throw new Error(`${what}: not in ${ms / 1000} s`);
};
const slider = document.getElementById("slice");
const show = (i) => ((slider.value = String(i)), slider.dispatchEvent(new Event("input")));
async function report() {
  __cells.report = null;
  document.getElementById("report").click();
  await until(() => __cells.report, 10000, "the report");
  return await __cells.report;
}
"""

# One step of an open, as the 2026-12-10 rows name them: `fMS` each slice to the last, one every MS; `jI` a jump to I;
# `pI` Lossless on I, the press to its label. Each returns its count of the report's steps and its presses.
STEP_JS = PAGE_JS + r"""
const n = Number(slider.max) + 1;
const step = %s;
const value = Number(step.slice(1));
const from = (await report()).steps.length;
const presses = [];
if (step[0] === "f" || step[0] === "j") {
  const frames = step[0] === "j" ? [value] : Array.from({ length: n - 1 }, (_, k) => k + 1);
  const t0 = performance.now();
  for (const [k, i] of frames.entries()) {
    const wait = t0 + k * (step[0] === "f" ? value : 0) - performance.now();
    if (wait > 0) await sleep(wait);
    show(i);
  }
  await until(async () => (await report()).steps.at(-1)?.[2] != null, 60000, `frame ${frames.at(-1)} painted`);
} else if (step[0] === "p") {
  const quality = document.getElementById("quality");
  const button = document.getElementById("lossless");
  if (Number(slider.value) !== value) show(value);
  await until(() => !button.hidden && quality.className === "optimal", 60000, "the Lossless button");
  const at = performance.now();
  const labelled = new Promise((resolve) => {
    const o = new MutationObserver(() => ["lossless", "failed"].includes(quality.className) && (o.disconnect(), resolve(performance.now())));
    o.observe(quality, { attributes: true, attributeFilter: ["class"] });
  });
  const filled = /· fill \d+ ms/.test(document.getElementById("status").textContent);
  button.click();
  const ms = (await Promise.race([labelled, sleep(60000).then(() => Infinity)])) - at;
  if (quality.className !== "lossless") throw new Error(`Lossless: ${quality.textContent}`);
  presses.push({ ms, filled });
} else throw new Error(`no step ${step}`);
return { step, from, to: (await report()).steps.length, presses };
"""

# On the origin's own error page, before the viewer: its stored frames and choices gone, the telemetry's answer kept no.
WIPE_JS = r"""(async () => {
  localStorage.clear();
  localStorage.setItem("wt-pacs.telemetry-steps", "keep");
  for (const k of await caches.keys()) await caches.delete(k);
  const root = await navigator.storage.getDirectory();
  for await (const [name] of root.entries()) await root.removeEntry(name, { recursive: true });
  let left = 0;
  for await (const _ of root.entries()) left += 1;
  return left;
})()"""

FILL_VIEW_JS = "__cells.fillReport.then((r) => r.view && { bytes: r.view.bytes, at: r.view.at })"
LOADED_JS = "`${JSON.stringify(document.title)} at ${location.pathname}${location.search}`"
NOT_THE_VIEWER = "not the viewer"

PAGE_BYTES_JS = "[...performance.getEntriesByType('navigation'), ...performance.getEntriesByType('resource')].reduce((a, e) => a + e.transferSize, 0)"


def page_fn(body):
    return f"(async () => {{ {body} }})()"


def parse_origin(text):
    name, sep, url = text.partition("=")
    if not sep or not re.fullmatch(r"[a-z][a-z0-9-]*", name) or not re.fullmatch(r"https?://[^/?#]+", url):
        raise ValueError(f"--origin {text!r} is not NAME=https://HOST[:PORT]")
    return name, url


def plan(cells, pairs, origins, seed):
    """Warm-ups first, one an origin a client; then each cell's pairs, every arm on every origin, the arms in turn.

    Each block of as many pairs as arms puts each arm first once, in an order `seed` shuffles a block; the origins take
    turns leading each arm's opens."""
    out = [{"cell": "warm-up", "pair": 0, "origin": o, **a} for a in WARM_UPS for o in origins]
    for c in cells:
        if c not in CELLS:
            raise SystemExit(f"refused: no cell {c} ({', '.join(CELLS)})")
        arms = CELLS[c]
        for p in range(pairs):
            turns = list(range(len(arms)))
            random.Random(f"{seed}:{c}:{p // len(arms)}").shuffle(turns)
            k, r = turns[p % len(arms)], p % len(origins)
            opens = [{"cell": c, "pair": p, "origin": o, **a} for a in arms[k:] + arms[:k] for o in origins[r:] + origins[:r]]
            out += [{**o, "place": j} for j, o in enumerate(opens)]
    return out


def key(row):
    return (row["cell"], row["pair"], row["origin"], row["arm"])


def page_url(base, arm, series, nonce):
    query = {"series": series, "client": arm["client"] if arm["client"] != "ts" else None,
             "delivery": arm["delivery"] if arm["delivery"] != "view" else None, "run": nonce}
    return f"{base}/?{urllib.parse.urlencode({k: v for k, v in query.items() if v})}"


def own_target(before_ids, listing, nonce):
    """The tab this open made: not listed before it and carrying its nonce, never one found by URL alone."""
    for t in listing:
        if t.get("id") not in before_ids and nonce in t.get("url", "") and t.get("webSocketDebuggerUrl"):
            return t
    return None


def evaluate(page, expression, patience_s=10.0):
    """A tab is listed before its page's context exists, which answers `Cannot find default execution context`."""
    until = time.monotonic() + patience_s
    while True:
        try:
            return devtools.evaluate(page, expression)
        except RuntimeError as e:
            if CONTEXT_LOST not in str(e) or time.monotonic() > until:
                raise
            time.sleep(0.2)


def number(pattern, text):
    m = re.search(pattern, text)
    return None if m is None or abs(int(m[1])) == UNAVAILABLE else int(m[1])


def radio(registry):
    """The data SIM's technology and signal from `dumpsys telephony.registry`; no operator, cell or place is read."""
    phone = next((p for p in registry.split("Phone Id=") if "mDataRegState=0(" in p), "")
    tech = re.search(r"getRilDataRadioTechnology=\d+\((\w+)\)", phone)
    nr = re.search(r"nrState=(\w+)", phone)
    return {"technology": tech and tech[1], "nrState": nr and nr[1],
            "lteRsrpDbm": number(r"CellSignalStrengthLte: rssi=\S+ rsrp=(-?\d+)", phone), "nrSsRsrpDbm": number(r"ssRsrp = (-?\d+)", phone)}


class Phone:
    """Chrome on the phone over adb: each open a new tab by `am start`, its DevTools over a forwarded port."""

    def __init__(self, adb, port):
        self.adb, self.port = shlex.split(adb), port
        subprocess.run(self.adb + ["forward", f"tcp:{port}", "localabstract:chrome_devtools_remote"], check=True, stdout=subprocess.DEVNULL)

    def shell(self, *args):
        return subprocess.run(self.adb + ["shell", shlex.join(args)], capture_output=True, text=True, timeout=60).stdout

    def open(self, url):
        self.shell("am", "start", "-a", "android.intent.action.VIEW", "-d", url, "com.android.chrome")

    def state(self):
        battery = number(r"temperature: (\d+)", self.shell("dumpsys", "battery"))
        memory = number(r"MemAvailable:\s+(\d+) kB", self.shell("cat", "/proc/meminfo"))
        return {"batteryC": battery and battery / 10, "thermal": number(r"Thermal Status: (\d+)", self.shell("dumpsys", "thermalservice")),
                "memAvailableMiB": memory and memory // 1024,
                "wifi": "Wifi is enabled" in self.shell("cmd", "wifi", "status"), **radio(self.shell("dumpsys", "telephony.registry"))}

    def version(self):
        m = re.search(r"versionName=([\d.]+)", self.shell("dumpsys", "package", "com.android.chrome"))
        return m and m[1]


class Desktop:
    """A desktop Chromium started with --remote-debugging-port, for the dry run."""

    def __init__(self, port):
        self.port = port

    def open(self, url):
        devtools.open_tab(self.port, url)

    def state(self):
        return {}

    def version(self):
        return None


def wait_for(page, expression, seconds, what):
    until = time.monotonic() + seconds
    while not evaluate(page, expression):
        if time.monotonic() > until:
            raise TimeoutError(f"{what}: not in {seconds} s")
        time.sleep(0.1)


def run_open(browser, base, arm, series):
    """One open: a tab of its own on the origin's error page, wiped; the viewer opened in it; its steps; its report."""
    nonce = uuid.uuid4().hex[:12]
    before = {t["id"] for t in devtools.tabs(browser.port)}
    browser.open(f"{base}/viewer-cells-{nonce}")
    for _ in range(100):
        target = own_target(before, devtools.tabs(browser.port), nonce)
        if target:
            break
        time.sleep(0.1)
    else:
        raise RuntimeError("the open's own tab did not appear")
    page = devtools.Page(target["webSocketDebuggerUrl"], timeout=OPEN_S)
    row = {"device": browser.state()}
    try:
        if evaluate(page, WIPE_JS):
            raise RuntimeError("the origin's storage was not emptied")
        page.call("Page.enable")
        page.call("Network.enable")
        page.call("Network.setCacheDisabled", cacheDisabled=True)
        page.call("Page.addScriptToEvaluateOnNewDocument", source=SEEN)
        page.call("Page.navigate", url=page_url(base, arm, series, nonce))
        t0 = time.monotonic()
        wait_for(page, f"location.search.includes('run={nonce}') && (globalThis.__cells?.watching === true || document.readyState === 'complete')",
                 30, "the page")
        if not evaluate(page, "globalThis.__cells?.watching === true"):
            raise RuntimeError(f"{NOT_THE_VIEWER}: {evaluate(page, LOADED_JS)}")
        phases = []
        if arm["during"]:
            wait_for(page, "__cells.firstPictureMs !== null || __cells.status !== undefined", 120, "the first picture")
            phases.append({**evaluate(page, page_fn(STEP_JS % json.dumps(arm["during"]))), "during": True})
        wait_for(page, "(__cells.fillMs !== null && __cells.firstPictureMs !== null) || __cells.status !== undefined || __cells.errors.length > 0",
                 120, "the fill and the first picture")
        seen = evaluate(page, "__cells")
        if seen.get("status") or seen["errors"]:
            raise RuntimeError(seen.get("status") or seen["errors"][0])
        wait_for(page, "__cells.fillReport !== null", 10, "the report at the fill")
        row.update(firstPictureMs=round(seen["firstPictureMs"], 1), fillMs=round(seen["fillMs"], 1), fillView=evaluate(page, FILL_VIEW_JS))
        for step in filter(None, arm["steps"].split(",")):
            phases.append(evaluate(page, page_fn(STEP_JS % json.dumps(step))))
        seen = evaluate(page, "__cells")
        report = evaluate(page, page_fn(PAGE_JS + "return await report();"))
        row.update(phases=phases, report=report, pageBytes=evaluate(page, PAGE_BYTES_JS), seconds=round(time.monotonic() - t0, 1),
                   failure=(seen.get("status") or (seen["errors"] or [None])[0] or ("the page was hidden" if seen["hidden"] else None)))
    except (RuntimeError, TimeoutError, TypeError, ValueError, KeyError, OSError, EOFError) as e:
        row["failure"] = str(e)
    finally:
        row["deviceAfter"] = browser.state()
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{browser.port}/json/close/{target['id']}", timeout=10).close()
        except OSError:
            pass
    row["ok"] = row["failure"] is None
    return row


def named(row, origins):
    """A row fit for a public repository: each origin's host by its name."""
    text = json.dumps(row)
    for name, url in origins.items():
        text = text.replace(urllib.parse.urlsplit(url).hostname, name)
    return json.loads(text)


def wire_mb(rows):
    return sum((r.get("report") or {}).get("view", {}).get("bytes") or 0 for r in rows if r.get("kind") == "open") / 1e6


def drive(a):
    origins = dict(parse_origin(o) for o in a.origin)
    browser = Desktop(a.port) if a.desktop else Phone(a.adb, a.port)
    if browser.state().get("wifi") and not a.wifi:
        raise SystemExit("refused: the phone's Wi-Fi is on and the cells are cellular; --wifi runs them on it")
    try:
        with open(a.out) as f:
            rows = [json.loads(line) for line in f if line.strip()]
    except FileNotFoundError:
        rows = []
    done = {key(r) for r in rows if r.get("kind") == "open" and r["ok"]}
    seed = a.seed or uuid.uuid4().hex
    out = open(a.out, "a")

    def write(row):
        out.write(json.dumps(named(row, origins)) + "\n")
        out.flush()
        rows.append(row)

    write({"kind": "start", "at": time.time(), "chrome": browser.version(), "origins": sorted(origins), "series": a.series,
           "cells": a.cells, "pairs": a.pairs, "seed": seed})
    failed = 0
    for o in plan(a.cells.split(","), a.pairs, sorted(origins), seed):
        if key(o) in done:
            continue
        if wire_mb(rows) > a.most_mb:
            print(f"stopped: {wire_mb(rows):.0f} MB on the wire, over --most-mb {a.most_mb}", flush=True)
            break
        r = {"kind": "open", "at": time.time(), **o, **run_open(browser, origins[o["origin"]], o, a.series)}
        write(r)
        print(f"{o['cell']} {o['pair']} {o['origin']} {o['arm']}: {'ok' if r['ok'] else r['failure']}", flush=True)
        if not r["ok"] and r["failure"].startswith(NOT_THE_VIEWER):
            out.close()
            raise SystemExit(f"refused: {o['origin']}'s / is {r['failure'][len(NOT_THE_VIEWER) + 2:]}; a host of several series wants --series")
        failed = 0 if r["ok"] else failed + 1
        if failed == FAILED_IN_A_ROW:
            print(f"stopped: {failed} opens failed in a row", flush=True)
            break
        time.sleep(GAP_S)
    write({"kind": "end", "at": time.time(), "wireMb": round(wire_mb(rows), 1)})
    out.close()


def goodput(row):
    """The view session's bytes at the fill over its time from the session's start to the fill: the round's goodputMbps."""
    bytes_, fill_ms = (row.get("fillView") or {}).get("bytes"), row["report"].get("fillMs")
    return bytes_ * 8 / (fill_ms * 1000) if bytes_ and fill_ms else None


def measures(row):
    """An open's numbers as the 2026-12-10 read names them, from its own rows."""
    rep = row["report"]
    m = {"first picture, ms": row["firstPictureMs"], "fill of the window, ms": row["fillMs"], "goodput to the fill, Mbit/s": goodput(row)}
    for ph in row["phases"]:
        if ph["step"][0] == "f":
            waits = [s[2] for s in rep["steps"][ph["from"]:ph["to"]]]
            painted = [w for w in waits if w is not None]
            m.update({"scroll: median wait, ms": painted and statistics.median(painted), "scroll: longest wait, ms": painted and max(painted),
                      "scroll: steps over 100 ms": sum(w > 100 for w in painted), "scroll: frames passed by unpainted": waits.count(None)})
        m.update({f"Lossless on frame {ph['step'][1:]}, ms": p["ms"] for p in ph["presses"]})
    return m


def figure(x):
    return f"{x:.0f}" if abs(x) >= 100 else f"{x:.3g}"


def read(path):
    rows = [json.loads(line) for line in open(path) if line.strip()]
    opens = [r for r in rows if r.get("kind") == "open" and r["cell"] != "warm-up"]
    lines = [f"{len(opens)} opens, {sum(not r['ok'] for r in opens)} failed"]
    groups = {}
    for r in opens:
        if r["ok"]:
            groups.setdefault((r["cell"], r["arm"], r["origin"]), []).append(measures(r))
    for (cell, name, origin), ms in sorted(groups.items()):
        delivered = {r["report"]["series"]["delivery"] for r in opens if r["ok"] and (r["cell"], r["arm"], r["origin"]) == (cell, name, origin)}
        lines.append(f"{cell} {name} on {origin}, {len(ms)} opens, delivered {', '.join(sorted(delivered))}")
        for label in ms[0]:
            values = [x[label] for x in ms if x.get(label) not in (None, [])]
            lines.append(f"  {label}: median {figure(statistics.median(values))}, {figure(min(values))} to {figure(max(values))}" if values else f"  {label}: none")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--origin", action="append", default=[], help="NAME=https://HOST, its viewer at /; NAME stands for HOST in the rows")
    ap.add_argument("--out")
    ap.add_argument("--cells", default="T,D,J")
    ap.add_argument("--pairs", type=int, default=6)
    ap.add_argument("--seed")
    ap.add_argument("--series", help="a series id of the hosts' list; a host of one series needs none, one of several refuses the start without it")
    ap.add_argument("--most-mb", type=float, default=2000, help="no open starts past this many MB on the wire")
    ap.add_argument("--adb", default="adb")
    ap.add_argument("--desktop", action="store_true", help="a desktop Chromium on --port, not a phone")
    ap.add_argument("--port", type=int, default=9222)
    ap.add_argument("--wifi", action="store_true", help="run with the phone's Wi-Fi on")
    ap.add_argument("--read")
    a = ap.parse_args(argv)
    if a.read:
        print(read(a.read))
        return 0
    if not a.origin or not a.out:
        ap.error("--origin and --out, or --read")
    drive(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
