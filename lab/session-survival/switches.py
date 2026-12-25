#!/usr/bin/env python3
"""The phone's network switched under a page, round by round: the arms interleaved, each switch at a set time from the
page's ready shifted by the round's offset, the OS's network log beside them on one time base. README.md §Switches on the
phone. Standard library only.

  switches.py --base URL --transport FILE --out rows.jsonl --arm NAME=QUERY [--arm ...]
              [--rounds 4 | --order A,B;B,A] [--switch wifi-off@8 --switch wifi-on@20] [--fill 64] [--pace 937]
              [--seed N | --offsets MS,...] [--settle 20] [--budget S] [--page PATH] [--ready JS] [--ready-at JS] [--done JS] [--result JS]
              [--net-log FILE] [--mobile-data-always-on 0|1] [--adb "adb -s SERIAL"] [--package PKG] [--port 9222] [--simulate]
"""
import argparse
import json
import os
import random
import shlex
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "phone"))
sys.path.insert(0, os.path.join(HERE, "..", "devices"))
import devtools  # noqa: E402
import phone_net  # noqa: E402

NOW = "performance.timeOrigin + performance.now()"
CONTEXT_LOST = "Cannot find default execution context"
READY_POLL_S = 0.05
WIFI = {"wifi-off": False, "wifi-on": True}
# A simulated switch, posted to observe.js: a lost Wi-Fi closes the sessions, then the connection fires `change`.
SIMULATED = {"wifi-off": ["close", "change"], "wifi-on": ["change"]}
ALWAYS_ON = "mobile_data_always_on"


def host_ms():
    return time.time() * 1000


def parse_arm(text):
    name, sep, query = text.partition("=")
    if not sep or not name:
        raise ValueError(f"--arm {text!r} is not NAME=QUERY")
    return name, query


def parse_switch(text):
    action, sep, at = text.partition("@")
    if not sep or action not in WIFI:
        raise ValueError(f"--switch {text!r} is not one of {', '.join(WIFI)} @ seconds")
    return action, float(at)


def round_order(arms, rounds, order):
    """Each round's arms: `order` as written (rounds `;`, arms `,`), or else rotated a place a round."""
    if order:
        plan = [r.split(",") for r in order.split(";")]
        unknown = sorted({a for r in plan for a in r} - set(arms))
        if unknown:
            raise ValueError(f"--order names no arm {', '.join(unknown)}")
        return plan
    names = list(arms)
    return [names[r % len(names):] + names[:r % len(names)] for r in range(rounds)]


def parse_offsets(text):
    offsets = [int(ms) for ms in text.split(",")]
    if any(ms < 0 for ms in offsets):
        raise ValueError(f"--offsets {text!r} has a negative offset")
    return offsets


def round_offsets_ms(seed, pace_ms, rounds):
    """Round r's shift of every switch, the r-th draw uniform in [0, pace): the arms of a round share it."""
    if seed is None:
        return [0] * rounds
    draw = random.Random(seed)
    return [draw.randrange(pace_ms) for _ in range(rounds)]


def page_url(base, page, query, fill, pace, nonce):
    parts = [query, f"fill={fill}" if fill else "", f"pace={pace}" if pace else "", f"run={nonce}"]
    return f"{base}{page}{'&' if '?' in page else '?'}{'&'.join(p for p in parts if p)}"


def own_target(before_ids, listing, nonce):
    """The tab this round opened: a page target not listed before it and carrying its nonce, never one found by URL alone."""
    for t in listing:
        if t.get("id") not in before_ids and nonce in t.get("url", "") and t.get("webSocketDebuggerUrl"):
            return t
    return None


def evaluate(page, expression, patience_s=10.0):
    """Chrome 159 lists a tab before its page's context exists and answers `Cannot find default execution context`."""
    until = time.monotonic() + patience_s
    while True:
        try:
            return devtools.evaluate(page, expression)
        except RuntimeError as e:
            if CONTEXT_LOST not in str(e) or time.monotonic() > until:
                raise
            time.sleep(0.2)


def check_transport(base, path, served=None):
    """The page must be served this file, kept outside client/ where the dev server's certificate step rewrites its own."""
    real = os.path.realpath(path)
    client_dir = os.path.realpath(os.path.join(HERE, "..", "..", "client")) + os.sep
    if real.startswith(client_dir):
        raise SystemExit(f"STOP: --transport {path} is inside client/; pass a file outside it to the dev server and here")
    with open(real) as f:
        want = json.load(f)
    if served is None:
        with urllib.request.urlopen(f"{base}/wt/dev-transport.json", timeout=10) as r:
            served = json.load(r)
    if served != want:
        raise SystemExit(f"STOP: {base}/wt/dev-transport.json is not {path}: start the dev server with --transport {path}")
    return want


class Phone:
    def __init__(self, adb, port, package):
        self.adb, self.port = adb, port
        self.package = devtools.browser_package(adb, package)
        devtools.forward(adb, port, self.package)

    def open(self, url):
        subprocess.run(self.adb + ["shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", shlex.quote(url),
                                   self.package], check=True, stdout=subprocess.DEVNULL)

    def switch(self, action, page):
        subprocess.run(self.adb + ["shell", "cmd", "wifi", "set-wifi-enabled", "enabled" if WIFI[action] else "disabled"],
                       check=True)

    def restore(self):
        subprocess.run(self.adb + ["shell", "cmd", "wifi", "set-wifi-enabled", "enabled"], check=False)

    def always_on(self):
        return subprocess.run(self.adb + ["shell", "settings", "get", "global", ALWAYS_ON], check=True,
                              capture_output=True, text=True).stdout.strip()

    def set_always_on(self, value):
        subprocess.run(self.adb + ["shell", "settings", "put", "global", ALWAYS_ON, value], check=True)


class Simulated:
    """A desktop Chromium started with --remote-debugging-port: no adb, each switch posted to the page's observer."""

    def __init__(self, port):
        self.port = port

    def open(self, url):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/json/new?{urllib.parse.quote(url, safe='')}",
                                     method="PUT")
        urllib.request.urlopen(req, timeout=10).close()

    def switch(self, action, page):
        for event in SIMULATED[action]:
            evaluate(page, f"new BroadcastChannel('wtpacs-emulate').postMessage({json.dumps(event)})")

    def restore(self):
        pass


def open_own_tab(device, url, nonce, wait_s=20.0):
    before = {t["id"] for t in devtools.tabs(device.port)}
    device.open(url)
    until = time.monotonic() + wait_s
    while time.monotonic() < until:
        target = own_target(before, devtools.tabs(device.port), nonce)
        if target:
            return target
        time.sleep(0.3)
    raise RuntimeError(f"no new DevTools target carrying run={nonce}")


def close_tab(port, page, target):
    try:
        page.call("Page.close")
    except (OSError, RuntimeError):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/json/close/{target['id']}", timeout=10).close()
        except OSError as e:
            print(f"  tab {target['id']} not closed: {e}", flush=True)
    finally:
        page.ws.sock.close()


def page_ready(page, ready_at_js, row):
    """The page's ready on the driver's clock: its own stamp when it gives one, else the moment the driver saw it."""
    before = time.monotonic()
    row["ready_seen_at"], row["ready_at"] = evaluate(page, f"[{NOW}, {ready_at_js}]")
    seen = (before + time.monotonic()) / 2
    if not isinstance(row["ready_at"], (int, float)):
        row["ready_from"] = "seen"
        return seen
    row["ready_from"] = "page"
    return seen - (row["ready_seen_at"] - row["ready_at"]) / 1000


def one_round(device, a, url, nonce, offset_ms=0):
    target = open_own_tab(device, url, nonce)
    page = devtools.Page(target["webSocketDebuggerUrl"])
    opened = time.monotonic()
    row = {"target": target["id"], "switches": [], "result": None}
    try:
        while not evaluate(page, a.ready):
            if time.monotonic() - opened > 30:
                row["why"] = "not ready in 30 s"
                return row
            time.sleep(READY_POLL_S)
        ready = page_ready(page, a.ready_at, row)
        row["ready_after_ms"] = round((ready - opened) * 1000)
        row["network"] = evaluate(page, "navigator.connection ? navigator.connection.type : null")
        for action, at_s in a.switch:
            from_ready_s = at_s + offset_ms / 1000
            time.sleep(max(0, ready + from_ready_s - time.monotonic()))
            switch = {"action": action, "planned_s": at_s, "from_ready_s": from_ready_s,
                      "after_done": bool(evaluate(page, a.done)),
                      "at": evaluate(page, NOW), "host_before_ms": host_ms()}
            device.switch(action, page)
            switch["host_after_ms"] = host_ms()
            row["switches"].append(switch)
        while not evaluate(page, a.done):
            if time.monotonic() - opened > a.budget:
                row["why"] = f"not done in {a.budget} s"
                return row
            time.sleep(0.5)
        row["result"] = evaluate(page, a.result)
        return row
    finally:
        device.restore()
        close_tab(device.port, page, target)


def stale_tabs(port, base, page):
    want = urllib.parse.urlparse(base + page)
    return [t["url"] for t in devtools.tabs(port)
            if urllib.parse.urlparse(t.get("url", ""))[:3] == (want.scheme, want.netloc, want.path)]


def kinds(result):
    counts = {}
    for e in (result or {}).get("events", []):
        counts[e["kind"]] = counts.get(e["kind"], 0) + 1
    return " ".join(f"{k} {n}" for k, n in sorted(counts.items()))


def fix_always_on(device, value):
    """Written then read back before the cell: a phone that does not keep the value stops the run."""
    device.set_always_on(value)
    got = device.always_on()
    if got != value:
        raise SystemExit(f"STOP: {ALWAYS_ON} reads {got!r} after writing {value!r}")


def run(a):
    arms = dict(a.arm)
    plan = round_order(arms, a.rounds, a.order)
    offsets = a.offsets or round_offsets_ms(a.seed, a.pace, len(plan))
    if len(offsets) != len(plan):
        raise SystemExit(f"STOP: --offsets gives {len(offsets)} offsets for {len(plan)} rounds")
    check_transport(a.base, a.transport)
    device = Simulated(a.port) if a.simulate else Phone(a.adb, a.port, a.package)
    if a.mobile_data_always_on is not None:
        fix_always_on(device, a.mobile_data_always_on)
    stale = stale_tabs(a.port, a.base, a.page)
    if stale:
        raise SystemExit(f"STOP: close the tabs already showing {a.page} first: {stale}")
    end_net = phone_net.start(a.adb, a.net_log) if a.net_log and not a.simulate else None
    try:
        with open(a.out, "a") as out:
            for r, names in enumerate(plan):
                for name in names:
                    nonce = uuid.uuid4().hex[:12]
                    url = page_url(a.base, a.page, arms[name], a.fill, a.pace, nonce)
                    began = host_ms()
                    row = {"round": r, "arm": name, "query": arms[name], "url": url, "began": began,
                           "time_base": "ready", "offset_ms": offsets[r]}
                    try:
                        if a.mobile_data_always_on is not None:
                            row[ALWAYS_ON] = device.always_on()
                        row.update(one_round(device, a, url, nonce, offsets[r]))
                    except Exception as e:
                        device.restore()
                        row.update({"result": None, "why": f"raised {e!r}"})
                    row["ended"] = host_ms()
                    out.write(json.dumps(row) + "\n")
                    out.flush()
                    print(f"round {r} {name}: network {row.get('network')}, "
                          f"{'done' if row['result'] else row.get('why')}; {kinds(row['result'])}", flush=True)
                    time.sleep(a.settle)
    finally:
        device.restore()
        if end_net:
            end_net()


def parse(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", required=True, help="the static host, as the phone reaches it")
    ap.add_argument("--transport", required=True, help="the file the dev server serves as /wt/dev-transport.json")
    ap.add_argument("--out", required=True, help="JSON rows, appended")
    ap.add_argument("--arm", action="append", type=parse_arm, required=True, help="NAME=QUERY, the page's options")
    ap.add_argument("--rounds", type=int, default=4)
    ap.add_argument("--order", help="each round's arms: A,B;B,A (default: rotated a place a round)")
    ap.add_argument("--switch", action="append", type=parse_switch,
                    help="ACTION@S, s from the page's ready (--ready-at, else the driver's first true --ready), plus the round's offset")
    ap.add_argument("--seed", type=int, help="draws each round's offset in [0, --pace) ms (default: no offset)")
    ap.add_argument("--offsets", type=parse_offsets,
                    help="MS,... each round's offset as given, one a round; a void re-run is --order ARM --offsets O_R")
    ap.add_argument("--fill", type=int, default=64, help="frames, 0 to leave the page's own")
    ap.add_argument("--pace", type=int, default=0, help="ms between asks, 0 for a fill")
    ap.add_argument("--settle", type=float, default=20, help="s between rounds")
    ap.add_argument("--budget", type=float, help="s from the tab's opening to done (default fill x pace + 90)")
    ap.add_argument("--page", default="/lab/session-survival/index.html")
    ap.add_argument("--ready", default="!!globalThis.__wtpacsReady", help="JS, true once the page has dialled")
    ap.add_argument("--ready-at", default="globalThis.__wtpacsReadyAt",
                    help="JS, the page's ready on its own clock (ms, as performance.timeOrigin + now); null if it has none")
    ap.add_argument("--done", default="!!globalThis.__wtpacsDone", help="JS, true once the page has its result")
    ap.add_argument("--result", default="globalThis.__wtpacsResult", help="JS, the page's result")
    ap.add_argument("--net-log", help="phone_net.py's rows for the whole run, appended")
    ap.add_argument("--mobile-data-always-on", choices=["0", "1"], help="written before the cell, read before each try; a phone run needs it")
    ap.add_argument("--adb", type=shlex.split, default=[os.path.expanduser("~/opt/platform-tools/adb")])
    ap.add_argument("--port", type=int, default=9222)
    ap.add_argument("--package", help="the browser under test, on a phone a channel of its own (com.chrome.beta)")
    ap.add_argument("--simulate", action="store_true", help="desktop Chromium, each switch simulated in the page")
    a = ap.parse_args(argv)
    if a.simulate and (a.net_log or a.mobile_data_always_on):
        ap.error("--net-log and --mobile-data-always-on follow a phone's adb; --simulate has none")
    if not a.simulate and a.mobile_data_always_on is None:
        ap.error(f"a phone run fixes {ALWAYS_ON}: give --mobile-data-always-on")
    if a.seed is not None and a.offsets:
        ap.error("--seed draws the offsets and --offsets gives them: one or the other")
    if a.seed is not None and a.pace <= 0:
        ap.error("--seed draws offsets in [0, --pace): it needs a --pace")
    a.switch = sorted(a.switch or [("wifi-off", 8.0), ("wifi-on", 20.0)], key=lambda s: s[1])
    if a.budget is None:
        a.budget = a.fill * a.pace / 1000 + 90
    return a


if __name__ == "__main__":
    run(parse())
