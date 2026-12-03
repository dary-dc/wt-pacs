#!/usr/bin/env python3
"""The release round: the cells' opens on a phone over `adb`, or on this host's Chrome; one JSON row an open in OUT/rows.jsonl.

usage: release_round.py phone|desktop OUT --series DIR [--dial ADDR] [--pairs N] [--cells K,G,…]
       release_round.py mobile OUT --dial HOST [--gb GB] [--pairs N] [--cells D,T,J]
       release_round.py feel OUT --series DIR --dial ADDR [--pairs N]     the three views on the phone over Wi-Fi
Run again on the same OUT, it takes only the pairs not yet whole. docs/phone-rows/round-3-release.md, round-3-mobile.md
"""

import argparse
import base64
import hashlib
import importlib.util
import json
import os
import random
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
VIEWS = {"g8": "dbts_b1-q8-g8", "g1": "dbts_b1-q8-g1", "exact": "dbts_b1", "q24": "dbts_b1-q24-g16"}
QUIC = {"g8": 4433, "exact": 4434, "g1": 4435, "q24": 4436}
PAGE = {"g8": 8765, "exact": 8766, "g1": 8767, "q24": 8768}
OPEN_S = 240
# An even number of pairs balances the ABBA order.
PAIRS = 12
# Opens failed in a row after which the round stops: the link, the browser or a server is gone.
FAILED_IN_A_ROW = 4


def opened(arm, view, steps, client="ts", wipe=True, **query):
    return {"arm": arm, "view": view, "steps": steps, "client": client, "wipe": wipe, **query}


# Each cell's two arms. K's reopen needs its first open's store, so its order is fixed; the others alternate ABBA.
CELLS = {
    "K": [opened("first", "g8", "store", wipe=False), opened("reopen", "g8", "f200,b200,f40,b40,l5")],
    "G-jump": [opened("g8", "g8", "j45,j20,j49"), opened("g1", "g1", "j45,j20,j49")],
    "G-scroll": [opened("g8", "g8", "f200,b40,f40"), opened("g1", "g1", "f200,b40,f40")],
    "T": [opened("webtransport", "g8", "f40,b40"), opened("websocket", "g8", "f40,b40", client="ws")],
    "E": [opened("view", "g8", "f200,b40"), opened("exact", "exact", "f200,b40")],
}
# The mobile round's, against one host's series by `?delivery=`; a pass at 106 ms a step is a reader's 9.4 slices a second.
MOBILE = {
    "D": [opened("view", "g8", "f106", delivery="view"), opened("exact", "g8", "f106", delivery="exact"), opened("level", "g8", "f106", delivery="level")],
    "T": [opened("webtransport", "g8", "f106", delivery="view"), opened("websocket", "g8", "f106", client="ws", delivery="view")],
    "J": [opened("filled", "g8", "p0", delivery="view"), opened("filling", "g8", "", during="p0", delivery="view")],
}
# Which view feels fastest: a reader's moves from the first picture on, while the series still arrives. docs/phone-rows/view-feel.md
READ = "j45,j20,f106,b40"
FEEL = {"F": [opened(v, v, "whole", during=READ) for v in ("g1", "g8", "q24")]}
# The cloud's cell: the three views with today's window and with ?window=v0, and g8 twice for the spread.
CLOUD = {"C": [*FEEL["F"], *(opened(f"{v}-v0", v, "whole", during=READ, window="v0") for v in ("g1", "g8", "q24")), opened("g8-again", "g8", "whole", during=READ)]}
FEEL_PAIRS = 12
FIXED = {"K"}
# dbts_b1's bytes on the wire a fill, MB, from link-profiles.md §5's B, v and ℓ (claude/link-profiles-map): a level fill ends exact.
FILL_MB = {"view": 23.2, "exact": 107.4, "level": 107.4}
EXACT_FRAME_MB = 2.1
WARM_UPS = [opened("g8", "g8", "j20"), opened("websocket", "g8", "j20", client="ws"), opened("g1", "g1", "j20"), opened("exact", "exact", "j20")]
# A view's open each way, the cheapest that shows UDP and TCP reach the host: about 46 MB.
MOBILE_WARM_UPS = [opened("view", "g8", "j20", delivery="view"), opened("websocket", "g8", "j20", client="ws", delivery="view")]
# Six pairs is two blocks of D's three arms, three of T's and J's two.
MOBILE_PAIRS = 6


def plan(cells, pairs, seed=None, table=CELLS):
    """The round's pairs in priority order, cell by cell, each `{cell, pair, opens}`; `pairs` a number, or one a cell.

    Each block of as many pairs as arms puts each arm first once: in turn, or in an order `seed` shuffles a block."""
    for cell in cells:
        if cell not in table:
            raise SystemExit(f"refused: no cell {cell} ({', '.join(table)})")
    out = []
    for c in cells:
        arms = table[c]
        for p in range(pairs[c] if isinstance(pairs, dict) else pairs):
            turns = list(range(len(arms)))
            if seed is not None:
                random.Random(f"{seed}:{c}:{p // len(arms)}").shuffle(turns)
            k = 0 if c in FIXED else turns[p % len(arms)]
            out.append({"cell": c, "pair": p, "opens": arms[k:] + arms[:k]})
    return out


def open_mb(load):
    return FILL_MB[load.get("delivery", "view")] + EXACT_FRAME_MB * any(s.startswith("p") for s in (load["steps"], load.get("during", "")))


def pair_mb(cell):
    return sum(open_mb(load) for load in MOBILE[cell])


def allot(cells, pairs, gb, reserved_mb=0):
    """Pairs a cell within `gb` of data less `reserved_mb`, in priority order, each a whole number of blocks: fewer pairs, never smaller cells."""
    left, out = gb * 1000 - reserved_mb, {}
    for c in cells:
        n = min(pairs, int(left / pair_mb(c) + 1e-6))
        out[c] = n - n % len(MOBILE[c])
        left -= out[c] * pair_mb(c)
    return out


def spent_mb(rows):
    """The data the round's opens took: each open's own count, or its estimate where it failed before counting."""
    opens = [r for r in rows if r.get("kind") == "open"]
    return sum((r.get("endWireBytes") or r.get("wireBytes") or 0) / 1e6 or FILL_MB.get(r.get("delivery") or "view", 0) for r in opens)


def goodput(result):
    """Mbit/s an open's session carried until its fill: its own bytes over its own times; None without them."""
    if not result.get("ok") or not result.get("wireBytes") or result["fillMs"] <= result["connectAtMs"]:
        return None
    return round(result["wireBytes"] * 8 / (result["fillMs"] - result["connectAtMs"]) / 1000, 1)


def whole(rows, cell, pair, table=CELLS):
    """The last attempt at this pair in which both opens passed, or None."""
    attempts = {}
    for r in rows:
        if r.get("kind") == "open" and (r["cell"], r["pair"]) == (cell, pair) and r.get("ok"):
            attempts.setdefault(r["attempt"], {})[r["arm"]] = r
    both = [a for _, a in sorted(attempts.items()) if len(a) == len(table[cell])]
    return both[-1] if both else None


PRIVATE = re.compile(r"\b(?:10\.\d+|192\.168|172\.(?:1[6-9]|2\d|3[01])|169\.254|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d+\.\d+\b")
MAC = re.compile(r"\b(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}\b")


def server_secrets(host, resolve=socket.gethostbyname_ex):
    """The host the sessions dial and its addresses, as a row names them instead."""
    try:
        addresses = resolve(host)[2]
    except OSError:
        addresses = []
    return [(host, "SERVER"), *((a, "SERVER_ADDRESS") for a in addresses)]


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
        return {
            "batteryC": (number(r"temperature: (\d+)", self.shell("dumpsys", "battery")) or 0) / 10 or None,
            "thermal": number(r"Thermal Status: (\d+)", self.shell("dumpsys", "thermalservice")),
            "memAvailableMiB": round((number(r"MemAvailable:\s+(\d+)", self.shell("cat", "/proc/meminfo")) or 0) / 1024) or None,
            **self.link(),
        }

    def link(self):
        wifi = self.shell("cmd", "wifi", "status")
        return {"rssiDbm": number(r"RSSI: (-?\d+)", wifi), "linkMbps": number(r"Link speed: (\d+)", wifi), "wifiMHz": number(r"Frequency: (\d+)", wifi)}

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


def number(pattern, text):
    m = re.search(pattern, text)
    return float(m[1]) if m else None


# Android's "no value" for a signal field.
UNAVAILABLE = 2147483647


def network(registry):
    """The data SIM's radio technology and signal from `dumpsys telephony.registry`; no operator, cell or place is read."""
    phone = next((p for p in registry.split("Phone Id=") if "mDataRegState=0(" in p), "")
    signal = lambda pattern: (lambda v: None if v is None or abs(v) == UNAVAILABLE else int(v))(number(pattern, phone))
    return {
        "technology": (lambda m: m[1] if m else None)(re.search(r"getRilDataRadioTechnology=\d+\((\w+)\)", phone)),
        "nrState": (lambda m: m[1] if m else None)(re.search(r"nrState=(\w+)", phone)),
        "lteRsrpDbm": signal(r"CellSignalStrengthLte: rssi=\S+ rsrp=(-?\d+)"),
        "nrSsRsrpDbm": signal(r"ssRsrp = (-?\d+)"),
    }


class Mobile(Phone):
    """The phone on its mobile network, its sessions to a server on the internet with a certificate it trusts; its pages still over `adb reverse`."""

    def __init__(self, dial):
        super().__init__(dial)
        if self.on_wifi():
            raise SystemExit("refused: the phone's Wi-Fi is on. Turn it off, so the sessions go over the mobile network, and run this again")

    def on_wifi(self):
        return "Wifi is enabled" in self.shell("cmd", "wifi", "status")

    def link(self):
        if self.on_wifi():
            raise SystemExit("stopped: the phone's Wi-Fi came on. Turn it off and run the same command again: it goes on from here")
        return network(self.shell("dumpsys", "telephony.registry"))

    def trust(self):
        return True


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


def evaluate(ws_url, expression, **params):
    """One Runtime.evaluate over a DevTools WebSocket; its value."""
    return devtools(ws_url, "Runtime.evaluate", {"expression": expression, "returnByValue": True, **params})["result"].get("value")


def devtools(ws_url, method, params):
    """One call over a DevTools WebSocket; its result."""
    at = urlsplit(ws_url)
    with socket.create_connection((at.hostname, at.port), timeout=5) as s:
        key = base64.b64encode(os.urandom(16)).decode()
        s.sendall(f"GET {at.path} HTTP/1.1\r\nHost: {at.netloc}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
        stream = s.makefile("rb")
        while stream.readline() not in (b"\r\n", b""):
            pass
        body = json.dumps({"id": 1, "method": method, "params": params}).encode()
        mask = os.urandom(4)
        s.sendall(struct.pack("!BBH", 0x81, 0x80 | 126, len(body)) + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(body)))
        _, size = stream.read(2)
        size = {126: lambda: struct.unpack("!H", stream.read(2))[0], 127: lambda: struct.unpack("!Q", stream.read(8))[0]}.get(size, lambda: size)()
        return json.loads(stream.read(size))["result"]


def dev_server():
    spec = importlib.util.spec_from_file_location("dev_server", ROOT / "server/dev-server.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def answering(dev, answers):
    """server/dev-server.py's handler, plus the round's two POSTs, `(token, what, body)` to `answers`."""

    class Handler(dev.Handler):
        revalidate = True

        def do_POST(self):
            url = urlsplit(self.path)
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            self.send_response(204)
            self.end_headers()
            answers.put((parse_qs(url.query).get("round", [""])[0], url.path, json.loads(body)))

    return Handler


def serve(handler, port):
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()


def mirrored(source, view, run):
    """`view`, its exact and its level series' metadata and transport files from `source`, the host's page, laid out as --series-dir serves them."""
    root = run / "series"

    def fetch(path):
        with urllib.request.urlopen(f"{source}{path}", timeout=30) as r:
            return r.read()

    ids = [view]
    for id in ids:
        (root / id).mkdir(parents=True, exist_ok=True)
        metadata = fetch(f"/series/{id}/metadata")
        (root / id / "metadata.json").write_bytes(metadata)
        (root / id / "dev-transport.json").write_bytes(fetch(f"/wt/{id}/dev-transport.json"))
        if id == view:
            exact = json.loads(metadata).get("exactSeries") or sys.exit(f"refused: {view} names no exactSeries")
            ids += [exact, f"{exact}-level"]
    return root


def mobile_page(source, view, host, run, answers):
    """The viewer's page on `PAGE['g8']`, each series as `source` serves it, the sessions dialling `host`."""
    dev = dev_server()
    Handler = answering(dev, answers)
    Handler.series_dir = mirrored(source, view, run)
    Handler.csp = dev.policy(host)
    serve(Handler, PAGE["g8"])


def page_host(name, series, dial, answers, through=0):
    """The viewer's page on `PAGE[name]` as server/dev-server.py serves it, plus the round's two POSTs."""
    dev = dev_server()
    run = series["run"]
    view = VIEWS[name]
    cert = json.loads((ROOT / "client/dev-transport.json").read_text())["cert_sha256"]

    def transport(of):
        file = run / f"transport-{of}.json"
        file.write_text(json.dumps({"wt_url": f"https://{dial}:{QUIC[of] + through}/", "cert_sha256": cert}))
        return file

    Handler = answering(dev, answers)
    Handler.metadata = series["dir"] / f"{view}.metadata.json"
    Handler.csp = dev.policy(dial)
    Handler.transport = transport(name)
    if name != "exact":
        Handler.exact = {f"/series/{VIEWS['exact']}/metadata": series["dir"] / f"{VIEWS['exact']}.metadata.json",
                         f"/wt/{VIEWS['exact']}/dev-transport.json": transport("exact")}
    serve(Handler, PAGE[name])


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
    def __init__(self, device, out, answers, secrets, series=None, opts=None):
        self.device, self.out, self.answers, self.secrets, self.series, self.opts = device, out, answers, secrets, series, opts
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
        query = {"opts": "{}", "round": token, "steps": load["steps"], "wipe": int(load["wipe"]), **({"client": load["client"]} if load["client"] != "ts" else {}),
                 **({"series": self.series} if self.series else {}), **{k: load[k] for k in ("delivery", "during", "window") if k in load}}
        if self.opts:
            query["opts"] = json.dumps(self.opts)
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
        self.write({"kind": "open", "at": time.time(), **where, "arm": load["arm"], "view": load["view"], "client": load["client"], "delivery": load.get("delivery"),
                    "seconds": round(time.monotonic() - t0, 1), "device": before, "deviceAfter": self.device.state(), "goodputMbps": goodput(result), **result})
        self.failed = 0 if result["ok"] else self.failed + 1
        return result

    def pair(self, cell, pair, opens):
        """Both opens, and once more if either failed; True once the pair is whole."""
        first = 1 + max([r["attempt"] for r in self.rows if r.get("kind") == "open" and (r["cell"], r["pair"]) == (cell, pair)], default=-1)
        for attempt in (first, first + 1):
            for place, load in enumerate(opens):
                r = self.open(load, cell=cell, pair=pair, attempt=attempt, place=place)
                print(f"  {cell} pair {pair + 1} {load['arm']}: " + (f"first picture {r['firstPictureMs']:.0f} ms, fill {r['fillMs']:.0f} ms, goodput {goodput(r)} Mbit/s" if r["ok"] else f"FAILED: {r['failure']}"), flush=True)
                if self.failed >= FAILED_IN_A_ROW:
                    raise SystemExit(f"stopped: {self.failed} opens in a row failed. Fix what they say and run the same command again: it goes on from here")
                if not r["ok"]:
                    self.wipe(load["view"])
                    break
            else:
                return True
        return False

    def warm_up(self, loads):
        """One uncounted open of each arm's page, which also shows UDP and TCP reach the servers; False: no WebSocket."""
        for view in {load["view"] for load in loads}:
            if not self.wipe(view):
                raise SystemExit("stopped: the browser did not open the round's page, or did not empty its storage")
        websocket = True
        for load in loads:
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
    p.add_argument("device", choices=["phone", "desktop", "mobile", "feel", "cloud"])
    p.add_argument("out", type=Path)
    p.add_argument("--series", type=Path, help="scripts/demo-series.sh's output; mobile: none, the host serves them")
    p.add_argument("--dial", default="127.0.0.1", help="the address the browser dials the servers at; mobile: the host's name")
    p.add_argument("--source", help="mobile: where the host's page is, default https://DIAL")
    p.add_argument("--view", default="dbts_b1-q8-g8", help="mobile: the host's view of the series, which names its exact series")
    p.add_argument("--gb", type=float, default=2, help="mobile: the data the round may spend, in GB")
    p.add_argument("--pairs", type=int, help=f"of each cell (default {PAIRS}; mobile {MOBILE_PAIRS})")
    p.add_argument("--minutes", type=float, help="no pair starts after these (default 50; feel 25)")
    p.add_argument("--cells", help="default every cell of the device's round, in priority order")
    p.add_argument("--code", default="", help="what names the code measured, kept in the rows")
    p.add_argument("--through", type=int, default=0, help="the sessions dial each server's port plus this, where a relay listens")
    p.add_argument("--opts", type=json.loads, help="the viewer's lab options for every open, JSON")
    args = p.parse_args()
    mobile = args.device == "mobile"
    table = {"mobile": MOBILE, "feel": FEEL, "cloud": CLOUD}.get(args.device, CELLS)
    cells = (args.cells or ",".join(table)).split(",")
    pairs = args.pairs or {"mobile": MOBILE_PAIRS, "feel": FEEL_PAIRS}.get(args.device, PAIRS)
    args.minutes = args.minutes or (25 if args.device == "feel" else 50)
    if not mobile and not args.series:
        p.error("--series is needed for a phone or a desktop on this host's servers")
    args.out.mkdir(parents=True, exist_ok=True)
    seed_file = args.out / "seed"
    if mobile and not seed_file.exists():
        seed_file.write_text(uuid.uuid4().hex)
    seed = seed_file.read_text() if mobile else None
    if mobile:
        warm_mb = sum(open_mb(load) for load in MOBILE_WARM_UPS)
        print(f"the warm-up: about {warm_mb:.0f} MB each time the round starts")
        for cell, n in (pairs := allot(cells, pairs, args.gb, warm_mb)).items():
            print(f"{cell}: {n} pairs, about {n * pair_mb(cell):.0f} MB ({pair_mb(cell):.0f} MB a pair, estimated from dbts_b1's sizes)")
        print(f"in all about {sum(n * pair_mb(c) for c, n in pairs.items()) / 1000:.2f} GB of at most {args.gb} GB; --gb changes it", flush=True)
    todo = plan(cells, pairs, seed, table)
    for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, lambda *_: sys.exit("stopped; the same command goes on from here"))
    device = {"phone": Phone, "desktop": Desktop, "mobile": Mobile, "feel": Phone, "cloud": Desktop}[args.device](args.dial)
    servers = []
    try:
        answers = queue.Queue()
        if mobile:
            mobile_page(args.source or f"https://{args.dial}", args.view, args.dial, args.out, answers)
        else:
            series = {"dir": args.series.resolve(), "run": args.out}
            for name in {"exact", *(load["view"] for c in cells for load in table[c])}:
                servers.append(start_server(name, series))
                page_host(name, series, args.dial, answers, args.through)
        dialled = server_secrets(args.dial) if mobile else [(args.dial, "LAPTOP")] if args.dial != "127.0.0.1" else []
        secrets = [(v, n) for v, n in ((device.serial, "PHONE"), *dialled, (socket.gethostname(), "HOST"), (str(Path.home()), "HOME")) if v and v != "127.0.0.1"]
        round_ = Round(device, args.out, answers, secrets, args.view if mobile else None, args.opts)
        left = [p for p in todo if not whole(round_.rows, p["cell"], p["pair"], table)]
        print(f"{args.device}: {len(left)} of {len(todo)} pairs to run", flush=True)
        if not left:
            return
        round_.write({"kind": "start", "at": time.time(), "device": args.device, "code": args.code, "chrome": device.version(), "pairs": pairs, "seed": seed, "gb": args.gb if mobile else None})
        websocket = round_.warm_up(MOBILE_WARM_UPS if mobile else [opened(v, v, "j20") for v in VIEWS] if table is not CELLS else WARM_UPS)
        t0 = time.monotonic()
        for done, pair in enumerate(left):
            if pair["cell"] == "T" and not websocket:
                continue
            if mobile and spent_mb(round_.rows) + pair_mb(pair["cell"]) > args.gb * 1000:
                print(f"the data is spent: {spent_mb(round_.rows):.0f} MB of {args.gb * 1000:.0f}; --gb raises it, the same command goes on", flush=True)
                break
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
