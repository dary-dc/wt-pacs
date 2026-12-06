#!/usr/bin/env python3
"""Session survival: each cell's runs on a phone over `adb`, or on this host's browser behind a link_impair.py relay; one JSON row a run in OUT/rows.jsonl.

usage: survival.py phone OUT --dial HOST [--cells O,H1,…] [--runs N]       the phone, its sessions to HOST
       survival.py phone OUT --series X.sbnd                                the same against this host's servers (the dry run)
       survival.py loopback OUT --series X.sbnd [--cells O,H1,H3,L]         this host's browser, the relay standing in for the radios
Run again on the same OUT, it takes only the runs not yet in it or void. docs/phone-rows/survival-device.md
"""

import argparse
import json
import os
import queue
import re
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import uuid
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit

sys.path.insert(0, str(Path(__file__).parent))
import release_round as rr  # noqa: E402

ROOT = rr.ROOT
PAGE_PORT = rr.PAGE["g8"]
SERVER_PORT, RELAY_PORT, CONTROL_PORT = 4433, 5433, 5556
VIEW = "dbts_b1-q8-g8"
# After the link is back: the throttle's longest hold, 90 s, and a margin (survival-device.md item 5).
RECOVER_S = 120
OPEN_S = 120
SAMPLE_S = 1
# A resume with a network change this close before it is the change's, not a false re-dial.
CHANGE_MS = 10_000
# A run counts only with a frame arrived this close before t0.
OWED_MS = 1_000


def cell(open, start, trigger, lengths, actions, cut=True):
    """`trigger`: a frame count, or 0 for the fill whole; `actions(length)`: `(seconds after t0, action)` each."""
    return {"open": open, "start": start, "trigger": trigger, "lengths": lengths, "actions": actions, "cut": cut}


OUTAGES = [60, 10, 300, 300, 10, 60]
CELLS = {
    "O": cell("exact", "wifi", 10, OUTAGES, lambda s: [(0, "off"), (s, "wifi")]),
    "O-press": cell("view", "wifi", 0, OUTAGES, lambda s: [(0, "off"), (1, "press"), (1 + s, "wifi")]),
    "H1": cell("exact", "wifi", 10, [None] * 5, lambda _: [(0, "to_cell")]),
    "H2": cell("exact", "cell", 10, [None] * 5, lambda _: [(0, "to_wifi")]),
    "H3": cell("exact", "wifi", 5, [None] * 3, lambda _: [(0, "to_cell"), (20, "to_wifi"), (40, "to_cell"), (60, "to_wifi")]),
    "L": cell("view", "wifi", 5, [10, 60, 300] * 2, lambda s: [(0, "lock"), (s, "unlock")], cut=False),
    "L-doze": cell("view", "wifi", 0, [120] * 3, lambda s: [(0, "lock"), (1, "doze"), (s, "undoze"), (s + 1, "unlock"), (s + 3, "press")], cut=False),
    "I": cell("view", "cell", 0, [10, 60, 300] * 3, lambda s: [(s, "press"), (s + 5, "far")], cut=False),
    "S": cell("exact", "cell", 1, [None] * 3, lambda _: [], cut=False),
}
# A cell's action that needs no answer from the page; the rest are the page's own.
PAGE_ACTIONS = {"press", "far"}


def runs(cells, only=None):
    """Each cell's runs in its order, `{cell, run, length}`; `only` caps the runs a cell."""
    return [{"cell": c, "run": k, "length": s} for c in cells for k, s in enumerate(CELLS[c]["lengths"][:only])]


# Derived readings, page-clock ms throughout: docs/phone-rows/survival-device.md §The record of each run.

def flatten(samples):
    """The run's arrivals and refusals in order, and its resumes, from the samples as posted."""
    arrivals = [a for s in samples for a in s["arrivals"]]
    refusals = [r for s in samples for r in s["refusals"]]
    last = samples[-1] if samples else {}
    resumes = sorted(t for side in ("view", "exact") for t in ((last.get(side) or {}).get("resumedAt") or []))
    return arrivals, refusals, resumes


def owed_at(t0, arrivals, frames):
    """Frames were owed at t0: fewer arrived than the open asks, one in the second before."""
    before = [at for _, at in arrivals if at < t0]
    return len(before) < (frames or float("inf")) and any(at >= t0 - OWED_MS for at in before)


def derived(row):
    """noticed, back, false re-dials, withheld, the fill completed: survival-device.md §The record of each run."""
    samples, t0 = row["samples"], row["t0Page"]
    arrivals, refusals, resumes = flatten(samples)
    after = lambda ts, t: next((x for x in ts if x >= t), None)
    since = lambda t: None if t is None else round(t - t0)
    resumed = after(resumes, t0)
    refused = after([at for _, at, *_ in refusals], t0)
    noticed = min([t for t in (resumed, refused) if t is not None], default=None)
    held_until = t0 + 1000 * row["heldS"]
    back = after([at for _, at in arrivals], max(held_until, resumed or t0))
    changes = [at for kind, at in row["events"] if kind.startswith(("connection:", "online", "offline"))]
    false = [] if row["cut"] else [t for t in resumes if t >= t0 and not any(t - CHANGE_MS <= c <= t for c in changes)]
    last = samples[-1] if samples else {}
    press = next((at for kind, at in row["events"] if kind == "press"), None)
    lossless = next((s["at"] for s in samples if press and s["at"] >= press and s["quality"] == "lossless"), None)
    return {
        "owedAtT0": owed_at(t0, arrivals, row["frames"]), "noticedMs": since(noticed), "backMs": since(back),
        "resumesAfterT0": [since(t) for t in resumes if t >= t0], "falseRedials": len(false),
        "withheld": last.get("withheld"), "withheldFrames": sorted({i for i, _, _, w, _ in refusals if w}),
        "failedOnce": sorted({i for i, _, lost, w, _ in refusals if lost and not w}),
        "fromCache": last.get("fromCache"), "fillCompleted": last.get("fillMs") is not None, "fillMs": last.get("fillMs"), "have": last.get("have"),
        "losslessAfterHeldMs": None if lossless is None else round(lossless - held_until),
    }


class Driver:
    """The page host's half: every sample posted lands in `inbox`; `orders[token]` is the next post's answer."""

    def __init__(self):
        self.inbox = queue.Queue()
        self.orders = {}

    def handler(self, dev):
        driver = self

        class Handler(dev.Handler):
            revalidate = True

            def do_POST(self):
                url = urlsplit(self.path)
                token = parse_qs(url.query).get("round", [""])[0]
                driver.inbox.put((token, url.path, json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")))
                answer = json.dumps(driver.orders.pop(token, {}) if url.path == "/round/sample" else {}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(answer)))
                self.end_headers()
                self.wfile.write(answer)

        return Handler


class Relay:
    """The loopback's radios: link_impair.py between the browser and series-server; `off` drops every datagram until `wifi`."""

    def __init__(self, out, rate_kbit):
        self.out, self.rate_kbit, self.proc = out, rate_kbit, None

    def start(self):
        self.stop()
        self.proc = subprocess.Popen([sys.executable, ROOT / "lab/scripts/link_impair.py", "--udp", f"{RELAY_PORT}:{SERVER_PORT}", "--delay-ms", "10",
                                      "--rate-kbit", str(self.rate_kbit), "--rate-up-kbit", str(self.rate_kbit), "--control-port", str(CONTROL_PORT)],
                                     stdout=(self.out / "relay.log").open("a"), stderr=subprocess.STDOUT)
        time.sleep(1)

    def send(self, command):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.sendto(command.encode(), ("127.0.0.1", CONTROL_PORT))

    def stop(self):
        if self.proc:
            self.proc.terminate()
            self.proc.wait()
            self.proc = None


class Loopback(rr.Desktop):
    """This host's browser on its DevTools port; the relay stands in for the radios, a frozen page for the lock."""

    def __init__(self, dial, relay):
        super().__init__(dial)
        self.relay = relay

    def prepare(self, start):
        self.relay.start()

    def clock(self):
        return time.time() * 1000

    def act(self, action):
        if action == "off":
            self.relay.send("blackout 3600000")
        elif action == "wifi":
            self.relay.send("blackout 0")
        elif action in ("to_cell", "to_wifi"):
            self.relay.send("cut")
        elif action in ("lock", "unlock"):
            return lifecycle("frozen" if action == "lock" else "active")
        else:
            raise SystemExit(f"refused: {action} has no loopback analogue")

    def sample(self):
        return {}


def lifecycle(state, devtools="http://127.0.0.1:9222"):
    """Page.setWebLifecycleState on every page tab; its answer, so a refusal is kept."""
    with urllib.request.urlopen(f"{devtools}/json/list", timeout=3) as r:
        tabs = [t for t in json.load(r) if t["type"] == "page"]
    return [rr.devtools(t["webSocketDebuggerUrl"], "Page.setWebLifecycleState", {"state": state}) for t in tabs]


class Phone(rr.Phone):
    """The phone's radios, screen and idle state by `adb shell`; the page over USB, so a radio off cuts the sessions, never the page."""

    SHELL = {
        "off": [("svc", "wifi", "disable"), ("svc", "data", "disable")],
        "wifi": [("svc", "wifi", "enable")],
        "to_cell": [("svc", "data", "enable"), ("svc", "wifi", "disable")],
        "to_wifi": [("svc", "wifi", "enable")],
        "lock": [("input", "keyevent", "KEYCODE_SLEEP")],
        "unlock": [("input", "keyevent", "KEYCODE_WAKEUP"), ("input", "keyevent", "82")],
        "doze": [("dumpsys", "battery", "unplug"), ("dumpsys", "deviceidle", "force-idle")],
        "undoze": [("dumpsys", "deviceidle", "unforce"), ("dumpsys", "battery", "reset")],
    }
    START = {"wifi": [("svc", "data", "enable"), ("svc", "wifi", "enable")], "cell": [("svc", "data", "enable"), ("svc", "wifi", "disable")]}

    def prepare(self, start):
        for command in self.START[start]:
            self.shell(*command)
        time.sleep(5)

    def clock(self):
        """The phone's own ms, the page's clock; the laptop's where the phone does not answer."""
        text = self.shell("date", "+%s%3N").strip()
        return float(text) if text.isdigit() else time.time() * 1000

    def act(self, action):
        for command in self.SHELL[action]:
            self.shell(*command)

    def sample(self):
        """The default network's transport, the screen and Doze: no operator, cell, place or address."""
        connectivity = self.shell("dumpsys", "connectivity")
        default = next((line for line in connectivity.splitlines() if "Active default network" in line or "NetworkAgentInfo" in line and "DEFAULT" in line), "")
        return {"transport": next((t for t in ("WIFI", "CELLULAR") if t in default), None),
                "wakefulness": (re.search(r"mWakefulness=(\w+)", self.shell("dumpsys", "power")) or [None, None])[1],
                "deepIdle": self.shell("dumpsys", "deviceidle", "get", "deep").strip() or None}


class Run:
    """One open of one cell: the page opened, the trigger waited for, the actions at their times, the record until the fill completes or the wait is up."""

    def __init__(self, device, driver, out, secrets, page):
        self.device, self.driver, self.out, self.secrets, self.page = device, driver, out, secrets, page
        self.file = out / "rows.jsonl"
        self.rows = [json.loads(line) for line in self.file.read_text().splitlines()] if self.file.exists() else []

    def write(self, row):
        text = rr.stripped(json.dumps(row), self.secrets)
        self.rows.append(json.loads(text))
        with self.file.open("a") as f:
            f.write(text + "\n")

    def done(self, c, k):
        """A void run is run again: one not ok, or, in a cell triggered by a frame count, one with nothing owed at t0."""
        owed = CELLS[c]["trigger"] != 0
        return any(r.get("cell") == c and r.get("run") == k and r.get("kind") == "run" and r.get("ok") and (r.get("owedAtT0") or not owed)
                   for r in self.rows)

    def __call__(self, c, k, length):
        spec = CELLS[c]
        token = uuid.uuid4().hex
        samples, events, states, acted, result = [], [], [], [], None
        self.device.prepare(spec["start"])
        wiped = self.wipe()
        self.device.open(self.page(spec["open"], token))
        t0 = t0_page = None
        plan = spec["actions"](length)
        held_s = max([at for at, _ in plan], default=0)
        deadline = time.monotonic() + OPEN_S
        while time.monotonic() < deadline:
            try:
                of, path, body = self.driver.inbox.get(timeout=1)
            except queue.Empty:
                of = None
            if of == token and path == "/round/result":
                result = body
                break
            if of == token:
                samples += body["samples"]
                events += body["events"]
            have = sum(len(s["arrivals"]) for s in samples)
            filled = bool(samples) and samples[-1]["fillMs"] is not None
            if t0 is None and samples and (filled if spec["trigger"] == 0 else have >= spec["trigger"]):
                t0, t0_page = time.monotonic(), self.device.clock()
                states.append({"at": t0_page, **self.device.sample()})
                threading.Thread(target=self.act, args=(plan, t0, token, acted), daemon=True).start()
                deadline = t0 + held_s + RECOVER_S
            if t0 is not None and filled and time.monotonic() > t0 + held_s and len(acted) == len(plan):
                deadline = min(deadline, time.monotonic() + 5)
        self.driver.orders[token] = {"stop": True}
        result = result or self.wait_result(token, samples, events)
        self.device.close()
        row = {"kind": "run", "at": time.time(), "cell": c, "run": k, "length": length, "open": spec["open"], "cut": spec["cut"],
               "t0Page": t0_page, "heldS": held_s, "acted": acted, "states": states, "frames": (result or {}).get("frames"),
               "wiped": wiped, "ok": bool(wiped and result and result.get("ok") and t0_page is not None),
               "failure": None if t0_page else "the trigger never came",
               "samples": samples, "events": events, "result": result}
        if t0_page is not None and samples:
            row.update(derived(row))
        self.write(row)
        return row

    def wipe(self):
        """The site's storage emptied before each open, so no frame comes from the downloader's cache."""
        token = uuid.uuid4().hex
        self.device.open(f"http://127.0.0.1:{PAGE_PORT}/lab/devices/wipe.html?round={token}")
        end = time.monotonic() + 30
        while time.monotonic() < end:
            try:
                of, path, body = self.driver.inbox.get(timeout=1)
            except queue.Empty:
                continue
            if (of, path) == (token, "/round/wiped"):
                self.device.close()
                return body["ok"]
        self.device.close()
        return False

    def wait_result(self, token, samples, events, seconds=15):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            try:
                of, path, body = self.driver.inbox.get(timeout=1)
            except queue.Empty:
                continue
            if of == token and path == "/round/sample":
                samples += body["samples"]
                events += body["events"]
            elif of == token and path == "/round/result":
                return body
        return None

    def act(self, plan, t0, token, acted):
        for at, action in plan:
            time.sleep(max(0, t0 + at - time.monotonic()))
            if action in PAGE_ACTIONS:
                self.driver.orders[token] = {action: True}
                answer = None
            else:
                answer = self.device.act(action)
            acted.append([action, round((time.monotonic() - t0) * 1000), answer])


def serve(driver, args, run_dir):
    """The page on PAGE_PORT: one local series behind the relay, or the host's series by id (`?series=`)."""
    dev = rr.dev_server()
    Handler = driver.handler(dev)
    if args.series:
        meta = run_dir / "metadata.json"
        meta.write_text(json.dumps(metadata_of(args.series)))
        cert = json.loads((ROOT / "client/dev-transport.json").read_text())["cert_sha256"]
        transport = run_dir / "transport.json"
        transport.write_text(json.dumps({"wt_url": f"https://127.0.0.1:{RELAY_PORT}/", "cert_sha256": cert}))
        Handler.metadata, Handler.transport = meta, transport
        return dev, Handler, lambda open, token: f"http://127.0.0.1:{PAGE_PORT}/?{urlencode({'opts': '{}', 'survival': token})}"
    Handler.series_dir = rr.mirrored(args.source or f"https://{args.dial}", VIEW, run_dir)
    Handler.csp = dev.policy(args.dial)
    return dev, Handler, lambda open, token: f"http://127.0.0.1:{PAGE_PORT}/?{urlencode({'opts': '{}', 'survival': token, 'series': VIEW, 'delivery': open})}"


def metadata_of(sbnd):
    """The bundle's own metadata, which the page reads at /series/metadata: client/viewer/check.mjs."""
    b = Path(sbnd).read_bytes()
    count, size = int.from_bytes(b[12:16], "little"), int.from_bytes(b[8:12], "little")
    return json.loads(b[16 + 12 * count:16 + 12 * count + size])


def start_server(sbnd, out):
    log = (out / "server.log").open("w+")
    cert = ROOT / "server/dev-cert"
    proc = subprocess.Popen([ROOT / "target/release/series-server", "--port", str(SERVER_PORT), "--bind", "127.0.0.1", "--series", sbnd,
                             "--cert-pem", cert / "cert.pem", "--key-pem", cert / "key.pem"], stdout=log, stderr=subprocess.STDOUT)
    for _ in range(100):
        time.sleep(0.1)
        if "transport=" in Path(log.name).read_text():
            return proc
    proc.kill()
    raise SystemExit(f"refused: series-server did not start:\n{Path(log.name).read_text()[-2000:]}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("device", choices=["phone", "loopback"])
    p.add_argument("out", type=Path)
    p.add_argument("--dial", help="phone: the host the sessions dial, by name")
    p.add_argument("--source", help="phone: where the host's page is, default https://DIAL")
    p.add_argument("--series", type=Path, help="one local .sbnd, served behind the relay (loopback, or the phone's dry run)")
    p.add_argument("--cells", help="default every cell the device can run, in priority order")
    p.add_argument("--runs", type=int, help="at most these runs a cell")
    p.add_argument("--rate-kbit", type=int, default=8000, help="loopback: the relay's rate each way, so a fill outlasts the cut")
    args = p.parse_args()
    if bool(args.dial) == bool(args.series):
        p.error("one of --dial (a host) and --series (a local series)")
    loopback_cells = ["O", "H1", "H3", "L"]
    cells = (args.cells or ",".join(loopback_cells if args.device == "loopback" else CELLS)).split(",")
    for c in cells:
        if c not in CELLS:
            raise SystemExit(f"refused: no cell {c} ({', '.join(CELLS)})")
        if args.device == "loopback" and c not in loopback_cells:
            raise SystemExit(f"refused: {c} has no loopback analogue ({', '.join(loopback_cells)})")
    args.out.mkdir(parents=True, exist_ok=True)
    for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, lambda *_: sys.exit("stopped; the same command goes on from here"))
    relay = Relay(args.out, args.rate_kbit)
    server = start_server(args.series.resolve(), args.out) if args.series else None
    device = Loopback("127.0.0.1", relay) if args.device == "loopback" else Phone(args.dial or "127.0.0.1")
    if args.device == "phone" and args.series:
        device.prepare = lambda start, prepare=device.prepare: (prepare(start), relay.start())
    try:
        driver = Driver()
        _, Handler, page = serve(driver, args, args.out)
        rr.serve(Handler, PAGE_PORT)
        secrets = [(v, n) for v, n in ((getattr(device, "serial", None), "PHONE"), *(rr.server_secrets(args.dial) if args.dial else []),
                                       (socket.gethostname(), "HOST"), (str(Path.home()), "HOME")) if v and v != "127.0.0.1"]
        run = Run(device, driver, args.out, secrets, page)
        todo = [r for r in runs(cells, args.runs) if not run.done(r["cell"], r["run"])]
        print(f"{args.device}: {len(todo)} runs to go", flush=True)
        for r in todo:
            row = run(r["cell"], r["run"], r["length"])
            print(f"  {r['cell']} run {r['run'] + 1}" + (f" {r['length']} s" if r["length"] else "") + ": "
                  + (f"owed {row.get('owedAtT0')}, noticed {row.get('noticedMs')} ms, back {row.get('backMs')} ms, withheld {row.get('withheld')}, "
                     f"fill {'completed' if row.get('fillCompleted') else 'NOT completed'}" if row["t0Page"] else f"FAILED: {row['failure']}"), flush=True)
    finally:
        relay.stop()
        if server:
            server.terminate()
        device.leave()


if __name__ == "__main__":
    main()
