"""The release's viewer in Safari and Chrome by their WebDriver, arms interleaved: the page's own check, then a reader's
steps, jump and return from another tab; with --after, each arm on the release and on its bitmap hand-off, the hand-off
stand-in and Chrome's paint cost beside them. docs/client/evidence/safari-draws-the-release.md §2, bitmap-hand-off.md §3"""
import argparse
import base64
import http.server
import json
import os
import random
import struct
import subprocess
import threading
import time
import urllib.error
import urllib.request
import zlib
from datetime import datetime, timezone
from pathlib import Path

DRIVERS = {"chrome": 4444, "safari": 4445}
PAGES = {"chrome-wt": "http://127.0.0.1:8765", "safari-wt": "http://127.0.0.1:8766", "safari-ws": "http://127.0.0.1:8767"}
# The hand-off's tree: the same pages, ten ports on (run.sh).
AFTER = {k: v[:-2] + str(int(v[-2:]) + 10) for k, v in PAGES.items()}
COLLECTOR = 8780
PROBE = "http://127.0.0.1:8768/probe.html"
PROBE_CANVASES = ("two-d", "gl", "worker-gl")
CLIENT = {"chrome-wt": "ts", "safari-wt": "ts", "safari-ws": "ws"}
ARMS = [f"{page}-{part}" for page in ("safari-wt", "safari-ws", "chrome-wt") for part in ("check", "reader")] + ["safari-probe", "chrome-probe"]
TREES = ("before", "after")
HANDOFF_ARMS = [f"{page}-{part}-{tree}" for page in ("safari-wt", "safari-ws", "chrome-wt") for part in ("check", "reader") for tree in TREES] + [
    f"{page}-{part}-{tree}" for page, part in (("safari-wt", "standin"), ("chrome-wt", "standin"), ("chrome-wt", "cost")) for tree in TREES]
STANDIN_STEPS = 7
STANDIN_STEP_MS = 500
STANDIN_WATCH_S = 30
COST_STEPS = 20
COST_STEP_S = 0.5
COST_CINE_S = 5
SHOWN_WAIT_S = 45
CHECK_WAIT_S = 180
STEP_EVERY_S = 2
AWAY_S = 10
DRAWN_SHARE = 0.05
DRAWN_LEVELS = 8

KEY = 'dispatchEvent(new KeyboardEvent("keydown", { key: arguments[0], bubbles: true, cancelable: true }));'
PAGE = """return { number: document.getElementById("number")?.textContent ?? null, status: document.getElementById("status")?.textContent ?? null,
  background: getComputedStyle(document.body).backgroundColor };"""


def capabilities(browser, spki):
    if browser == "safari":
        return {"browserName": "safari"}
    return {"browserName": "chrome", "goog:chromeOptions": {"args": [
        f"--ignore-certificate-errors-spki-list={spki}", "--no-first-run", "--no-default-browser-check"]}}


def driver_command(browser):
    if browser == "safari":
        return ["safaridriver", "-p", str(DRIVERS["safari"])]
    return [os.path.join(os.environ.get("CHROMEWEBDRIVER", ""), "chromedriver"), f"--port={DRIVERS['chrome']}"]


def call(browser, method, path, body=None):
    req = urllib.request.Request(f"http://127.0.0.1:{DRIVERS[browser]}{path}", method=method,
                                 data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            return json.load(r)["value"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path}: {e.code} {e.read().decode()[:400]}") from None


def png_pixels(data):
    """An 8-bit RGB or RGBA PNG as (width, height, channels, rows of bytes): what WebDriver screenshots are."""
    pos, chunks, head = 8, [], None
    while pos < len(data):
        n, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if kind == b"IHDR":
            head = struct.unpack(">IIBB", body[:10])
        elif kind == b"IDAT":
            chunks.append(body)
        pos += 12 + n
    w, h, depth, colour = head
    if depth != 8 or colour not in (2, 6):
        raise ValueError(f"PNG depth {depth} colour {colour}")
    ch = 4 if colour == 6 else 3
    raw, stride, rows, prev = zlib.decompress(b"".join(chunks)), w * ch, [], bytearray(w * ch)
    for y in range(h):
        f, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for x in range(stride):
            a = line[x - ch] if x >= ch else 0
            b, c = prev[x], prev[x - ch] if x >= ch else 0
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    return w, h, ch, rows


def drawn_share(png, background):
    """The share of the canvas's pixels more than DRAWN_LEVELS from the page's background in any channel."""
    w, h, ch, rows = png_pixels(png)
    bg = [int(v) for v in background[background.index("(") + 1:background.index(")")].split(",")[:3]]
    far = sum(1 for line in rows[::4] for x in range(0, w * ch, 4 * ch)
              if max(abs(line[x + k] - bg[k]) for k in range(3)) > DRAWN_LEVELS)
    return far / max(1, len(rows[::4]) * len(range(0, w * ch, 4 * ch)))


class Tab:
    def __init__(self, browser, spki):
        self.browser = browser
        v = call(browser, "POST", "/session", {"capabilities": {"alwaysMatch": capabilities(browser, spki)}})
        self.sid, self.version = v["sessionId"], v["capabilities"].get("browserVersion")

    def do(self, method, path, body=None):
        return call(self.browser, method, f"/session/{self.sid}{path}", body)

    def run(self, js, *args):
        return self.do("POST", "/execute/sync", {"script": js, "args": list(args)})

    def close(self):
        self.do("DELETE", "")


def check_part(tab, page, frames, base, extra=""):
    """The viewer's own check (lab/viewer/check-page.js), judged as client/viewer/check.mjs's judge reads its result."""
    tab.do("POST", "/url", {"url": f"{base}/?check=1{extra}"})
    deadline = time.monotonic() + CHECK_WAIT_S
    while (r := tab.run("return globalThis.__viewerResult ?? null")) is None:
        if time.monotonic() > deadline:
            return {"fails": [f"no result in {CHECK_WAIT_S} s"], "page": tab.run(PAGE)}
        time.sleep(0.5)
    if r.get("error"):
        return {"fails": [f"the page's check: {r['error']}"], "result": r}
    # The release at b0faea90a reports `fill`; claude/release-v0 holds the whole series and reports `n` alone (client/viewer/check.mjs).
    want = r["asked"] if r.get("preset") == "on-demand" else r.get("fill", r["n"])
    fails = []
    if r["received"] != want or r["errors"]:
        fails.append(f"received {r['received']} of {want}, errors {json.dumps(r['errors'])[:300]}")
    if r["exact"] != want:
        fails.append(f"exact {r['exact']}, not {r['inexact']}, unchecked {r['unchecked']} of {want}")
    for b in r.get("readbacks") or []:
        if b.get("error") or b.get("worst") != 0:
            fails.append(f"readback of frame {b.get('i')}: {b.get('error') or 'worst |d| %s' % b.get('worst')}")
    if not r.get("readbacks"):
        fails.append("no readback")
    if f"client {CLIENT[page]}" not in r["status"]:
        fails.append(f"status names another client: {r['status']}")
    keep = {k: r.get(k) for k in ("n", "preset", "fill", "asked", "received", "exact", "inexact", "unchecked", "errors", "renderer", "status", "readbacks", "routes", "firstShownMs", "shown", "page")}
    return {"fails": fails, "result": keep}


def canvas_drawn(tab, selector, background, path):
    el = tab.do("POST", "/element", {"using": "css selector", "value": selector})
    png = base64.b64decode(tab.do("GET", f"/element/{next(iter(el.values()))}/screenshot"))
    path.write_bytes(png)
    return round(drawn_share(png, background), 4)


def probe_part(tab, out, stem):
    """Whether this browser's WebDriver screenshot shows a canvas drawn by 2D, by WebGL2, and by WebGL2 in a worker."""
    tab.do("POST", "/url", {"url": PROBE})
    time.sleep(3)
    p = tab.run(PAGE)
    drawn = {c: canvas_drawn(tab, f"#{c}", p["background"], out / f"{stem}-{c}.png") for c in PROBE_CANVASES}
    title = tab.run("return document.title")
    fails = [f"{c} canvas {d:.1%} drawn" for c, d in drawn.items() if d < DRAWN_SHARE] + ([] if title == "drawn ok" else [f"worker: {title}"])
    return {"fails": fails, "drawn": drawn, "title": title}


def point(tab, name, frame, frames, out, stem, opened):
    """One reader's point: frame `frame` (1-based) shown, no lost context, the canvas drawn on the screen."""
    want = f"{frame} / {frames}"
    deadline = time.monotonic() + SHOWN_WAIT_S
    while (p := tab.run(PAGE))["number"] != want and time.monotonic() < deadline:
        time.sleep(0.2)
    row = {"point": name, "frame": frame, "shownMs": int(time.time() * 1000) - opened, **p}
    fails = []
    if p["number"] != want:
        fails.append(f"frame {frame} not shown in {SHOWN_WAIT_S} s: number {p['number']!r}")
    if "context was lost" in (p["status"] or ""):
        fails.append("context was lost")
    try:
        row["drawn"] = canvas_drawn(tab, "#view", p["background"], out / f"{stem}-{name}.png")
        if row["drawn"] < DRAWN_SHARE:
            fails.append(f"canvas {row['drawn']:.1%} drawn")
    except Exception as e:  # a screenshot that fails is a failed point, named
        fails.append(f"screenshot: {str(e)[:200]}")
    row["fails"] = fails
    return row


def reader_part(tab, page, frames, out, stem, base):
    """docs/client/evidence/safari-draws-the-release.md §2, the reader part's four points."""
    opened = int(time.time() * 1000)
    tab.do("POST", "/url", {"url": f"{base}/"})
    points = [point(tab, "first", 1, frames, out, stem, opened)]
    for k in (2, 3, 4):
        time.sleep(STEP_EVERY_S)
        tab.run(KEY, "ArrowRight")
        points.append(point(tab, f"step-{k}", k, frames, out, stem, opened))
    tab.run(KEY, "End")
    points.append(point(tab, "jump", frames, frames, out, stem, opened))
    mine = tab.do("GET", "/window")
    other = tab.do("POST", "/window/new", {"type": "tab"})["handle"]
    tab.do("POST", "/window", {"handle": other})
    tab.do("POST", "/url", {"url": "about:blank"})
    time.sleep(AWAY_S)
    tab.do("DELETE", "/window")
    tab.do("POST", "/window", {"handle": mine})
    tab.run(KEY, "Home")
    points.append(point(tab, "back-home", 1, frames, out, stem, opened))
    tab.run(KEY, "ArrowRight")
    points.append(point(tab, "back-step", 2, frames, out, stem, opened))
    return {"fails": [f"{p['point']}: {f}" for p in points for f in p["fails"]], "points": points}


def standin_part(tab, base):
    """lab/redial-after-drop/handoff.py's round on its `transferred` arm, the paint module served by this tree."""
    tab.do("POST", "/url", {"url": f"{base}/lab/redial-after-drop/handoff.html?arm=transferred"})
    deadline = time.monotonic() + 30
    while not tab.run("return !!globalThis.handoff?.events.some((e) => e.kind === 'ready')"):
        if time.monotonic() > deadline:
            return {"fails": ["the worker not ready in 30 s"]}
        time.sleep(0.1)
    tab.run("globalThis.paint(0)")
    time.sleep(1)
    t0 = int(time.time() * 1000)
    for i in range(1, STANDIN_STEPS + 1):
        tab.run("globalThis.paint(arguments[0])", i)
        time.sleep(STANDIN_STEP_MS / 1000)
    time.sleep(STANDIN_WATCH_S)
    closed = int(time.time() * 1000)
    page = tab.run("return globalThis.handoff")
    events = page["events"]
    painted = [next((e["at"] - t0 for e in events if e["kind"] == "painted" and e.get("i") == i and not e.get("error")), None) for i in range(STANDIN_STEPS + 1)]
    got = [t0] + sorted(b["got"] for b in page["beats"] if "call" not in b and b["got"] >= t0) + [closed]
    silence = max(b - x for x, b in zip(got, got[1:]))
    lost = [e["at"] - t0 for e in events if e["kind"] == "lost"]
    fails = ([f"{painted[1:].count(None)} of {STANDIN_STEPS} steps not painted"] if None in painted[1:] else []) + \
        ([f"the worker silent {silence / 1000:.2f} s"] if silence > 2000 else []) + (["context was lost"] if lost else [])
    return {"fails": fails, "painted": painted, "silenceMs": silence, "lostMs": lost, "errors": [e["error"] for e in events if e.get("error")]}


class Collector(http.server.BaseHTTPRequestHandler):
    """The page's `?post` reports (lab/viewer/levers.js), kept by path."""
    got = {}

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        Collector.got[self.path.strip("/")] = json.loads(body) if body else True
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

    def log_message(self, *_):
        pass


def posted(tab, url, wait_s):
    Collector.got.clear()
    tab.do("POST", "/url", {"url": url})
    deadline = time.monotonic() + wait_s
    while "result" not in Collector.got and time.monotonic() < deadline:
        time.sleep(0.2)
    return Collector.got.get("result")


def cost_part(tab, base):
    """Chrome's paint a frame, at the window's largest canvas: steps on demand, each its decode-to-drawn; then a cine's paints."""
    tab.do("POST", "/window/maximize", {})
    post = f"&post=http://127.0.0.1:{COLLECTOR}/"
    size = tab.do("GET", "/window/rect")
    steps = posted(tab, f"{base}/?preset=on-demand&after={COST_STEPS}{post}", 120)
    cine = posted(tab, f"{base}/?cine={COST_CINE_S}{post}", 120)
    fails = [f"{name}: {'no result' if r is None else r.get('error')}" for name, r in (("steps", steps), ("cine", cine)) if r is None or r.get("error")]
    canvas = tab.run("const c = document.getElementById('view'); return [c.width, c.height, devicePixelRatio];")
    return {"fails": fails, "window": size, "canvas": canvas,
            "steps": [s["screen"] for s in (steps or {}).get("after", [])],
            "cine": [round(d["end"] - d["start"], 3) for d in ((cine or {}).get("cine") or {}).get("draws", [])]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--spki", default="", help="the leaf's SPKI SHA-256, base64, for Chrome's QUIC")
    p.add_argument("--frames", type=int, default=80)
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--seed", type=int, default=1224)
    p.add_argument("--arms", default=None)
    p.add_argument("--after", action="store_true", help="each arm on the release and on its hand-off: run.sh's AFTER")
    a = p.parse_args()
    a.arms = a.arms or ",".join(HANDOFF_ARMS if a.after else ARMS)
    if a.after:
        threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", COLLECTOR), Collector).serve_forever, daemon=True).start()
    order = [(arm, r) for r in range(a.rounds) for arm in a.arms.split(",")]
    random.Random(a.seed).shuffle(order)
    drivers = [subprocess.Popen(driver_command(b)) for b in DRIVERS]
    try:
        time.sleep(3)
        with (a.out / "rows.jsonl").open("a") as rows:
            for k, (arm, r) in enumerate(order):
                tree = arm.rsplit("-", 1)[1] if arm.endswith(TREES) else "before"
                bare = arm.removesuffix(f"-{tree}")
                page, part = bare.rsplit("-", 1) if bare.count("-") == 2 else (bare, "probe")
                base = (AFTER if tree == "after" else PAGES).get(page)
                row = {"order": k, "round": r, "arm": arm}
                try:
                    tab = Tab(page.split("-")[0], a.spki)
                    row["version"] = tab.version
                    try:
                        stem = a.out / f"round-{k}-{arm}"
                        row.update(check_part(tab, page, a.frames, base) if part == "check" else probe_part(tab, a.out, stem.name) if part == "probe"
                                   else standin_part(tab, base) if part == "standin" else cost_part(tab, base) if part == "cost"
                                   else reader_part(tab, page, a.frames, a.out, stem.name, base))
                    finally:
                        tab.close()
                except Exception as e:  # a driver failure is a row too, never a lost round
                    row.setdefault("fails", []).append(f"driver: {str(e)[:300]}")
                row["pass"] = not row.get("fails")
                rows.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **row}) + "\n")
                rows.flush()
                print(f"round {k}: {arm} {'pass' if row['pass'] else 'FAIL ' + '; '.join(row['fails'])[:400]}", flush=True)
    finally:
        for d in drivers:
            d.terminate()


if __name__ == "__main__":
    main()
