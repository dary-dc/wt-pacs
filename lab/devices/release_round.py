#!/usr/bin/env python3
"""The release round: the cells' opens on a phone over `adb`, or on this host's Chrome; one JSON row an open in OUT/rows.jsonl.

usage: release_round.py phone|desktop OUT --series DIR [--dial ADDR] [--pairs N] [--cells K,G,…]
Run again on the same OUT, it takes only the pairs not yet whole. docs/phone-rows/round-3-release.md
"""

import argparse
import base64
import hashlib
import importlib.util
import json
import os
import queue
import re
import shlex
import shutil
import signal
import socket
import ssl
import struct
import subprocess
import sys
import threading
import time
import urllib.request
import uuid
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit

ROOT = Path(__file__).resolve().parents[2]
VIEWS = {"g8": "dbts_b1-q8-g8", "g1": "dbts_b1-q8-g1", "exact": "dbts_b1"}
QUIC = {"g8": 4433, "exact": 4434, "g1": 4435}
PAGE = {"g8": 8765, "exact": 8766, "g1": 8767}
OPEN_S = 240
# An even number of pairs balances the ABBA order.
PAIRS = 12
# Opens failed in a row after which the round stops: the link, the browser or a server is gone.
FAILED_IN_A_ROW = 4


def opened(arm, view, steps, client="ts", wipe=True):
    return {"arm": arm, "view": view, "steps": steps, "client": client, "wipe": wipe}


# Each cell's two arms. K's reopen needs its first open's store, so its order is fixed; the others alternate ABBA.
CELLS = {
    "K": [opened("first", "g8", "store", wipe=False), opened("reopen", "g8", "f200,b200,f40,b40,l5")],
    "G-jump": [opened("g8", "g8", "j45,j20,j49"), opened("g1", "g1", "j45,j20,j49")],
    "G-scroll": [opened("g8", "g8", "f200,b40,f40"), opened("g1", "g1", "f200,b40,f40")],
    "T": [opened("webtransport", "g8", "f40,b40"), opened("websocket", "g8", "f40,b40", client="ws")],
    "E": [opened("view", "g8", "f200,b40"), opened("exact", "exact", "f200,b40")],
}
FIXED = {"K"}
WARM_UPS = [opened("g8", "g8", "j20"), opened("websocket", "g8", "j20", client="ws"), opened("g1", "g1", "j20"), opened("exact", "exact", "j20")]


def plan(cells, pairs):
    """The round's pairs in priority order, cell by cell, each `{cell, pair, opens}`."""
    for cell in cells:
        if cell not in CELLS:
            raise SystemExit(f"refused: no cell {cell} ({', '.join(CELLS)})")
    return [{"cell": c, "pair": p, "opens": CELLS[c] if c in FIXED or p % 2 == 0 else CELLS[c][::-1]} for c in cells for p in range(pairs)]


def whole(rows, cell, pair):
    """The last attempt at this pair in which both opens passed, or None."""
    attempts = {}
    for r in rows:
        if r.get("kind") == "open" and (r["cell"], r["pair"]) == (cell, pair) and r.get("ok"):
            attempts.setdefault(r["attempt"], {})[r["arm"]] = r
    both = [a for _, a in sorted(attempts.items()) if len(a) == 2]
    return both[-1] if both else None


PRIVATE = re.compile(r"\b(?:10\.\d+|192\.168|172\.(?:1[6-9]|2\d|3[01])|169\.254|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d+\.\d+\b")
MAC = re.compile(r"\b(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}\b")


def stripped(text, secrets):
    """A row fit for a public repository: each secret by its name, then any private address or MAC left."""
    for value, name in secrets:
        text = text.replace(value, name)
    return MAC.sub("MAC", PRIVATE.sub("ADDRESS", text))


def spki_hash(pem):
    """The certificate's public key as Chrome's --ignore-certificate-errors-spki-list takes it; gen_dev_cert.sh makes a P-256 key."""
    der = ssl.PEM_cert_to_DER_cert(pem)
    at = der.index(bytes.fromhex("3059301306072a8648ce3d020106082a8648ce3d030107034200"))
    return base64.b64encode(hashlib.sha256(der[at:at + 91]).digest()).decode()


class Phone:
    """Chrome on the phone; its pages over `adb reverse`, the sessions over Wi-Fi."""

    chrome = "com.android.chrome"
    gap_s = 5
    stay_on = ("settings", "put", "global", "stay_on_while_plugged_in")

    def __init__(self, dial):
        self.dial = dial
        self.adb_path = os.environ.get("ADB", "adb")
        if self.adb("get-state").strip() != "device":
            raise SystemExit("refused: adb sees no phone. Plug it in, allow USB debugging on its screen, and run this again")
        self.serial = self.adb("get-serialno").strip()
        self.was = self.shell("settings", "get", "global", "stay_on_while_plugged_in").strip()
        self.reach()
        for _ in range(60):
            if "mDreamingLockscreen=true" not in self.shell("dumpsys", "window"):
                break
            print("the phone is locked: unlock it", flush=True)
            time.sleep(5)

    def adb(self, *args):
        """A call's output; empty when it fails or hangs, which `reach` then waits out."""
        try:
            run = subprocess.run([self.adb_path, *args], capture_output=True, text=True, errors="replace", timeout=60)
        except subprocess.TimeoutExpired:
            return ""
        return run.stdout if run.returncode == 0 else ""

    def shell(self, *args):
        return self.adb("shell", shlex.join(args))

    def reach(self):
        """The phone there, its ports forwarded, its screen kept on; waits for a phone that dropped off."""
        said = False
        while self.adb("get-state").strip() != "device":
            if not said:
                print("adb lost the phone: plug it in again; the round goes on by itself", flush=True)
            said = True
            time.sleep(3)
        for port in PAGE.values():
            self.adb("reverse", f"tcp:{port}", f"tcp:{port}")
        self.shell(*self.stay_on, "7")
        if "mWakefulness=Awake" not in self.shell("dumpsys", "power"):
            self.shell("input", "keyevent", "KEYCODE_WAKEUP")

    def open(self, url):
        self.reach()
        self.start(url)

    def start(self, url):
        # The same tab each time, not a new one an open.
        self.shell("am", "start", "-a", "android.intent.action.VIEW", "-d", url, "-e", "com.android.browser.application_id", "wtpacs.round", self.chrome)

    def close(self):
        self.start("about:blank")
        time.sleep(1.5)
        self.shell("am", "force-stop", self.chrome)
        time.sleep(0.5)

    def state(self):
        """Numbers only: no network's name or address is kept."""
        wifi = self.shell("cmd", "wifi", "status")
        number = lambda pattern, text: (lambda m: float(m[1]) if m else None)(re.search(pattern, text))
        return {
            "batteryC": (number(r"temperature: (\d+)", self.shell("dumpsys", "battery")) or 0) / 10 or None,
            "thermal": number(r"Thermal Status: (\d+)", self.shell("dumpsys", "thermalservice")),
            "memAvailableMiB": round((number(r"MemAvailable:\s+(\d+)", self.shell("cat", "/proc/meminfo")) or 0) / 1024) or None,
            "rssiDbm": number(r"RSSI: (-?\d+)", wifi), "linkMbps": number(r"Link speed: (\d+)", wifi), "wifiMHz": number(r"Frequency: (\d+)", wifi),
        }

    def version(self):
        m = re.search(r"versionName=([\d.]+)", self.shell("dumpsys", "package", self.chrome))
        return m and m[1]

    def trust(self):
        """A WebSocket cannot pin the development certificate, so its warning page is answered once; Chrome remembers for the host. True once it was."""
        self.adb("forward", "tcp:9222", "localabstract:chrome_devtools_remote")
        self.open(f"https://{self.dial}:{QUIC['g8']}/")
        try:
            return proceed("http://127.0.0.1:9222", f"https://{self.dial}:{QUIC['g8']}/")
        finally:
            self.adb("forward", "--remove", "tcp:9222")

    def leave(self):
        self.shell(*self.stay_on, self.was if self.was.isdigit() else "0")
        self.shell("am", "force-stop", self.chrome)
        for port in PAGE.values():
            self.adb("reverse", "--remove", f"tcp:{port}")


class Desktop:
    """This host's Chrome, the sessions over loopback, on a profile of the round's own."""

    gap_s = 5

    def __init__(self, dial):
        self.dial = dial
        self.serial = None
        self.command = shlex.split(os.environ.get("CHROME", "flatpak run com.google.Chrome"))
        # The Flatpak's sandbox sees its own directory under ~/.var/app.
        self.profile = os.environ.get("PROFILE", str(Path.home() / ".var/app/com.google.Chrome/cache/wt-pacs-round"))
        self.pattern = f"--user-data-dir={self.profile}"
        self.spki = spki_hash((ROOT / "server/dev-cert/cert.pem").read_text())
        self.close()
        shutil.rmtree(self.profile, ignore_errors=True)
        Path(self.profile).mkdir(parents=True)

    def open(self, url):
        flags = ["--no-first-run", "--no-default-browser-check", "--password-store=basic", "--hide-crash-restore-bubble", "--start-maximized",
                 f"--ignore-certificate-errors-spki-list={self.spki}", *shlex.split(os.environ.get("CHROME_FLAGS", ""))]
        subprocess.Popen([*self.command, self.pattern, *flags, url], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

    def close(self):
        for sig, seconds in (("-TERM", 10), ("-KILL", 10)):
            subprocess.run(["pkill", sig, "-f", "--", self.pattern])
            for _ in range(seconds * 10):
                if subprocess.run(["pgrep", "-f", "--", self.pattern], capture_output=True).returncode:
                    return
                time.sleep(0.1)

    def state(self):
        free = re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())
        return {"memAvailableMiB": round(int(free[1]) / 1024), "load1": os.getloadavg()[0]}

    def version(self):
        return None

    def trust(self):
        return True

    def leave(self):
        self.close()
        shutil.rmtree(self.profile, ignore_errors=True)


def proceed(devtools, url, seconds=15):
    """Chrome's certificate warning at `url` answered as a reader's *Advanced → Proceed* does, over its DevTools port."""
    for _ in range(seconds):
        time.sleep(1)
        try:
            with urllib.request.urlopen(f"{devtools}/json/list", timeout=3) as r:
                tabs = [t for t in json.load(r) if t["type"] == "page" and t["url"].startswith(url)]
            for tab in tabs:
                asked = evaluate(tab["webSocketDebuggerUrl"], "typeof certificateErrorPageController === 'object' && (certificateErrorPageController.proceed(), true)")
                if asked:
                    time.sleep(2)
                    return True
        except (OSError, ValueError, KeyError):
            continue
    return False


def evaluate(ws_url, expression):
    """One Runtime.evaluate over a DevTools WebSocket; its value."""
    at = urlsplit(ws_url)
    with socket.create_connection((at.hostname, at.port), timeout=5) as s:
        key = base64.b64encode(os.urandom(16)).decode()
        s.sendall(f"GET {at.path} HTTP/1.1\r\nHost: {at.netloc}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
        stream = s.makefile("rb")
        while stream.readline() not in (b"\r\n", b""):
            pass
        body = json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": expression, "returnByValue": True}}).encode()
        mask = os.urandom(4)
        s.sendall(struct.pack("!BBH", 0x81, 0x80 | 126, len(body)) + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(body)))
        _, size = stream.read(2)
        size = {126: lambda: struct.unpack("!H", stream.read(2))[0], 127: lambda: struct.unpack("!Q", stream.read(8))[0]}.get(size, lambda: size)()
        return json.loads(stream.read(size))["result"]["result"].get("value")


def dev_server():
    spec = importlib.util.spec_from_file_location("dev_server", ROOT / "server/dev-server.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def page_host(name, series, dial, answers):
    """The viewer's page on `PAGE[name]` as server/dev-server.py serves it, plus the round's two POSTs, `(token, what, body)` to `answers`."""
    dev = dev_server()
    run = series["run"]
    view = VIEWS[name]
    cert = json.loads((ROOT / "client/dev-transport.json").read_text())["cert_sha256"]

    def transport(of):
        file = run / f"transport-{of}.json"
        file.write_text(json.dumps({"wt_url": f"https://{dial}:{QUIC[of]}/", "cert_sha256": cert}))
        return file

    class Handler(dev.Handler):
        metadata = series["dir"] / f"{view}.metadata.json"
        revalidate = True
        csp = dev.policy(dial)

        def do_POST(self):
            url = urlsplit(self.path)
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            self.send_response(204)
            self.end_headers()
            answers.put((parse_qs(url.query).get("round", [""])[0], url.path, json.loads(body)))

    Handler.transport = transport(name)
    if name != "exact":
        Handler.exact = {f"/series/{VIEWS['exact']}/metadata": series["dir"] / f"{VIEWS['exact']}.metadata.json",
                         f"/wt/{VIEWS['exact']}/dev-transport.json": transport("exact")}
    server = ThreadingHTTPServer(("127.0.0.1", PAGE[name]), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()


def start_server(name, series):
    """One series-server, up once it prints its transport line; killed with this process."""
    log = (series["run"] / f"server-{name}.log").open("w+")
    cert = ROOT / "server/dev-cert"
    proc = subprocess.Popen([ROOT / "target/release/series-server", "--port", str(QUIC[name]), "--websocket", "--series", series["dir"] / f"{VIEWS[name]}.sbnd",
                             "--cert-pem", cert / "cert.pem", "--key-pem", cert / "key.pem"], stdout=log, stderr=subprocess.STDOUT)
    for _ in range(100):
        time.sleep(0.1)
        if "transport=" in Path(log.name).read_text():
            return proc
        if proc.poll() is not None:
            break
    proc.kill()
    raise SystemExit(f"refused: series-server {name} did not start:\n{Path(log.name).read_text()[-2000:]}")


class Round:
    def __init__(self, device, out, answers, secrets):
        self.device, self.out, self.answers, self.secrets = device, out, answers, secrets
        self.file = out / "rows.jsonl"
        self.rows = [json.loads(line) for line in self.file.read_text().splitlines()] if self.file.exists() else []
        self.failed = 0

    def write(self, row):
        text = stripped(json.dumps(row), self.secrets)
        kept = json.loads(text, parse_float=lambda x: round(float(x), 2))
        self.rows.append(kept)
        with self.file.open("a") as f:
            f.write(json.dumps(kept, separators=(",", ":")) + "\n")

    def wait(self, token, path, seconds):
        end = time.monotonic() + seconds
        while (left := end - time.monotonic()) > 0:
            try:
                of, at, body = self.answers.get(timeout=left)
            except queue.Empty:
                break
            # A tab the browser restored posts an older token.
            if (of, at) == (token, path):
                return body
        return None

    def wipe(self, view):
        """The site's storage emptied in a browser of its own; what an open that did not finish left behind."""
        token = uuid.uuid4().hex
        self.device.open(f"http://127.0.0.1:{PAGE[view]}/lab/devices/wipe.html?round={token}")
        done = self.wait(token, "/round/wiped", 30)
        self.device.close()
        return bool(done and done["ok"])

    def open(self, load, **where):
        """One open in a fresh browser process, and its row; the site's storage emptied after it where `load` says so."""
        time.sleep(self.device.gap_s)
        token = uuid.uuid4().hex
        before = self.device.state()
        query = {"opts": "{}", "round": token, "steps": load["steps"], "wipe": int(load["wipe"]), **({"client": load["client"]} if load["client"] != "ts" else {})}
        t0 = time.monotonic()
        self.device.open(f"http://127.0.0.1:{PAGE[load['view']]}/?{urlencode(query)}")
        result = self.wait(token, "/round/result", OPEN_S) or {"ok": False, "failure": f"no result in {OPEN_S} s"}
        emptied = None
        if load["wipe"]:
            emptied = self.wait(token, "/round/wiped", 20)
        else:
            time.sleep(2)
        self.device.close()
        if load["wipe"] and not (emptied and emptied["ok"]) and not self.wipe(load["view"]):
            result = {**result, "ok": False, "failure": result.get("failure") or "the store was not emptied after this open"}
        self.write({"kind": "open", "at": time.time(), **where, "arm": load["arm"], "view": load["view"], "client": load["client"], "seconds": round(time.monotonic() - t0, 1), "device": before, **result})
        self.failed = 0 if result["ok"] else self.failed + 1
        return result

    def pair(self, cell, pair, opens):
        """Both opens, and once more if either failed; True once the pair is whole."""
        first = 1 + max([r["attempt"] for r in self.rows if r.get("kind") == "open" and (r["cell"], r["pair"]) == (cell, pair)], default=-1)
        for attempt in (first, first + 1):
            for place, load in enumerate(opens):
                r = self.open(load, cell=cell, pair=pair, attempt=attempt, place=place)
                print(f"  {cell} pair {pair + 1} {load['arm']}: " + (f"first picture {r['firstPictureMs']:.0f} ms, fill {r['fillMs']:.0f} ms" if r["ok"] else f"FAILED: {r['failure']}"), flush=True)
                if self.failed >= FAILED_IN_A_ROW:
                    raise SystemExit(f"stopped: {self.failed} opens in a row failed. Fix what they say and run the same command again: it goes on from here")
                if not r["ok"]:
                    self.wipe(load["view"])
                    break
            else:
                return True
        return False

    def warm_up(self):
        """One uncounted open of each arm's page, which also shows UDP and TCP reach the servers; False: no WebSocket."""
        for view in PAGE:
            if not self.wipe(view):
                raise SystemExit("stopped: the browser did not open the round's page, or did not empty its storage")
        websocket = True
        for load in WARM_UPS:
            trusted = load["client"] != "ws" or self.device.trust()
            r = self.open(load, cell="warm-up", pair=0, attempt=0, place=0)
            print(f"  warm-up {load['arm']}: " + ("ok" if r["ok"] else f"FAILED: {r['failure']}"), flush=True)
            if not r["ok"] and load["client"] == "ws":
                websocket = False
                print(f"  no WebSocket ({'the certificate was accepted' if trusted else 'the certificate warning was not answered'}): cell T is left out. To add it after the round: in the phone's "
                      f"Chrome open https://{self.device.dial}:{QUIC['g8']}/, Advanced, Proceed; then this command again", flush=True)
            elif not r["ok"]:
                raise SystemExit("stopped: the warm-up failed. On the phone this is most often the firewall: run the one root command printed above, then this again")
        return websocket


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("device", choices=["phone", "desktop"])
    p.add_argument("out", type=Path)
    p.add_argument("--series", type=Path, required=True, help="scripts/demo-series.sh's output")
    p.add_argument("--dial", default="127.0.0.1", help="the address the browser dials the servers at")
    p.add_argument("--pairs", type=int, default=PAIRS, help="of each cell")
    p.add_argument("--minutes", type=float, default=50, help="no pair starts after these")
    p.add_argument("--cells", default=",".join(CELLS))
    p.add_argument("--code", default="", help="what names the code measured, kept in the rows")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    todo = plan(args.cells.split(","), args.pairs)
    for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, lambda *_: sys.exit("stopped; the same command goes on from here"))
    series = {"dir": args.series.resolve(), "run": args.out}
    device = (Phone if args.device == "phone" else Desktop)(args.dial)
    servers = []
    try:
        answers = queue.Queue()
        for name in QUIC:
            servers.append(start_server(name, series))
            page_host(name, series, args.dial, answers)
        secrets = [(v, n) for v, n in ((device.serial, "PHONE"), (args.dial if args.dial != "127.0.0.1" else None, "LAPTOP"), (socket.gethostname(), "HOST"), (str(Path.home()), "HOME")) if v]
        round_ = Round(device, args.out, answers, secrets)
        left = [p for p in todo if not whole(round_.rows, p["cell"], p["pair"])]
        print(f"{args.device}: {len(left)} of {len(todo)} pairs to run", flush=True)
        if not left:
            return
        round_.write({"kind": "start", "at": time.time(), "device": args.device, "code": args.code, "chrome": device.version(), "pairs": args.pairs})
        websocket = round_.warm_up()
        t0 = time.monotonic()
        for done, pair in enumerate(left):
            if pair["cell"] == "T" and not websocket:
                continue
            took = time.monotonic() - t0
            if took > args.minutes * 60:
                print(f"{args.minutes:.0f} minutes are up with {len(left) - done} pairs not run. The same command again runs them", flush=True)
                break
            print(f"[{done}/{len(left)}] {took / 60:.0f} min" + (f", about {took / done * (len(left) - done) / 60:.0f} min left at this pace" if done else ""), flush=True)
            round_.pair(**pair)
        round_.write({"kind": "end", "at": time.time()})
        print(f"{args.device}: round done in {(time.monotonic() - t0) / 60:.0f} min", flush=True)
    finally:
        for s in servers:
            s.terminate()
        device.leave()


if __name__ == "__main__":
    main()
