#!/usr/bin/env python3
"""The phone tour: one Chrome walks the viewer by itself through five parts, for the phone's screen recorder.

usage: tour.py phone|desktop|dry OUT --series DIR [--dial ADDR] [--parts 1,2,…]
It shows only what the viewer does; every time on the screen is the one its open measured. lab/devices/README.md §The tour
"""

import argparse
import base64
import json
import queue
import subprocess
import sys
import time
import urllib.request
import uuid
from pathlib import Path
from urllib.parse import urlsplit

import release_round as kit

ROOT = kit.ROOT
PORT = 4433
PAGE = kit.PAGE["g8"]
WALK_S = 360
# A reader's pace: docs/phone-rows/view-feel.md. No scroll at 25 a second: a warm phone freezes there (§5).
PACE = "@106"

PARTS = [
    {"name": "Q 24, groups of 16", "series": "dbts_b1-q24-g16", "steps": f"end{PACE},0{PACE}",
     "title": "A tomosynthesis stack, its lightest view",
     "words": "{n} slices of one breast, each shown as a compact AV1 picture made at quantizer 24, in groups of 16 slices: smaller, "
              "and further from the original pixels. Scrolled to the end and back at 9.4 slices a second."},
    {"name": "Q 8, one by one", "series": "dbts_b1-q8-g1", "steps": f"end{PACE},mid{PACE},lossless,wait2000,+1,-1",
     "title": "The same stack, a finer view",
     "words": "Each of the {n} slices on its own, at quantizer 8: closer to the original. The same scroll, back to a middle slice, "
              "and Lossless pressed there: that slice's original pixels, checked against their digest. Then a step away and back."},
    {"name": "resolution preview", "series": "dbts_b1-q8-g1", "delivery": "level", "steps": f"20{PACE}",
     "title": "The resolution preview",
     "words": "No compact view: each slice's lossless bytes are sent in order, so a half-size picture of it is shown first and the "
              "rest completes it to the original pixels. A short scroll."},
    {"name": "lossless only", "series": "dbts_b1-q8-g1", "delivery": "exact", "steps": f"20{PACE}",
     "title": "Lossless only",
     "words": "Only the original pixels of each of the {n} slices, nothing in between. A short scroll."},
    {"name": "clip, Q 8, groups of 8", "series": "uscine_crc1-q8-g8", "steps": "cine3",
     "title": "A breast ultrasound clip",
     "words": "{n} frames of one clip, each a compact AV1 picture at quantizer 8 in groups of 8 frames, played as cine three times round."},
]


def plan(series, parts=None):
    """The parts asked, each with the bytes of its series in its form and of the exact series; refused, by name, where a series is missing."""
    chosen = [(k, p) for k, p in enumerate(PARTS, 1) if parts is None or k in parts]
    missing, out = [], []
    for k, p in chosen:
        meta = series / f"{p['series']}.metadata.json"
        if not meta.exists():
            missing.append(p["series"])
            continue
        m = json.loads(meta.read_text())
        exact = m.get("exactSeries")
        shown = {"level": f"{exact}-level", "exact": exact}.get(p.get("delivery"), p["series"])
        missing += [id for id in dict.fromkeys([shown, exact]) if not id or not (series / f"{id}.sbnd").exists()]
        if missing:
            continue
        size = lambda id: (series / f"{id}.sbnd").stat().st_size
        query = {"series": p["series"], "steps": p["steps"], **({"delivery": p["delivery"]} if "delivery" in p else {})}
        out.append({"k": k, "name": p["name"], "title": p["title"], "words": p["words"].format(n=m["frameCount"]),
                    "bytes": size(shown), "exactBytes": size(exact), "query": query})
    if missing:
        raise SystemExit(f"refused: no {', '.join(dict.fromkeys(missing))} in {series}: scripts/demo-series.sh builds the Q 8 views, "
                         "lab/devices/feel/series.sh the Q 24 one; or --parts leaves the part out")
    return out


def first_tab(devtools, path):
    with urllib.request.urlopen(f"{devtools}/json/list", timeout=3) as r:
        return next(t for t in json.load(r) if t["type"] == "page" and urlsplit(t["url"]).path == path)["webSocketDebuggerUrl"]


def fullscreen(devtools):
    """The page full screen as a tap would ask it, over DevTools; False where the browser said no."""
    try:
        tab = first_tab(devtools, "/lab/devices/tour.html")
        return bool(kit.evaluate(tab, "document.documentElement.requestFullscreen().then(() => true, () => false)", userGesture=True, awaitPromise=True))
    except (OSError, ValueError, KeyError, StopIteration):
        return False


def host(series, run, dial):
    """Every series under one series-server, as a host of several series serves them; up once it prints its transport line."""
    cert = json.loads((ROOT / "client/dev-transport.json").read_text())["cert_sha256"]
    subprocess.run([ROOT / "scripts/series-root.sh", series, run / "host", f"https://{dial}:{PORT}", cert], check=True, stdout=subprocess.DEVNULL)
    log = (run / "server.log").open("w+")
    keys = ROOT / "server/dev-cert"
    server = subprocess.Popen([ROOT / "target/release/series-server", "--port", str(PORT), "--websocket", "--root", run / "host/root",
                               "--cert-pem", keys / "cert.pem", "--key-pem", keys / "key.pem"], stdout=log, stderr=subprocess.STDOUT)
    for _ in range(100):
        time.sleep(0.1)
        if "transport=" in Path(log.name).read_text():
            return server
        if server.poll() is not None:
            break
    server.kill()
    raise SystemExit(f"refused: series-server did not start:\n{Path(log.name).read_text()[-2000:]}")


def page(run, dial, parts, answers, shots):
    """The viewer's page and the walk's, on one origin; the walk frames the viewer, so this host alone lets its own pages frame it."""
    dev = kit.dev_server()
    body = json.dumps({"parts": parts}).encode()

    class Tour(kit.answering(dev, answers)):
        series_dir = run / "host"
        csp = dev.policy(dial).replace("frame-ancestors 'none'", "frame-ancestors 'self'")

        def do_GET(self):
            if urlsplit(self.path).path != "/tour/plan.json":
                return super().do_GET()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            if shots and urlsplit(self.path).path == "/tour/shot":
                shot = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                shots(shot)
                self.send_response(204)
                self.end_headers()
                return
            super().do_POST()

    kit.serve(Tour, PAGE)


def screenshots(out, devtools):
    """The dry walk's: each shot the walk asks for as a PNG, and whether the line or a card ran off the screen."""
    out.mkdir(parents=True, exist_ok=True)
    seen = []

    def take(shot):
        tab = first_tab(devtools, "/lab/devices/tour.html")
        png = kit.devtools(tab, "Page.captureScreenshot", {"format": "png"})["data"]
        (out / f"{shot['name']}.png").write_bytes(base64.b64decode(png))
        seen.append(shot)

    return take, seen


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("device", choices=["phone", "desktop", "dry"])
    p.add_argument("out", type=Path)
    p.add_argument("--series", type=Path, required=True, help="scripts/demo-series.sh's output")
    p.add_argument("--dial", default="127.0.0.1", help="the address the browser dials the series-server at")
    p.add_argument("--parts", help=f"some of 1-{len(PARTS)}, comma-separated; default all")
    args = p.parse_args()
    parts = plan(args.series.resolve(), args.parts and {int(k) for k in args.parts.split(",")})
    args.out.mkdir(parents=True, exist_ok=True)
    answers = queue.Queue()
    devtools = "http://127.0.0.1:9222"
    take, seen = screenshots(args.out / "shots", devtools) if args.device == "dry" else (None, [])
    server = host(args.series.resolve(), args.out, args.dial)
    device = kit.Desktop(args.dial) if args.device == "desktop" else kit.Phone(args.dial)
    try:
        page(args.out, args.dial, parts, answers, take)
        if args.device != "dry":
            for t in range(10, 0, -1):
                print(f"\r{t} ", end="", flush=True)
                time.sleep(1)
            print()
        token = uuid.uuid4().hex
        device.open(f"http://127.0.0.1:{PAGE}/lab/devices/tour.html?round={token}")
        results = walk(device, answers, token, devtools)
        (args.out / "results.json").write_text(json.dumps({"parts": results, "shots": seen}, indent=1))
        if args.device != "dry":
            input("Stop the recorder. Enter closes the tour's Chrome: ")
    finally:
        server.terminate()
        device.leave()
    ran_off = [s["name"] for s in seen if any(s.get("overflow", {}).values())]
    if ran_off:
        raise SystemExit(f"ran off the screen: {', '.join(ran_off)}")


def walk(device, answers, token, devtools):
    """The walk's own report as it goes, until its end; each part's result."""
    results = []
    end = time.monotonic() + WALK_S
    while (left := end - time.monotonic()) > 0:
        try:
            of, path, body = answers.get(timeout=left)
        except queue.Empty:
            break
        if of != token:
            continue
        if path == "/tour/hello":
            if isinstance(device, kit.Phone):
                device.adb("forward", "tcp:9222", "localabstract:chrome_devtools_remote")
            print("full screen" if fullscreen(devtools) else "not full screen: the browser said no; the walk goes on", flush=True)
        elif path == "/tour/result":
            results.append(body)
            got = body["received"] or {"bytes": 0}
            times = "FAILED: " + body["failure"] if body["failure"] else f"first picture {body['first']:.0f} ms" + (
                f", whole series here {body['whole']['ms']:.0f} ms, {body['whole']['bytes'] / 1e6:.1f} MB" if body["whole"]
                else f", not the whole series by the part's end: {got['bytes'] / 1e6:.1f} of {body['bytes'] / 1e6:.1f} MB")
            print(f"  {body['k']} {body['name']}: {times}", flush=True)
        elif path == "/tour/end":
            return results
    raise SystemExit(f"stopped: the walk did not end in {WALK_S} s; the screen says where it stopped")


if __name__ == "__main__":
    main()
