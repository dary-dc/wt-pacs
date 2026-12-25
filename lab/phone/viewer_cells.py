#!/usr/bin/env python3
"""The viewer timed on its host's own origin: cells T, D, J, E and M opened in Chrome over DevTools, each open's
measures read from the page itself, hosts and series interleaved within each pair; cells S and O across Wi-Fi lost and back. lab/phone/README.md §The viewer's
cells. Standard library only.

  viewer_cells.py --origin NAME=URL [--origin ...] --out rows.jsonl [--cells T,D,J] [--pairs 6] [--seed S]
                  [--series ID[,ID...]] [--most-mb 2000] [--adb ADB | --desktop] [--port 9222] [--wifi]
  viewer_cells.py --read rows.jsonl
"""
import argparse
import atexit
import calendar
import itertools
import json
import math
import os
import random
import re
import shlex
import statistics
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
import uuid

import devtools

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "devices"))
import phone_net  # noqa: E402

CONTEXT_LOST = "Cannot find default execution context"
OPEN_S = 240
GAP_S = 5
FAILED_IN_A_ROW = 4
UNAVAILABLE = 2147483647
CHROME = "com.android.chrome"
# batterystats' radio and network lines, and the uid heading each app's block; no other line, so no app's name.
RADIO_LINE = re.compile(r"(Time on battery|Screen on|Mobile radio active|Mobile network|Wi-?Fi network|Wifi (Rx|Tx|Idle)|Cellular (Rx|Tx|Idle))\b|(u\d+a\d+|\d+):$", re.I)
HOT_C, COOL_C, COOL_POLL_S = 40, 38, 30
# docs/client/evidence/exact-decode-and-frame-memory-on-a-phone.md: §3's frame sizes by the fixtures' names; §2's refutation bounds.
MEGAPIXELS = {"dbts_a1": 1142 * 1785 / 1e6, "dbts_c1": 976 * 2513 / 1e6, "dbts_b1": 2560 * 3328 / 1e6}
PREDICTED_B1_DECODE_MS, MOST_MEGAPIXEL_SPREAD, MOST_FLOOR_OF_FILL = (78, 109), 0.25, 0.8


def arm(name, steps, client="ts", delivery="view", during="", opts=None, wipe=True, memory=False, preset=None, switch=(), loss=None):
    return {"arm": name, "steps": steps, "client": client, "delivery": delivery, "during": during, "opts": opts, "wipe": wipe, "memory": memory,
            "preset": preset, "switch": switch, "loss": loss}


# Seconds into the steps, the phone's Wi-Fi off then on: network-change §7's schedule.
WIFI_SWITCH = ((8, "disable"), (20, "enable"))
# Cell O's loss: Wi-Fi off once the page meets the condition, the view polled every POLL_S s from just before the
# command until Wi-Fi goes on again WIFI_BACK_S s after it. docs/client/evidence/frames-owed-at-a-network-loss.md §2–3
AT_THE_FIRST_PICTURE = "__cells.firstPictureMs !== null"
AT_FRAME_8S_ASK = "Number(document.getElementById('slice').value) >= 8"
WIFI_BACK_S, POLL_S, CLOCK_EVERY_S = 12, 0.1, 10
# s: frames whose last bytes the phone held this long after the loss without the page counting them are what the rule cannot exclude.
RESIDUE_DRAIN_S = 0.2
# s: Wi-Fi's address removals this close to its first are one loss.
WIFI_INTERFACE, ADDRESSES_GONE_S = "wlan0", 1.0


# The cells of docs/phone-rows/round-3-mobile.md; a step of 106 ms is a reader's 9.4 slices a second.
CELLS = {
    "T": [arm("webtransport", "f106"), arm("websocket", "f106", client="ws")],
    "D": [arm("view", "f106"), arm("exact", "f106", delivery="exact"), arm("level", "f106", delivery="level")],
    "J": [arm("filled", "p0"), arm("filling", "", during="p0")],
    # docs/client/evidence/exact-decode-and-frame-memory-on-a-phone.md §3; E and M need an origin that serves lab/.
    "E": [arm("cold", "", delivery="exact"), arm("cached", "", delivery="exact", wipe=False)],
    "M": [arm("transferred", "c30", opts={}, memory=True), arm("shared", "c30", opts={"pixels": "shared"}, memory=True)],
    # The product's viewer at reading pace across Wi-Fi lost and back; on-demand has no fill to wait for.
    "S": [arm("nearby", "f937", preset="nearby", switch=WIFI_SWITCH), arm("on-demand", "f937", preset="on-demand", switch=WIFI_SWITCH)],
    # S with frames still owed at the loss: Wi-Fi off inside the fill, or inside frame 8's ask.
    "O": [arm("nearby", "f937", preset="nearby", loss=AT_THE_FIRST_PICTURE), arm("on-demand", "f937", preset="on-demand", loss=AT_FRAME_8S_ASK)],
    # Its origins are one server each, one controller each; slice 40 asked as the first picture shows, as sent-bytes.md's jump.
    "C": [arm("jump", "", delivery="exact", during="j40")],
    # Its origins are a server each, keep-alive on or off: docs/transport/evidence/keep-alive-on-a-phone.md.
    "K": [arm("read", "h120,p0")],
}
# The cells whose origins are servers, not hosts, each with its own warm-up.
SERVER_CELLS = {"C": CELLS["C"], "K": [arm("read", "p0")]}
# A cell whose arms run in their written order, each series' arms together: E's cached open reads its cold open's frames.
IN_ORDER = {"E"}
WARM_UPS = [arm("view", "j20"), arm("websocket", "j20", client="ws")]

# Installed before the page's own scripts: what the page shows, timed from its navigation, and its report captured
# from the report button instead of saved.
SEEN = r"""(() => {
  const seen = (globalThis.__cells = { firstPictureMs: null, fillMs: null, errors: [], hidden: false, blob: null, report: null, fillReport: null,
    lossWanted: false, lossReport: null });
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
    if (seen.lossWanted) (seen.lossWanted = false), (seen.lossReport = report);
    else if (fillWanted) (fillWanted = false), (seen.fillReport = report);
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
# `pI` Lossless on I, the press to its label; `cS` the cine for S seconds, then 5 s paused. Each returns its count of the report's steps and its presses.
STEP_JS = PAGE_JS + r"""
const n = Number(slider.max) + 1;
const step = %s;
const value = Number(step.slice(1));
const atStart = await report();
if (!atStart.steps) return { schema: atStart.schema ?? null };
const from = atStart.steps.length;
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
} else if (step[0] === "c") {
  const cine = document.getElementById("cine");
  cine.click();
  await sleep(value * 1000);
  cine.click();
  await sleep(5000);
} else throw new Error(`no step ${step}`);
return { step, from, to: (await report()).steps.length, presses, startMs: atStart.openMs };
"""

# On the origin's own error page, before the viewer: its stored frames and choices gone, the telemetry's answer kept no.
WIPE_JS = r"""(async () => {
  localStorage.clear();
  localStorage.setItem("wt-pacs.telemetry-breaks", "keep");
  for (const k of await caches.keys()) await caches.delete(k);
  const root = await navigator.storage.getDirectory();
  for await (const [name] of root.entries()) await root.removeEntry(name, { recursive: true });
  let left = 0;
  for await (const _ of root.entries()) left += 1;
  return left;
})()"""

# The report's view, in its own slot so the walk's reads are not raced; `nowMs` joins its clock to the first picture's.
POLL_JS = PAGE_JS + r"""
__cells.lossReport = null;
__cells.lossWanted = true;
document.getElementById("report").click();
await until(() => __cells.lossReport, 10000, "the report at the loss");
const r = await __cells.lossReport;
const v = r.view ?? {};
return { view: { at: v.at, bytes: v.bytes, linkFrames: v.linkFrames, linkOwed: v.linkOwed, window: v.window, decodedAhead: v.decodedAhead },
  openMs: r.openMs, nowMs: performance.now(), slice: Number(slider.value) };
"""
FILL_VIEW_JS = "__cells.fillReport.then((r) => r.view && { bytes: r.view.bytes, at: r.view.at })"
LOADED_JS = "`${JSON.stringify(document.title)} at ${location.pathname}${location.search}`"
NOT_THE_VIEWER = "not the viewer"
NO_STEPS = "the viewer's report has no steps"

PAGE_BYTES_JS = "[...performance.getEntriesByType('navigation'), ...performance.getEntriesByType('resource')].reduce((a, e) => a + e.transferSize, 0)"


def page_fn(body):
    return f"(async () => {{ {body} }})()"


def run_step(page, step):
    phase = evaluate(page, page_fn(STEP_JS % json.dumps(step)))
    if "step" not in phase:
        raise RuntimeError(f"{NO_STEPS} (its schema {phase['schema']}): the deploy's client is older than schema 4, which this driver reads")
    return phase


def holding(browser, step):
    """`hS`: the page left alone for S seconds, and what the phone's radios did meanwhile."""
    t0 = phone_net.host_ms()
    radio = browser.radio_over(int(step[1:]))
    return {"step": step, "fromMs": t0, "toMs": phone_net.host_ms(), "radio": radio}


def parse_origin(text):
    name, sep, url = text.partition("=")
    if not sep or not re.fullmatch(r"[a-z][a-z0-9-]*", name) or not re.fullmatch(r"https?://[^/?#]+", url):
        raise ValueError(f"--origin {text!r} is not NAME=https://HOST[:PORT]")
    return name, url


def plan(cells, pairs, origins, seed, series=(None,)):
    """Warm-ups first, one an origin a client; then each cell's pairs, every arm on every origin and series, the arms in turn.

    Each block of as many pairs as arms puts each arm first once, in an order `seed` shuffles a block; the origins and
    series take turns leading each arm's opens. A cell of IN_ORDER keeps its arms' order, each series' arms together.
    Cells C and K open their places in each of their orders once a block, the block's orders shuffled by `seed`, and warm up with their own arm."""
    warm_ups = SERVER_CELLS[cells[0]] if len(cells) == 1 and cells[0] in SERVER_CELLS else WARM_UPS
    out = [{"cell": "warm-up", "pair": 0, "origin": o, "series": series[0], **a} for a in warm_ups for o in origins]
    places = [(o, s) for s in series for o in origins]
    for c in cells:
        if c not in CELLS:
            raise SystemExit(f"refused: no cell {c} ({', '.join(CELLS)})")
        arms = CELLS[c]
        for p in range(pairs):
            turns = list(range(len(arms)))
            random.Random(f"{seed}:{c}:{p // len(arms)}").shuffle(turns)
            k, r = turns[p % len(arms)], p % len(places)
            rotated = places[r:] + places[:r]
            if c in SERVER_CELLS:
                orders = list(itertools.permutations(places))
                random.Random(f"{seed}:{c}:{p // len(orders)}").shuffle(orders)
                rotated = list(orders[p % len(orders)])
            turned = ([(a, pl) for pl in rotated for a in arms] if c in IN_ORDER
                      else [(a, pl) for a in arms[k:] + arms[:k] for pl in rotated])
            opens = [{"cell": c, "pair": p, "origin": o, "series": s, **a} for a, (o, s) in turned]
            out += [{**o, "place": j} for j, o in enumerate(opens)]
    return out


def key(row):
    return (row["cell"], row["pair"], row["origin"], row.get("series"), row["arm"])


def page_url(base, arm, series, nonce):
    query = {"series": series, "preset": arm.get("preset"), "client": arm["client"] if arm["client"] != "ts" else None,
             "delivery": arm["delivery"] if arm["delivery"] != "view" else None,
             "opts": json.dumps(arm["opts"], separators=(",", ":")) if arm.get("opts") is not None else None, "run": nonce}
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


def total_pss_kib(dumps):
    """The PSS summed over each process's `dumpsys meminfo PID`, the dumps split at `pid N` lines; None if none reads."""
    found = [re.search(r"TOTAL PSS:\s+(\d+)", d) or re.search(r"^\s*TOTAL\s+(\d+)", d, re.M) for d in re.split(r"^pid \d+$", dumps, flags=re.M)[1:]]
    found = [int(m[1]) for m in found if m]
    return sum(found) if found else None


# Chrome's own renderers, its `sandboxed_process` services by the NAME column: another app's WebView renderers are not counted.
RENDERERS_PSS_SH = ("for p in $(ps -A -o PID,NAME | awk '$2 ~ /^com[.]android[.]chrome:sandboxed_process/ {print $1}'); "
                    "do echo \"pid $p\"; dumpsys meminfo $p; done")


def sampling(pss, every_s=1.0):
    """[seconds, KiB] from `pss()` as often as it answers, at most once every `every_s`, until the returned stop is called."""
    rows, stop, t0 = [], threading.Event(), time.monotonic()

    def loop():
        while not stop.is_set():
            at = time.monotonic()
            try:
                kib = pss()
            except (OSError, subprocess.SubprocessError, ValueError):
                kib = None
            rows.append([round(at - t0, 2), kib])
            stop.wait(max(0.0, every_s - (time.monotonic() - at)))

    thread = threading.Thread(target=loop, daemon=True)
    thread.start()
    return rows, lambda: (stop.set(), thread.join())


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
        self.shell("am", "start", "-a", "android.intent.action.VIEW", "-d", url, CHROME)

    def switch_wifi(self, what):
        self.shell("svc", "wifi", what)

    def setting(self, name):
        return self.shell("settings", "get", "global", name).strip()

    def state(self):
        battery = number(r"temperature: (\d+)", self.shell("dumpsys", "battery"))
        memory = number(r"MemAvailable:\s+(\d+) kB", self.shell("cat", "/proc/meminfo"))
        return {"batteryC": battery and battery / 10, "thermal": number(r"Thermal Status: (\d+)", self.shell("dumpsys", "thermalservice")),
                "memAvailableMiB": memory and memory // 1024,
                "wifi": "Wifi is enabled" in self.shell("cmd", "wifi", "status"), **radio(self.shell("dumpsys", "telephony.registry"))}

    def version(self):
        m = re.search(r"versionName=([\d.]+)", self.shell("dumpsys", "package", CHROME))
        return m and m[1]

    def radio_over(self, seconds):
        """batterystats' radio lines over `seconds`, the phone taken as on battery meanwhile: on the charger it counts nothing."""
        uid = number(r"userId=(\d+)", self.shell("dumpsys", "package", CHROME))
        self.shell("dumpsys", "battery", "unplug")
        try:
            self.shell("dumpsys", "batterystats", "--reset")
            time.sleep(seconds)
            return {"chromeUid": uid, "lines": [s for s in map(str.strip, self.shell("dumpsys", "batterystats").splitlines()) if RADIO_LINE.match(s)]}
        finally:
            self.shell("dumpsys", "battery", "reset")

    def pss(self):
        return total_pss_kib(subprocess.run(self.adb + ["shell", RENDERERS_PSS_SH], capture_output=True, text=True, timeout=30).stdout)

    def log_network(self, path):
        self.network_log = path
        atexit.register(phone_net.start(self.adb, path, every_s=CLOCK_EVERY_S))

    def network_events(self):
        with open(self.network_log) as f:
            return [json.loads(line) for line in f if line.strip()]


class Desktop:
    """A desktop Chromium started with --remote-debugging-port, for the dry run."""

    def __init__(self, port):
        self.port = port

    def open(self, url):
        devtools.open_tab(self.port, url)

    def switch_wifi(self, what):
        pass

    def setting(self, name):
        return None

    def state(self):
        return {}

    def version(self):
        return None

    def log_network(self, path):
        pass

    def radio_over(self, seconds):
        time.sleep(seconds)
        return None

    def network_events(self):
        return []

    def pss(self):
        dumps = ""
        for pid in filter(str.isdigit, os.listdir("/proc")):
            try:
                if b"--type=renderer" in open(f"/proc/{pid}/cmdline", "rb").read():
                    kib = re.search(r"^Pss:\s+(\d+)", open(f"/proc/{pid}/smaps_rollup").read(), re.M)
                    dumps += f"pid {pid}\nTOTAL PSS: {kib[1]}\n"
            except (OSError, TypeError):
                pass
        return total_pss_kib(dumps)


def wait_for(page, expression, seconds, what):
    until = time.monotonic() + seconds
    while not evaluate(page, expression):
        if time.monotonic() > until:
            raise TimeoutError(f"{what}: not in {seconds} s")
        time.sleep(0.1)


def switching(browser, schedule, clock=time.monotonic, sleep=time.sleep):
    """Wi-Fi switched at each (seconds, what) of `schedule` from now, in a thread; the returned join gives each
    switch's seconds when its command was issued and when it returned. A schedule left early still ends with Wi-Fi enabled."""
    done, stop, t0 = [], threading.Event(), clock()

    def loop():
        try:
            for at, what in schedule:
                if stop.wait(max(0.0, at - (clock() - t0))):
                    break
                issued = round(clock() - t0, 3)
                browser.switch_wifi(what)
                done.append({"what": what, "issued": issued, "s": round(clock() - t0, 3)})
        finally:
            if not done or done[-1]["what"] != "enable":
                browser.switch_wifi("enable")

    thread = threading.Thread(target=loop, daemon=True)
    thread.start()
    return lambda: (stop.set(), thread.join(), done)[2]


def losing(browser, ws_url, when, back_s=WIFI_BACK_S, poll_s=POLL_S, clock=phone_net.host_ms):
    """Wi-Fi off once the page meets `when`, on a DevTools connection of its own, the view polled every `poll_s` from just
    before the command until Wi-Fi goes on again `back_s` after it. The returned join gives the polls and both switches on
    this host's clock in ms; Wi-Fi is always left enabled."""
    got, stop = {"switches": [], "polls": []}, threading.Event()

    def switch(what):
        issued = clock()
        browser.switch_wifi(what)
        got["switches"].append({"what": what, "issuedMs": issued, "returnedMs": clock()})

    def poll(page):
        before = clock()
        got["polls"].append({**evaluate(page, page_fn(POLL_JS)), "hostMs": [before, clock()]})

    def loop():
        try:
            page = devtools.Page(ws_url, timeout=OPEN_S)
            while not evaluate(page, when):
                if stop.wait(0.02):
                    return
            poll(page)
            switch("disable")
            back = got["switches"][0]["issuedMs"] + back_s * 1000
            while not stop.wait(poll_s) and clock() < back:
                poll(page)
            switch("enable")
        except (RuntimeError, TimeoutError, TypeError, ValueError, KeyError, OSError, EOFError) as e:
            got["failure"] = f"the loss: {e}"
        finally:
            if not got["switches"] or got["switches"][-1]["what"] != "enable":
                browser.switch_wifi("enable")

    thread = threading.Thread(target=loop, daemon=True)
    thread.start()
    return lambda: (stop.set(), thread.join(), got)[2]


IP_TIMESTAMP = re.compile(r"^Timestamp: (\w{3} \w{3} +\d+ [\d:]+ \d{4}) (\d+) usec$")
ADDRESS_DELETED = re.compile(r"^Deleted \d+: (\S+)\s+inet6? ")


def loss_at(events, after_ms, interface=WIFI_INTERFACE):
    """Wi-Fi's address removals received after `after_ms` in the phone's events (phone_net.py's rows), on this host's clock,
    from the first to the last received within ADDRESSES_GONE_S of it: each `ip -timestamp` stamp, local time whose zone its receipt
    gives, through the nearest clock check, no later than its receipt here; None where the events lack them. `clocksApart`: the offsets
    of the clock checks either side of the removals, ms apart, and their half spreads summed; None without a check on each side."""
    clocks = [e for e in events if e.get("source") == "clock" and "phone_ms" in e]
    stamp, gone = None, []
    for e in events:
        if e.get("source") != "ip":
            continue
        line = e.get("line", "")
        if m := IP_TIMESTAMP.match(line):
            stamp = calendar.timegm(time.strptime(m[1], "%a %b %d %H:%M:%S %Y")) * 1000 + int(m[2]) / 1000
        elif (m := ADDRESS_DELETED.match(line)) and m[1] == interface and stamp is not None and e["host_ms"] >= after_ms and clocks:
            zone = round((stamp - e["host_ms"]) / 900_000) * 900_000
            c = min(clocks, key=lambda c: abs(c["host_before_ms"] - e["host_ms"]))
            since_check = stamp - zone - c["phone_ms"]
            gone.append(([since_check + c["host_before_ms"], min(since_check + c["host_after_ms"], e["host_ms"])], e["host_ms"], line))
        else:
            stamp = None
    if not gone:
        return None
    gone = [g for g in gone if g[1] <= gone[0][1] + ADDRESSES_GONE_S * 1000]
    sides = [[c for c in clocks if c["host_after_ms"] <= gone[0][1]][-1:], [c for c in clocks if c["host_before_ms"] >= gone[-1][1]][:1]]
    offsets = [(c[0]["phone_ms"] - (c[0]["host_before_ms"] + c[0]["host_after_ms"]) / 2, (c[0]["host_after_ms"] - c[0]["host_before_ms"]) / 2) for c in sides if c]
    return {"hostMs": [gone[0][0][0], max(ms[1] for ms, _, _ in gone)], "lines": [line for _, _, line in gone],
            "clocksApart": [abs(offsets[0][0] - offsets[1][0]), offsets[0][1] + offsets[1][1]] if len(offsets) == 2 else None}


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
    stop = lost = None
    try:
        if arm.get("wipe", True) and evaluate(page, WIPE_JS):
            raise RuntimeError("the origin's storage was not emptied")
        if arm.get("memory"):
            row["pss"], stop = sampling(browser.pss)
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
        if arm.get("loss"):
            lost = losing(browser, target["webSocketDebuggerUrl"], arm["loss"])
        if arm["during"]:
            wait_for(page, "__cells.firstPictureMs !== null || __cells.status !== undefined", 120, "the first picture")
            phases.append({**run_step(page, arm["during"]), "during": True})
        fills = arm.get("preset") != "on-demand" and not arm.get("loss")
        wait_for(page, f"(({'__cells.fillMs !== null' if fills else 'true'}) && __cells.firstPictureMs !== null) || __cells.status !== undefined || __cells.errors.length > 0",
                 120, "the fill and the first picture" if fills else "the first picture")
        seen = evaluate(page, "__cells")
        if seen.get("status") or seen["errors"]:
            raise RuntimeError(seen.get("status") or seen["errors"][0])
        row.update(firstPictureMs=round(seen["firstPictureMs"], 1), fillMs=None, fillView=None)
        if fills:
            wait_for(page, "__cells.fillReport !== null", 10, "the report at the fill")
            row.update(fillMs=round(seen["fillMs"], 1), fillView=evaluate(page, FILL_VIEW_JS))
        for step in filter(None, arm["steps"].split(",")):
            joined = switching(browser, arm["switch"]) if arm.get("switch") else None
            try:
                phases.append(holding(browser, step) if step[0] == "h" else run_step(page, step))
            finally:
                if joined:
                    row["switches"] = joined()
        if lost:
            keep_loss(row, lost(), browser.network_events)
            lost = None
        if row.get("failure"):
            raise RuntimeError(row["failure"])
        seen = evaluate(page, "__cells")
        report = evaluate(page, page_fn(PAGE_JS + "return await report();"))
        cached = None if arm.get("wipe", True) else not_cached(report)
        row.update(phases=phases, report=report, pageBytes=evaluate(page, PAGE_BYTES_JS), seconds=round(time.monotonic() - t0, 1),
                   failure=(seen.get("status") or (seen["errors"] or [None])[0] or ("the page was hidden" if seen["hidden"] else None) or cached))
    except (RuntimeError, TimeoutError, TypeError, ValueError, KeyError, OSError, EOFError) as e:
        row.update(failure=str(e), failedMs=phone_net.host_ms())
    finally:
        if stop:
            stop()
        if lost:
            try:
                keep_loss(row, lost(), browser.network_events)
            except OSError:
                row["loss"] = None
        row["deviceAfter"] = browser.state()
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{browser.port}/json/close/{target['id']}", timeout=10).close()
        except OSError:
            pass
    row["ok"] = row["failure"] is None
    if not row["ok"]:
        row.setdefault("failedMs", phone_net.host_ms())
    return row


def keep_loss(row, got, events):
    """The loss's polls and switches into the row, failed or not, its failure only where the row has none, and the loss
    read from the phone's `events` after the disable."""
    row.update(polls=got["polls"], switches=got["switches"])
    if got.get("failure"):
        row.setdefault("failure", got["failure"])
    off = next((s["issuedMs"] for s in got["switches"] if s["what"] == "disable"), None)
    row["loss"] = off and loss_at(events(), off)


def not_cached(report):
    """Why an open meant to read every frame from the downloader's cache did not, or None."""
    got, of = (report.get("view") or {}).get("fromCache"), (report.get("frames") or {}).get("received")
    return None if got is not None and of and got >= of else f"not from the cache: {got} of {of} frames"


def named(row, origins):
    """A row fit for a public repository: each origin's host by its name."""
    text = json.dumps(row)
    for name, url in origins.items():
        text = text.replace(urllib.parse.urlsplit(url).hostname, name)
    return json.loads(text)


def cool_down(browser, write, sleep=time.sleep):
    """The page's stop rule at a pair's start: a battery over HOT_C waits until under COOL_C, the pause written as a row."""
    hot = browser.state().get("batteryC")
    if hot is None or hot <= HOT_C:
        return
    t0, now = time.time(), hot
    while now is not None and now >= COOL_C:
        sleep(COOL_POLL_S)
        now = browser.state().get("batteryC")
    write({"kind": "pause", "at": t0, "seconds": round(time.time() - t0), "batteryC": [hot, now]})


def wire_mb(rows):
    return sum((r.get("report") or {}).get("view", {}).get("bytes") or 0 for r in rows if r.get("kind") == "open") / 1e6


def no_devtools(port, error):
    return (f"refused: Chrome's DevTools did not answer on port {port} ({error}); they sleep while Chrome is in the background: "
            "bring Chrome to the front, then run again (the rows so far are kept)")


def drive(a):
    origins = dict(parse_origin(o) for o in a.origin)
    browser = Desktop(a.port) if a.desktop else Phone(a.adb, a.port)
    for cell in {"S", "O"} & set(a.cells.split(",")):
        if not (a.wifi and a.cells == cell):
            raise SystemExit(f"refused: cell {cell} switches the phone's Wi-Fi itself, starting each open on it: --cells {cell} --wifi, alone")
    if a.cells == "O":
        browser.log_network(os.path.splitext(a.out)[0] + "-phone-net.jsonl")
    for cell in set(SERVER_CELLS) & set(a.cells.split(",")):
        if a.cells != cell:
            raise SystemExit(f"refused: cell {cell}'s origins are servers, not hosts: --cells {cell}, alone")
    if browser.state().get("wifi") and not a.wifi:
        raise SystemExit("refused: the phone's Wi-Fi is on and the cells are cellular; --wifi runs them on it")
    try:
        devtools.tabs(browser.port)
    except OSError as e:
        raise SystemExit(no_devtools(a.port, e))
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

    series = a.series.split(",") if a.series else [None]
    write({"kind": "start", "at": time.time(), "chrome": browser.version(), "origins": sorted(origins), "series": series,
           "cells": a.cells, "pairs": a.pairs, "seed": seed, "mobileDataAlwaysOn": browser.setting("mobile_data_always_on")})
    failed, pair = 0, None
    for o in plan(a.cells.split(","), a.pairs, sorted(origins), seed, series):
        if key(o) in done:
            continue
        if (o["cell"], o["pair"]) != pair:
            if o["cell"] == "O" and owed_enough(rows):
                print("stopped: 10 valid opens an arm", flush=True)
                break
            pair = (o["cell"], o["pair"])
            cool_down(browser, write)
        if wire_mb(rows) > a.most_mb:
            print(f"stopped: {wire_mb(rows):.0f} MB on the wire, over --most-mb {a.most_mb}", flush=True)
            break
        try:
            r = {"kind": "open", "at": time.time(), **o, **run_open(browser, origins[o["origin"]], o, o["series"])}
        except OSError as e:
            out.close()
            raise SystemExit(no_devtools(a.port, e))
        write(r)
        print(f"{o['cell']} {o['pair']} {o['origin']} {o['series'] or ''} {o['arm']}: {'ok' if r['ok'] else r['failure']}", flush=True)
        if not r["ok"] and r["failure"].startswith(NOT_THE_VIEWER):
            out.close()
            raise SystemExit(f"refused: {o['origin']}'s / is {r['failure'][len(NOT_THE_VIEWER) + 2:]}; a host of several series wants --series")
        if not r["ok"] and r["failure"].startswith(NO_STEPS):
            out.close()
            raise SystemExit(f"refused: on {o['origin']}, {r['failure']}; deploy a newer client there")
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
    if row.get("cell") == "S":
        m.update(across_switch(row))
    if row.get("cell") == "O":
        m.update(across_loss(row))
    if row.get("cell") == "E":
        m.update({"decode a frame, ms": decode_ms(row), "decoders": decoders(row), "coded kB a frame": coded_bytes(row) and coded_bytes(row) / 1e3})
    if row.get("cell") == "M":
        at = [t for t, _ in row.get("pss") or []]
        gaps = [b - a for a, b in zip(at, at[1:])]
        m.update({"renderer peak, MiB": peak_kib(row) and peak_kib(row) / 1024, "fill from the session, ms": rep.get("fillMs"),
                  "PSS samples: median gap, s": gaps and statistics.median(gaps), "PSS samples: longest gap, s": gaps and max(gaps)})
    return m


def walk(row):
    phase = next(ph for ph in row["phases"] if ph["step"][0] == "f")
    return row["report"]["steps"][phase["from"]:phase["to"]]


def waits_across(row, off_ms, cell):
    """The walk's waits before Wi-Fi off and from it to the walk's end, `off_ms` on the steps' clock."""
    steps = walk(row)
    before = [w for at, _, w in steps if at < off_ms and w is not None]
    during = [w for at, _, w in steps if at >= off_ms]
    painted = [w for w in during if w is not None]
    return during, {f"{cell}: longest wait before the switch, ms": before and max(before), f"{cell}: longest wait across it, ms": painted and max(painted),
                    f"{cell}: steps across it over 100 ms": sum(w > 100 for w in painted), f"{cell}: steps across it passed by unpainted": during.count(None),
                    f"{cell}: errors": sum((row["report"].get("errors") or {}).values())}


def across_switch(row):
    """Cell S: the reader's steps from Wi-Fi off to the walk's end, on the steps' clock, against the steps before it;
    steps painted, the steps after Wi-Fi off before the first that waited over 100 ms or passed unpainted."""
    phase = next(ph for ph in row["phases"] if ph["step"][0] == "f")
    times = {s["what"]: phase["startMs"] + s["issued"] * 1000 for s in row.get("switches") or []}
    if not {"disable", "enable"} <= times.keys():
        return {"S: switches done": len(times)}
    during, m = waits_across(row, times["disable"], "S")
    return {**m, "S: steps painted after Wi-Fi off": next((k for k, w in enumerate(during) if w is None or w > 100), len(during))}


def around_loss(row):
    """Cell O's last poll that read the view surely before the loss and its first surely RESIDUE_DRAIN_S after it, or None."""
    lo, hi = row["loss"]["hostMs"]
    before = [p for p in row["polls"] if p["hostMs"][1] <= lo]
    after = [p for p in row["polls"] if p["hostMs"][0] >= hi + RESIDUE_DRAIN_S * 1000]
    return before[-1] if before else None, after[0] if after else None


def void(row):
    """Why cell O's round tests nothing (docs/client/evidence/frames-owed-at-a-network-loss.md §3), or None: it is valid."""
    if not row.get("polls") or not any(s["what"] == "disable" for s in row.get("switches") or []):
        return "no loss"
    if not row.get("loss"):
        return "no time of the loss in the phone's events"
    lo, hi = row["loss"]["hostMs"]
    if lo > hi:
        return "the loss's interval is inverted"
    if not row["loss"].get("clocksApart"):
        return "no clock check on each side of the loss"
    if row["loss"]["clocksApart"][0] > row["loss"]["clocksApart"][1]:
        return "the phone's clock moved across the loss"
    before, after = around_loss(row)
    if not before or not after:
        return "no read of the view on both sides of the loss"
    if any((p.get("view") or {}).get(k) is None for p in (before, after) for k in ("linkOwed", "linkFrames")):
        return "no count of the frames owed"
    if after["view"].get("at") is None or after["openMs"] - after["view"]["at"] > after["hostMs"][1] - after["hostMs"][0]:
        return "the view after the loss was not read in its poll"
    if owed_at_least(before, after) <= 0:
        return "no frame surely owed"
    return None


def owed_at_least(before, after):
    """The frames owed at the poll before the loss less those that arrived by the poll after it: not whole on the phone at the loss."""
    return before["view"]["linkOwed"] - (after["view"]["linkFrames"] - before["view"]["linkFrames"])


def page_clock(row):
    """This host's ms less the page's `openMs`, from the poll read in the least time, and that poll's half time."""
    p = min(row["polls"], key=lambda p: p["hostMs"][1] - p["hostMs"][0])
    return sum(p["hostMs"]) / 2 - p["openMs"], (p["hostMs"][1] - p["hostMs"][0]) / 2, p["nowMs"] - p["openMs"]


def across_loss(row):
    """Cell O: what the network owed at the loss, the loss on the steps' clock and its error, the bytes' return after it,
    and the waits from it to the walk's end."""
    if void(row) in ("no loss", "no time of the loss in the phone's events"):
        return {}
    lo, hi = row["loss"]["hostMs"]
    host_less_open, join_ms, now_less_open = page_clock(row)
    loss_ms = (lo + hi) / 2 - host_less_open
    off = next(s for s in row["switches"] if s["what"] == "disable")
    before, after = around_loss(row)
    view = (before or {}).get("view") or {}
    owed = owed_at_least(before, after) if void(row) is None else None
    bytes_at = [((p.get("view") or {}).get("bytes"), p["hostMs"]) for p in row["polls"]]
    rise = next((ms for b, ms in bytes_at if before and b is not None and b > view["bytes"]), None)
    still = [ms[0] for b, ms in bytes_at if before and b == view["bytes"]]
    asked8 = next((at for at, i, _ in walk(row) if i == 8), None)
    _, m = waits_across(row, loss_ms, "O")
    return {"O: frames owed at the loss, at least": owed, "O: frames owed at the poll before the loss": view.get("linkOwed"),
            "O: frames arrived at the poll before the loss": view.get("linkFrames"), "O: window at the loss": view.get("window"),
            "O: frames decoded ahead at the loss": view.get("decodedAhead"), "O: the command's own time, ms": off["returnedMs"] - off["issuedMs"],
            "O: Wi-Fi's address gone, after the command returned, ms": (lo + hi) / 2 - off["returnedMs"],
            "O: the loss on the steps' clock, error, ms": (hi - lo) / 2 + join_ms,
            "O: the loss, after the first picture, ms": loss_ms + now_less_open - row["firstPictureMs"],
            "O: Wi-Fi off, after frame 8's ask, ms": None if asked8 is None else loss_ms - asked8,
            "O: no bytes after the loss, at least, ms": still[-1] - hi if still else None,
            "O: bytes again after the loss, at most, ms": None if rise is None else rise[1] - lo, **m}


def failed_after_loss(row):
    """A failed cell O open whose failure was seen once the disable had been issued: the loss's outcome, not a miss."""
    off = next((s["issuedMs"] for s in row.get("switches") or [] if s["what"] == "disable"), None)
    return not row["ok"] and off is not None and off <= row["failedMs"]


def counted(row):
    """A cell O open that enters its arm's verdict: valid, or failed after the loss."""
    return failed_after_loss(row) or (row["ok"] and void(row) is None)


def rode_out(row):
    """A counted nearby open with no step from Wi-Fi off to the walk's end over 100 ms or unpainted; a failed one rode out nothing."""
    m = row["ok"] and across_loss(row)
    return bool(m) and m["O: steps across it over 100 ms"] == 0 and m["O: steps across it passed by unpainted"] == 0


def tally(reasons):
    return ": " + ", ".join(f"{reasons.count(why)} {why}" for why in sorted(set(reasons))) if reasons else ""


def owed_rule(opens):
    """Cell O's rule: opens counted (valid, or failed after the loss, by failure), void and missed ones by reason; nearby
    rides out the loss in at least 9 of its first 10 counted in run order, and pays it once 2 counted did not;
    on demand's wait across the ask in flight, a failed open a step unpainted."""
    lines = []
    for name in ("nearby", "on-demand"):
        rows = [r for r in opens if r["cell"] == "O" and r["arm"] == name]
        if not rows:
            continue
        broke = [r["failure"] for r in rows if failed_after_loss(r)]
        missed = [r["failure"] for r in rows if not r["ok"] and not failed_after_loss(r)]
        voids = [why for why in (void(r) for r in rows if r["ok"]) if why]
        valid = [across_loss(r) for r in rows if r["ok"] and void(r) is None]
        lines.append(f"O {name}: {len(valid)} valid; {len(broke)} failed after the loss{tally(broke)}; "
                     f"{len(voids)} void{tally(voids)}; {len(missed)} missed before it{tally(missed)}")
        n = len(valid) + len(broke)
        if name == "nearby" and n:
            first = [rode_out(r) for r in rows if counted(r)][:10]
            rode = sum(first)
            verdict = "pays the loss" if len(first) - rode >= 2 else "rides out the loss" if len(first) == 10 else "fewer than 10 counted: no verdict"
            lines.append(f"  no step over 100 ms or unpainted from Wi-Fi off, first {len(first)} counted of {n}: {rode} of {len(first)}: {verdict}")
        if name == "on-demand" and n:
            longest = [m["O: longest wait across it, ms"] for m in valid if m["O: longest wait across it, ms"] != []]
            unpainted = sum(m["O: steps across it passed by unpainted"] > 0 for m in valid) + len(broke)
            lines.append(f"  longest wait across the loss {figure(min(longest)) if longest else '-'} to {figure(max(longest)) if longest else '-'} ms; "
                         f"a step unpainted in {unpainted} of {n}")
    return lines


def owed_enough(rows):
    """Cell O stops once each arm has 10 opens counted."""
    return all(sum(r.get("kind") == "open" and r["cell"] == "O" and r["arm"] == name and counted(r) for r in rows) >= 10
               for name in ("nearby", "on-demand"))


def decode_ms(row):
    return ((row["report"].get("view") or {}).get("decodeMs") or {}).get("exact")


def decoders(row):
    """client/transport/downloader.js: min(3, hardwareConcurrency), 3 where the browser gives none."""
    return min(3, (row["report"].get("device") or {}).get("cores") or 3)


def coded_bytes(row):
    """A frame's bytes on the wire, over the frames those bytes brought: a cold open's; a cached one reads none."""
    view = row["report"].get("view") or {}
    got, n = view.get("bytes"), view.get("linkFrames")
    return got / n if got and n else None


def decode_floor(row):
    """The decode's share of the fill had the decoders never waited on the wire: the mean × the frames ÷ the decoders ÷ the fill."""
    d, n, fill = decode_ms(row), (row["report"].get("frames") or {}).get("received"), row["report"].get("fillMs")
    return d * n / decoders(row) / fill if d and n and fill else None


def peak_kib(row):
    return max((kib for _, kib in row.get("pss") or [] if kib is not None), default=None)


def killed(row):
    return "Target crashed" in (row.get("failure") or "")


def median_interval(diffs):
    """The distribution-free interval for the median of `diffs` covering at least 95 %, or None under 6 of them."""
    n, below, k = len(diffs), 0.0, 0
    while k < n // 2:
        below += math.comb(n, k) / 2 ** n
        if 1 - 2 * below < 0.95:
            break
        k += 1
    xs = sorted(diffs)
    return (xs[k - 1], xs[n - k]) if k else None


def crossover(opens):
    """Cell E, per origin and series: the cached opens' decode a frame over the decoders, the cold opens' bits a frame,
    and their quotient, the goodput above which the decode binds the fill (docs/transport/link-profiles.md §The rule)."""
    lines = []
    for o, s in sorted({(r["origin"], r.get("series") or "") for r in opens if r["cell"] == "E"}):
        own = [r for r in opens if r["cell"] == "E" and r["ok"] and (r["origin"], r.get("series") or "") == (o, s)]
        d = [decode_ms(r) / decoders(r) for r in own if r["arm"] == "cached" and decode_ms(r)]
        bits = [coded_bytes(r) * 8 for r in own if r["arm"] == "cold" and coded_bytes(r)]
        if d and bits:
            lines.append(f"E {s} on {o}: {statistics.median(d):.1f} ms a frame over the decoders ({len(d)} cached opens), "
                         f"{statistics.median(bits) / 8e6:.3g} MB a frame, crossover {statistics.median(bits) / statistics.median(d) / 1e3:.0f} Mbit/s")
    return lines


def decode_predictions(opens):
    """Cell E against the page's §2 Q1, per origin: dbts_b1's cached decode a frame, the decode a megapixel across the
    three volumes, and the cold opens' decode floor over their fill."""
    lines = []
    for o in sorted({r["origin"] for r in opens if r["cell"] == "E"}):
        own = [r for r in opens if r["cell"] == "E" and r["ok"] and r["origin"] == o]
        cached = {}
        for s in MEGAPIXELS:
            d = [decode_ms(r) for r in own if r["arm"] == "cached" and r.get("series") == s and decode_ms(r)]
            if d:
                cached[s] = statistics.median(d)
        if "dbts_b1" in cached:
            lo, hi = PREDICTED_B1_DECODE_MS
            inside = lo <= cached["dbts_b1"] <= hi
            lines.append(f"E dbts_b1 on {o}: cached decode a frame, median {cached['dbts_b1']:.0f} ms, "
                         f"{'inside' if inside else 'outside'} {lo}–{hi}: {'holds' if inside else 'refuted'}")
        if len(cached) == len(MEGAPIXELS):
            per = {s: cached[s] / MEGAPIXELS[s] for s in cached}
            spread = max(per.values()) / min(per.values()) - 1
            lines.append(f"E on {o}: cached decode a megapixel, ms: {', '.join(f'{s} {x:.1f}' for s, x in per.items())}; "
                         f"most over least {spread:.0%}: {'refuted as constant' if spread > MOST_MEGAPIXEL_SPREAD else 'holds'}")
        for s in sorted({r.get("series") or "" for r in own if r["arm"] == "cold"}):
            f = [x for r in own if r["arm"] == "cold" and (r.get("series") or "") == s and (x := decode_floor(r)) is not None]
            if f:
                over = sum(x > MOST_FLOOR_OF_FILL for x in f)
                lines.append(f"E {s} on {o}: cold decode floor ÷ fill, median {statistics.median(f):.2f}, most {max(f):.2f}, "
                             f"over {MOST_FLOOR_OF_FILL} in {over} of {len(f)}" + (f": {'refuted' if over else 'holds'}" if s == "dbts_b1" else ""))
    return lines


def frame_memory_rule(opens):
    """Cell M, per origin and series: C9's rule as docs/client/evidence/exact-decode-and-frame-memory-on-a-phone.md §1 Q2
    states it. A pair's arm is its first open that passed or whose renderer was killed; a killed renderer's peak is infinite."""
    lines = []
    for o, s in sorted({(r["origin"], r.get("series") or "") for r in opens if r["cell"] == "M"}):
        first = {}
        for r in opens:
            if r["cell"] == "M" and (r["origin"], r.get("series") or "") == (o, s) and (r["ok"] or killed(r)):
                first.setdefault((r["pair"], r["arm"]), r)
        pairs = sorted({p for p, _ in first if (p, "shared") in first and (p, "transferred") in first})
        peak = {k: math.inf if killed(r) else peak_kib(r) for k, r in first.items()}
        both_killed = [p for p in pairs if math.isinf(peak[p, "shared"]) and math.isinf(peak[p, "transferred"])]
        pairs = [p for p in pairs if p not in both_killed]
        lower = [peak[p, "transferred"] - peak[p, "shared"] for p in pairs]
        fills = [first[p, "shared"]["report"]["fillMs"] - first[p, "transferred"]["report"]["fillMs"]
                 for p in pairs if first[p, "shared"]["ok"] and first[p, "transferred"]["ok"]]
        mem, fill = median_interval(lower), median_interval(fills)
        head = f"M {s} on {o}: {len(pairs)} pairs ({len(both_killed)} void, both renderers killed)"
        if mem is None:
            lines.append(f"{head}: under 6 pairs, rules nothing")
            continue
        head += f"; transferred − shared peak, MiB: interval {mem[0] / 1024:.0f} to {mem[1] / 1024:.0f}, shared lower in {sum(x > 0 for x in lower)}"
        if not (all(x > 0 for x in lower) and mem[0] > 0):
            lines.append(f"{head}; shared goes")
        elif fill is None:
            lines.append(f"{head}; under 6 pairs with both fills, rules nothing")
        else:
            lines.append(f"{head}; shared − transferred fill, ms: interval {fill[0]:.0f} to {fill[1]:.0f}; {'shared goes' if fill[0] > 0 else 'shared stays'}")
    return lines


def figure(x):
    return f"{x:.0f}" if abs(x) >= 100 else f"{x:.3g}"


def read(path):
    rows = [json.loads(line) for line in open(path) if line.strip()]
    opens = [r for r in rows if r.get("kind") == "open" and r["cell"] != "warm-up"]
    lines = [f"{len(opens)} opens, {sum(not r['ok'] for r in opens)} failed"]
    groups = {}
    for r in opens:
        if r["ok"] and not (r["cell"] == "O" and void(r)):
            groups.setdefault((r["cell"], r["arm"], r["origin"], r.get("series") or ""), []).append(measures(r))
    for (cell, name, origin, series), ms in sorted(groups.items()):
        delivered = {r["report"]["series"]["delivery"] for r in opens
                     if r["ok"] and not (r["cell"] == "O" and void(r)) and (r["cell"], r["arm"], r["origin"], r.get("series") or "") == (cell, name, origin, series)}
        lines.append(f"{cell} {name} on {origin}{' ' + series if series else ''}, {len(ms)} opens, delivered {', '.join(sorted(delivered))}")
        for label in ms[0]:
            values = [x[label] for x in ms if x.get(label) not in (None, [])]
            lines.append(f"  {label}: median {figure(statistics.median(values))}, {figure(min(values))} to {figure(max(values))}" if values else f"  {label}: none")
    return "\n".join(lines + crossover(opens) + decode_predictions(opens) + frame_memory_rule(opens) + owed_rule(opens))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--origin", action="append", default=[], help="NAME=https://HOST, its viewer at /; NAME stands for HOST in the rows")
    ap.add_argument("--out")
    ap.add_argument("--cells", default="T,D,J")
    ap.add_argument("--pairs", type=int, default=6)
    ap.add_argument("--seed")
    ap.add_argument("--series", help="series ids of the hosts' list, by commas, each a place of every pair; a host of one series needs none, one of several refuses the start without it")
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
