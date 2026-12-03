#!/usr/bin/env python3
"""The finger check: real touches sent to the viewer, then the owner's hand, each gesture recorded and judged.

usage: finger.py phone|dry OUT --series DIR [--id ID] [--dial ADDR] [--no-hand]
lab/devices/README.md §The finger check
"""

import argparse
import base64
import hashlib
import json
import os
import queue
import socket
import statistics
import struct
import time
import urllib.request
import uuid
from pathlib import Path
from urllib.parse import urlsplit

import release_round as kit
import tour

ROOT = kit.ROOT
PAGE = kit.PAGE["g8"]
DEVTOOLS = "http://127.0.0.1:9222"
# client/viewer/touch.js SLICE_PX: CSS px of a finger's travel a slice.
SLICE_PX = 8
SETTLE_S = 0.5
SETTLE_CAP_S = 15


class Tab:
    """One DevTools connection to the viewer's tab, kept open: a touch sent is one message, not one connection."""

    def __init__(self, ws_url):
        at = urlsplit(ws_url)
        self.sock = socket.create_connection((at.hostname, at.port), timeout=60)
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall(f"GET {at.path} HTTP/1.1\r\nHost: {at.netloc}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                          f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
        self.stream = self.sock.makefile("rb")
        while self.stream.readline() not in (b"\r\n", b""):
            pass
        self.id = 0

    def call(self, method, params=None):
        self.id += 1
        body = json.dumps({"id": self.id, "method": method, "params": params or {}}).encode()
        mask = os.urandom(4)
        head = struct.pack("!BB", 0x81, 0x80 | len(body)) if len(body) < 126 else struct.pack("!BBH", 0x81, 0x80 | 126, len(body))
        self.sock.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(body)))
        while True:
            reply = json.loads(self.frame())
            if reply.get("id") == self.id:
                if "error" in reply:
                    raise RuntimeError(f"{method}: {reply['error'].get('message')}")
                return reply["result"]

    def frame(self):
        data = b""
        while True:
            first, size = self.stream.read(2)
            size = {126: lambda: struct.unpack("!H", self.stream.read(2))[0], 127: lambda: struct.unpack("!Q", self.stream.read(8))[0]}.get(size, lambda: size)()
            data += self.stream.read(size)
            if first & 0x80:
                return data

    def js(self, expression):
        r = self.call("Runtime.evaluate", {"expression": expression, "returnByValue": True, "awaitPromise": True})
        if "exceptionDetails" in r:
            raise RuntimeError(f"{expression}: {r['exceptionDetails'].get('text')}")
        return r["result"].get("value")

    def touch(self, kind, points):
        self.call("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": x, "y": y, "id": k} for k, (x, y) in points]})

    def picture(self, view):
        clip = {"x": view["x"] - 100, "y": view["y"] - 100, "width": 200, "height": 200, "scale": 1}
        return hashlib.sha256(base64.b64decode(self.call("Page.captureScreenshot", {"format": "png", "clip": clip})["data"])).hexdigest()[:16]


def reach(start, n, ys):
    """touch.js's rule, written here as the expectation: the slice one finger's moves `ys` (CSS px, from its landing) reach from `start`."""
    target, carry, last = start, 0.0, ys[0]
    for y in ys[1:]:
        total = carry + (y - last)
        by = int(total / SLICE_PX)
        carry = total - by * SLICE_PX
        target = min(n - 1, max(0, target + by))
        if (target == n - 1 and carry > 0) or (target == 0 and carry < 0):
            carry = 0.0
        last = y
    return target


def judge(kept, start, expect):
    """One gesture's record from what the page and the view worker kept; `expect` holds the slice the hand should end on, where it is known."""
    asks = [i for i, _, _ in kept["shows"]]
    painted = [i for i, _, _, _ in kept["paints"]]
    path = [start] + asks
    passed = [(a, b) for a, b in zip(path, path[1:]) if abs(b - a) > 1]
    waits = []
    for i, at, _ in kept["shows"]:
        drawn = next((d for j, d, _, _ in kept["paints"] if j == i and d >= at), None)
        if drawn is not None:
            waits.append(drawn - at)
    unlike = [r for r in kept["refreshes"] if r[1] is not None and r[2] is not None and r[1] != r[2]]
    end = kept["state"]
    record = {
        "asked": asks, "painted": painted, "passedByGesture": passed,
        "askedNeverPainted": sorted(set(asks) - set(painted)),
        "waitMs": {"median": round(statistics.median(waits)) if waits else None, "longest": round(max(waits)) if waits else None, "of": len(waits)},
        "lineNotPaintedRefreshes": [len(unlike), len(kept["refreshes"])],
        "atRest": {"line": end["said"], "painted": end["shown"], "asked": end["current"]},
        "expected": expect.get("slice"), "errors": kept["errors"],
    }
    wrong = []
    if passed:
        wrong.append(f"the gesture itself passed over a slice: {passed[:3]}")
    if end["said"] != end["shown"]:
        wrong.append(f"at rest the line says slice {end['said'] + 1 if end['said'] is not None else None}, slice {end['shown'] + 1 if end['shown'] is not None else None} is painted")
    if end["shown"] != end["current"]:
        wrong.append(f"at rest slice {end['current'] + 1} is asked and {end['shown'] + 1 if end['shown'] is not None else None} painted")
    if "slice" in expect and end["shown"] != expect["slice"]:
        wrong.append(f"the hand reached slice {expect['slice'] + 1}, slice {end['shown'] + 1 if end['shown'] is not None else None} is shown")
    if kept["errors"]:
        wrong.append(f"page errors: {kept['errors'][:2]}")
    wrong += expect.get("wrong", [])
    record["verdict"] = "not run" if "skip" in expect else "not as designed" if wrong else "as designed"
    wrong += [expect["skip"]] if "skip" in expect else []
    record["why"] = wrong
    return record


class Check:
    def __init__(self, tab, out):
        self.tab, self.out, self.rows = tab, out, []

    def state(self):
        return self.tab.js("finger.state()")

    def settle(self):
        """Until the slice painted is the one asked and nothing moved for SETTLE_S: the screen has caught up with the hand."""
        last, since, cap = None, time.monotonic(), time.monotonic() + SETTLE_CAP_S
        while time.monotonic() < cap:
            s = self.state()
            now = (s["current"], s["shown"], s["said"])
            if now != last:
                last, since = now, time.monotonic()
            elif s["shown"] == s["current"] and time.monotonic() - since >= SETTLE_S:
                return s
            time.sleep(0.05)
        return self.state()

    def drag(self, x, ys, every_s, lift=True, points=None):
        """One finger landing at ys[0] and moving through ys, a move every `every_s`; its touches with their times, ms from the landing."""
        t0 = time.monotonic()
        sent = []
        for k, y in enumerate(ys):
            kind = "touchStart" if k == 0 else "touchMove"
            self.tab.touch(kind, [(0, (x, y))])
            sent.append([kind, round((time.monotonic() - t0) * 1000), [x, y]])
            time.sleep(every_s)
        if lift:
            self.tab.touch("touchEnd", [])
            sent.append(["touchEnd", round((time.monotonic() - t0) * 1000), []])
        return sent

    def tap(self, box):
        self.tab.touch("touchStart", [(0, (box["x"], box["y"]))])
        self.tab.touch("touchEnd", [])

    def gesture(self, name, words, expected, act):
        """`act(start)` makes the gesture and returns (touches, expect); the record and its line kept."""
        self.tab.js("finger.read()")
        before = self.state()
        mem0 = memory(self.tab)
        touches, expect = act(before)
        self.settle()
        kept = self.tab.js("finger.read()")
        kept["state"] = self.state()
        row = {"gesture": name, "expected": expected, "touches": touches, "start": before["current"],
               **judge(kept, before["current"], expect), "jsHeapMiB": [mem0, memory(self.tab)]}
        self.rows.append(row)
        with (self.out / "rows.jsonl").open("a") as f:
            f.write(kit.stripped(json.dumps(row), []) + "\n")
        say = f"{row['verdict']}" + (f": {'; '.join(row['why'])}" if row["why"] else "")
        print(f"  {name}: {words} -> {say}. Waits {row['waitMs']['median']} ms median, {row['waitMs']['longest']} ms longest.", flush=True)
        return row


def memory(tab):
    """The page's JavaScript heap, MiB: not the whole renderer's memory, which the phone's own report gives (Phone.state)."""
    m = {x["name"]: x["value"] for x in tab.call("Performance.getMetrics")["metrics"]}
    return round(m.get("JSHeapUsedSize", 0) / 2**20, 1)


def renderer_mib(device):
    """The phone's Chrome renderers' memory, MiB of PSS, summed from its own report; None off a phone."""
    total = 0
    for line in device.shell("dumpsys", "meminfo").splitlines():
        if "com.android.chrome:sandboxed_process" in line and "K:" in line:
            total += int(line.split("K:")[0].strip().replace(",", ""))
    return round(total / 1024) or None


def no_hand(c, n, paired):
    """The first half: each gesture's expected outcome written before it runs."""
    s = c.state()
    view = s["view"]
    x = view["x"]
    top, bottom = view["top"] + 20, view["bottom"] - 20
    mid = (top + bottom) / 2
    stroke = int((bottom - top) // SLICE_PX)

    def slow(st):
        ys = [mid - 40 + 4 * k for k in range(21)]
        return c.drag(x, ys, 0.05), {"slice": reach(st["current"], n, ys)}

    c.gesture("slow drag", "80 px down, 4 px every 50 ms", "10 slices on, each asked in turn and painted; the line says the slice painted", slow)

    def quick(st):
        ys = [mid + 120, mid + 40, mid - 40, mid - 120]
        return c.drag(x, ys, 0.016), {"slice": reach(st["current"], n, ys)}

    c.gesture("quick drag", "240 px up in three moves 16 ms apart", "30 slices back, one a refresh, none passed; after the lift the rest are shown, then it stops", quick)

    def past_end(st):
        touches, at = [], st["current"]
        while at < n - 1:
            ys = [top + 8 * k for k in range(int((bottom - top) / 8) + 1)]
            touches += c.drag(x, ys, 0.008)
            at = reach(at, n, ys)
        ys = [top + 8 * k for k in range(13)]
        touches += c.drag(x, ys, 0.008, lift=False)
        at = reach(at, n, ys)
        touches += c.drag(x, [ys[-1], ys[-1] - SLICE_PX], 0.05)
        return touches, {"slice": reach(at, n, [ys[-1], ys[-1] - SLICE_PX])}

    c.gesture("past the last slice", f"strokes down until the last slice and 96 px past it, then 8 px back", "it stops at the last slice, never wraps; 8 px back is one slice back", past_end)

    def past_start(st):
        touches, at = [], st["current"]
        while at > 0:
            ys = [bottom - 8 * k for k in range(int((bottom - top) / 8) + 1)]
            touches += c.drag(x, ys, 0.008)
            at = reach(at, n, ys)
        ys = [bottom - 8 * k for k in range(13)]
        touches += c.drag(x, ys, 0.008, lift=False)
        at = reach(at, n, ys)
        touches += c.drag(x, [ys[-1], ys[-1] + SLICE_PX], 0.05)
        return touches, {"slice": reach(at, n, [ys[-1], ys[-1] + SLICE_PX])}

    c.gesture("past the first slice", "strokes up until the first slice and 96 px past it, then 8 px back", "it stops at slice 1, never wraps; 8 px back is slice 2", past_start)

    def zigzag(st):
        ys = [mid]
        for leg in (1, -1, 1, -1, 1, -1):
            ys += [ys[-1] + leg * 16 for _ in range(5)]
        return c.drag(x, ys, 0.016), {"slice": reach(st["current"], n, ys)}

    c.gesture("zigzag", "80 px down and up three times, 16 px every 16 ms", "back where it began; every turn at once, no slice passed", zigzag)

    def pinch(st):
        before = c.tab.picture(st["view"])
        c.tab.touch("touchStart", [(0, (x, mid - 50))])
        c.tab.touch("touchStart", [(0, (x, mid - 50)), (1, (x, mid + 50))])
        sent = [["touchStart", 0, [x, mid - 50]], ["touchStart", 0, [x, mid + 50]]]
        for k in range(1, 11):
            c.tab.touch("touchMove", [(0, (x, mid - 50 - 12 * k)), (1, (x, mid + 50 + 12 * k))])
            sent.append(["touchMove", k * 30, [[x, mid - 50 - 12 * k], [x, mid + 50 + 12 * k]]])
            time.sleep(0.03)
        c.tab.touch("touchEnd", [(0, (x, mid - 170))])
        c.tab.touch("touchMove", [(0, (x, mid - 120))])
        c.tab.touch("touchEnd", [])
        sent += [["touchEnd", 330, [x, mid + 170]], ["touchMove", 330, [x, mid - 120]], ["touchEnd", 330, []]]
        c.settle()
        zoomed = c.tab.picture(st["view"]) != before
        c.tab.call("Input.dispatchKeyEvent", {"type": "keyDown", "key": "Escape", "code": "Escape", "windowsVirtualKeyCode": 27})
        c.tab.call("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Escape", "code": "Escape", "windowsVirtualKeyCode": 27})
        return sent, {"slice": st["current"], "wrong": [] if zoomed else ["the picture did not change under the pinch"]}

    c.gesture("pinch", "two fingers spread 240 px, then the left one moves alone", "the picture zooms, no slice moves, the leftover finger moves nothing", pinch)

    def second_finger(st):
        ys = [mid - 40 + 4 * k for k in range(11)]
        sent = c.drag(x, ys, 0.05, lift=False)
        reached = reach(st["current"], n, ys)
        c.settle()
        c.tab.touch("touchStart", [(0, (x, ys[-1])), (1, (x + 60, ys[-1] + 60))])
        for k in range(1, 6):
            c.tab.touch("touchMove", [(0, (x, ys[-1] - 10 * k)), (1, (x + 60, ys[-1] + 60 + 10 * k))])
            time.sleep(0.03)
        c.tab.touch("touchEnd", [(0, (x, ys[-1] - 50))])
        c.tab.touch("touchEnd", [])
        c.tab.call("Input.dispatchKeyEvent", {"type": "keyDown", "key": "Escape", "code": "Escape", "windowsVirtualKeyCode": 27})
        c.tab.call("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Escape", "code": "Escape", "windowsVirtualKeyCode": 27})
        return sent + [["touchStart", None, [x + 60, ys[-1] + 60]], ["touchEnd", None, []]], {"slice": reached}

    c.gesture("second finger during a drag", "40 px down, then a second finger lands and both spread", "5 slices on; the second finger's landing moves no slice", second_finger)

    def window_button(st):
        wrong = []
        if st["finger"]["hidden"]:
            return [], {"slice": st["current"], "wrong": ["the finger button is hidden on a touch screen"]}
        c.tap(st["finger"])
        time.sleep(0.3)
        if c.state()["finger"]["text"] != "finger: window":
            wrong.append(f"the button says {c.state()['finger']['text']!r} after a tap, not 'finger: window'")
        sent = c.drag(x, [mid + 4 * k for k in range(11)], 0.03)
        c.settle()
        if c.state()["window"] == st["window"]:
            wrong.append("window and level did not move under the finger")
        c.tap(c.state()["finger"])
        time.sleep(0.3)
        if c.state()["finger"]["text"] != "finger: slices":
            wrong.append("the button did not turn back to slices")
        ys = [mid, mid - 8, mid - 16]
        sent += c.drag(x, ys, 0.05)
        return sent, {"slice": reach(st["current"], n, ys), "wrong": wrong}

    c.gesture("window and level button", "the button tapped, a 40 px drag, tapped back, 16 px up", "window and level move, no slice; back to slices, 16 px up is 2 slices back", window_button)

    def lossless(st):
        wrong = []
        if not paired:
            return [], {"skip": "this series has no exact series paired, so no Lossless button"}
        for _ in range(100):
            s = c.state()
            if not s["lossless"]["hidden"]:
                break
            time.sleep(0.2)
        else:
            return [], {"slice": st["current"], "wrong": ["no Lossless button in 20 s: is the exact series paired?"]}
        c.tap(s["lossless"])
        for _ in range(150):
            if c.state()["quality"]["className"] in ("lossless", "failed"):
                break
            time.sleep(0.2)
        if c.state()["quality"]["className"] != "lossless":
            wrong.append(f"the slice did not turn lossless in 30 s: {c.state()['quality']['text']!r}")
        sent = c.drag(x, [mid, mid + 8], 0.05)
        c.settle()
        sent += c.drag(x, [mid, mid - 8], 0.05)
        c.settle()
        for _ in range(50):
            if c.state()["quality"]["className"] == "lossless":
                break
            time.sleep(0.2)
        else:
            wrong.append(f"back on the slice it is {c.state()['quality']['text']!r}, not lossless")
        return sent, {"slice": st["current"], "wrong": wrong}

    c.gesture("a lossless slice left and come back to", "Lossless tapped, 8 px down, 8 px up", "the slice stays lossless when the finger comes back to it", lossless)


HAND = [
    ("drag slowly up until the line says slice 20, then lift", lambda n: 19),
    ("drag quickly down about a third of the screen, then lift at once", None),
    ("flick up and down fast, five times, then lift", None),
    ("put two fingers on the picture and spread them; lift both", None),
    ("drag down until the last slice and keep going a little; lift", lambda n: n - 1),
    ("start a slow drag down at the very left edge of the screen; lift", None),
]
QUESTIONS = [
    "Is the distance a slice right: too slow, right, too fast?",
    "Did the picture ever feel stuck behind your finger? When?",
    "After you lifted, did slices keep coming for longer than you expected?",
    "Was the pinch pleasant, and did a two-finger move ever change the slice?",
    "Is the window/level button easy to find and to understand?",
    "Did Android ever take a drag (going back, a screenshot), or the whole page zoom or scroll instead of the picture?",
    "Anything else a reader would mind?",
]


def hand(c, n):
    """The second half: one instruction at a time; while the owner does it, the same record."""
    for words, target in HAND:
        input(f"\n{words}. Enter when ready, do it, then Enter again: ")
        c.tab.js("finger.read()")
        mem0 = memory(c.tab)
        start = c.state()["current"]
        input("  done? Enter: ")
        c.settle()
        kept = c.tab.js("finger.read()")
        kept["state"] = c.state()
        expect = {"slice": target(n)} if target else {}
        row = {"gesture": f"hand: {words}", "expected": "as asked", "touches": "the hand's, not recorded by DevTools", "start": start,
               **judge(kept, start, expect), "jsHeapMiB": [mem0, memory(c.tab)]}
        row["verdict"] = row["verdict"] if row["why"] else "only you can say"
        c.rows.append(row)
        with (c.out / "rows.jsonl").open("a") as f:
            f.write(kit.stripped(json.dumps(row), []) + "\n")
        print(f"  {row['verdict']}" + (f": {'; '.join(row['why'])}" if row["why"] else "") +
              f". {len(row['asked'])} slices asked, {len(row['askedNeverPainted'])} never painted; waits {row['waitMs']['median']} ms median, {row['waitMs']['longest']} ms longest.")
    answers = {q: input(f"\n{q}\n> ") for q in QUESTIONS}
    (c.out / "answers.json").write_text(kit.stripped(json.dumps(answers, indent=1), []))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("device", choices=["phone", "dry"])
    p.add_argument("out", type=Path)
    p.add_argument("--series", type=Path, required=True, help="scripts/demo-series.sh's output")
    p.add_argument("--id", default="dbts_b1-q8-g1", help="the series opened")
    p.add_argument("--dial", default="127.0.0.1")
    p.add_argument("--no-hand", action="store_true", help="the first half only")
    args = p.parse_args()
    series = args.series.resolve()
    if not (series / f"{args.id}.sbnd").exists():
        raise SystemExit(f"refused: no {args.id} in {series}: scripts/demo-series.sh builds it")
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "rows.jsonl").unlink(missing_ok=True)
    server = tour.host(series, args.out, args.dial)
    device = kit.Phone(args.dial)
    try:
        dev = kit.dev_server()

        class Page(kit.answering(dev, queue.Queue())):
            series_dir = args.out / "host"
            csp = dev.policy(args.dial)

        kit.serve(Page, PAGE)
        token = uuid.uuid4().hex
        url = f"http://127.0.0.1:{PAGE}/?series={args.id}&opts=%7B%7D&finger={token}"
        device.open(url)
        device.adb("forward", "tcp:9222", "localabstract:chrome_devtools_remote")
        tab = Tab(wait_tab(url))
        if args.device == "dry":
            tab.call("Emulation.setDeviceMetricsOverride", {"width": 412, "height": 915, "deviceScaleFactor": 2.625, "mobile": True})
            tab.call("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 5})
            tab.call("Page.reload")
        tab.call("Performance.enable")
        for _ in range(300):
            time.sleep(0.2)
            try:
                if tab.js("typeof finger === 'object' && finger.state().shown !== null"):
                    break
            except RuntimeError:
                pass
        else:
            raise SystemExit("stopped: no picture in 60 s; the phone's screen says why")
        n = tab.js("finger.n")
        c = Check(tab, args.out)
        phone0 = {**device.state(), "rendererMiB": renderer_mib(device)} if args.device == "phone" else {}
        print(f"\n{args.id}: {n} slices. The first half, no hand: keep your fingers off the phone.", flush=True)
        no_hand(c, n, "exactSeries" in json.loads((series / f"{args.id}.metadata.json").read_text()))
        if not args.no_hand and args.device == "phone":
            print("\nThe second half: your hand. Each line is one thing to do.")
            hand(c, n)
        end = {"phoneStart": phone0, "phoneEnd": {**device.state(), "rendererMiB": renderer_mib(device)} if args.device == "phone" else {},
               "notAsDesigned": [r["gesture"] for r in c.rows if r["verdict"] == "not as designed"]}
        (args.out / "summary.json").write_text(kit.stripped(json.dumps(end, indent=1), []))
        print(f"\n{len(c.rows)} gestures; not as designed: {', '.join(end['notAsDesigned']) or 'none'}. Rows in {args.out}/rows.jsonl")
        if args.device == "phone":
            print(f"The phone: battery {phone0.get('batteryC')} -> {end['phoneEnd'].get('batteryC')} C, Chrome's renderers "
                  f"{phone0.get('rendererMiB')} -> {end['phoneEnd'].get('rendererMiB')} MiB")
        if end["notAsDesigned"]:
            raise SystemExit(1)
    finally:
        server.terminate()
        device.leave()


def wait_tab(url):
    for _ in range(100):
        time.sleep(0.2)
        try:
            with urllib.request.urlopen(f"{DEVTOOLS}/json/list", timeout=3) as r:
                tabs = [t for t in json.load(r) if t["type"] == "page" and t["url"].startswith(url.split("&finger=")[0])]
            if tabs:
                return tabs[0]["webSocketDebuggerUrl"]
        except (OSError, ValueError):
            continue
    raise SystemExit("stopped: no tab of the viewer on the DevTools port; is Chrome open on the phone?")


if __name__ == "__main__":
    main()
