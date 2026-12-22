#!/usr/bin/env python3
"""The phone's network switched under a page, round by round: the arms interleaved, each switch at a set time, the OS's
network log beside them on one time base. README.md §Switches on the phone. Standard library only.

  switches.py --base URL --transport FILE --out rows.jsonl --arm NAME=QUERY [--arm ...]
              [--rounds 4 | --order A,B;B,A] [--switch wifi-off@8 --switch wifi-on@20] [--fill 64] [--pace 937]
              [--settle 20] [--budget S] [--page PATH] [--ready JS] [--done JS] [--result JS]
              [--net-log FILE] [--adb "adb -s SERIAL"] [--port 9222] [--simulate]
"""
import argparse
import json
import os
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
WIFI = {"wifi-off": False, "wifi-on": True}
# A simulated switch, posted to observe.js: a lost Wi-Fi closes the sessions, then the connection fires `change`.
SIMULATED = {"wifi-off": ["close", "change"], "wifi-on": ["change"]}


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
    def __init__(self, adb, port):
        self.adb, self.port = adb, port
        subprocess.run(adb + ["forward", f"tcp:{port}", "localabstract:chrome_devtools_remote"], check=True,
                       stdout=subprocess.DEVNULL)

    def open(self, url):
        subprocess.run(self.adb + ["shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", shlex.quote(url),
                                   "com.android.chrome"], check=True, stdout=subprocess.DEVNULL)

    def switch(self, action, page):
        subprocess.run(self.adb + ["shell", "cmd", "wifi", "set-wifi-enabled", "enabled" if WIFI[action] else "disabled"],
                       check=True)

    def restore(self):
        subprocess.run(self.adb + ["shell", "cmd", "wifi", "set-wifi-enabled", "enabled"], check=False)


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


def one_round(device, a, url, nonce):
    target = open_own_tab(device, url, nonce)
    page = devtools.Page(target["webSocketDebuggerUrl"])
    opened = time.monotonic()
    row = {"target": target["id"], "switches": [], "result": None}
    try:
        while not evaluate(page, a.ready):
            if time.monotonic() - opened > 30:
                row["why"] = "not ready in 30 s"
                return row
            time.sleep(0.2)
        row["ready_after_ms"] = round((time.monotonic() - opened) * 1000)
        row["network"] = evaluate(page, "navigator.connection ? navigator.connection.type : null")
        for action, at_s in a.switch:
            time.sleep(max(0, opened + at_s - time.monotonic()))
            switch = {"action": action, "planned_s": at_s, "after_done": bool(evaluate(page, a.done)),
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


def run(a):
    arms = dict(a.arm)
    plan = round_order(arms, a.rounds, a.order)
    check_transport(a.base, a.transport)
    device = Simulated(a.port) if a.simulate else Phone(a.adb, a.port)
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
                    row = {"round": r, "arm": name, "query": arms[name], "url": url, "began": began}
                    try:
                        row.update(one_round(device, a, url, nonce))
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
    ap.add_argument("--switch", action="append", type=parse_switch, help="ACTION@S, s from the driver finding the tab")
    ap.add_argument("--fill", type=int, default=64, help="frames, 0 to leave the page's own")
    ap.add_argument("--pace", type=int, default=0, help="ms between asks, 0 for a fill")
    ap.add_argument("--settle", type=float, default=20, help="s between rounds")
    ap.add_argument("--budget", type=float, help="s from the tab's opening to done (default fill x pace + 90)")
    ap.add_argument("--page", default="/lab/session-survival/index.html")
    ap.add_argument("--ready", default="!!globalThis.__wtpacsReady", help="JS, true once the page has dialled")
    ap.add_argument("--done", default="!!globalThis.__wtpacsDone", help="JS, true once the page has its result")
    ap.add_argument("--result", default="globalThis.__wtpacsResult", help="JS, the page's result")
    ap.add_argument("--net-log", help="phone_net.py's rows for the whole run, appended")
    ap.add_argument("--adb", type=shlex.split, default=[os.path.expanduser("~/opt/platform-tools/adb")])
    ap.add_argument("--port", type=int, default=9222)
    ap.add_argument("--simulate", action="store_true", help="desktop Chromium, each switch simulated in the page")
    a = ap.parse_args(argv)
    if a.net_log and a.simulate:
        ap.error("--net-log follows a phone's adb; --simulate has none")
    a.switch = sorted(a.switch or [("wifi-off", 8.0), ("wifi-on", 20.0)], key=lambda s: s[1])
    if a.budget is None:
        a.budget = a.fill * a.pace / 1000 + 90
    return a


if __name__ == "__main__":
    run(parse())
