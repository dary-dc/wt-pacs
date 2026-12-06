#!/usr/bin/env python3
"""The clip probe's host: protocol A of docs/design/us-element.md §5 on claude/us-element. lab/devices/README.md §The clip probe

usage: hwclip.py forms BUILD DATA FORMS CLIP...        each clip's L and V forms, through ingest_coded.py
       hwclip.py run phone|dry OUT FORMS DATA CLIP... [--rounds N] [--query Q]
       hwclip.py read OUT [--expect phone|software|plane|chroma|rgba]
"""
import argparse
import glob
import json
import os
import re
import shutil
import statistics
import struct
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PORT = 8791
RATE = 32
LEAD = 2
SERVED = ("lab/devices/hwclip", "client/decode/av1-payload.js")
DECODER = re.compile(r"\b(?:c2|OMX)\.[\w.-]*av1[\w.-]*", re.I)
SOFTWARE = re.compile(r"^(?:c2\.android\.|OMX\.google\.)", re.I)
WAIT_S = int(os.environ.get("WAIT_S", 3600))


def forms(build, data, out, clips):
    """L: lossless 8-bit 4:2:0, mid-grey chroma, full range. V: Q 8 G 8 in the same form."""
    tool = ROOT / "lab/av1/tools/ingest_coded.py"
    for clip in clips:
        for form, more in (("L", []), ("V", ["--lossy", "8", "8", "--exact-series", clip])):
            if not (out / clip / form / "metadata.json").exists():
                subprocess.run([sys.executable, tool, build, data / clip, out / clip / form, "--grey8", "420", *more], check=True)


def units(form_dir):
    """The form's temporal units in frame order, packed as hwclip.js unpacks them: n, n u32 lengths, the units."""
    out = []
    for p in sorted(form_dir.glob("*.av1")):
        b = p.read_bytes()
        n = struct.unpack_from("<I", b, 12)[0]
        (length,) = struct.unpack_from("<I", b, 16)
        out.append(b[16 + 4 * n:16 + 4 * n + length])
    return struct.pack(f"<I{len(out)}I", len(out), *map(len, out)) + b"".join(out)


def catalogue(forms_dir, data, clips):
    out = []
    for clip in clips:
        meta = json.loads((forms_dir / clip / "L" / "metadata.json").read_text())
        g = {"L": 1, "V": json.loads((forms_dir / clip / "V" / "metadata.json").read_text())["lossy"]["g"]}
        out.append(dict(name=clip, width=meta["width"], height=meta["height"], frames=meta["frameCount"], rate=RATE, forms=["L", "V"], g=g))
    return out


class Phone:
    def __init__(self, out):
        self.adb = os.environ.get("ADB") or shutil.which("adb") or sys.exit("refused: no adb on PATH; set ADB to its path")
        if self.call("get-state").strip() != "device":
            sys.exit("refused: adb sees no phone. Plug it in, unlock it, allow USB debugging, and run this again")
        self.call("reverse", f"tcp:{PORT}", f"tcp:{PORT}")
        self.call("logcat", "-c")
        self.log = subprocess.Popen([self.adb, "logcat", "-v", "epoch"], stdout=open(out / "logcat.txt", "wb"), stderr=subprocess.DEVNULL)
        self.device = dict(model=self.shell("getprop ro.product.model").strip(),
                           chrome=re.findall(r"versionName=(\S+)", self.shell("dumpsys package com.android.chrome"))[:1])

    def call(self, *args):
        r = subprocess.run([self.adb, *args], capture_output=True, text=True, errors="replace", timeout=60)
        return r.stdout if r.returncode == 0 else ""

    def shell(self, command):
        return self.call("shell", command)

    def temperature(self):
        """The battery's temperature in °C, from dumpsys's tenths."""
        t = re.search(r"temperature: (\d+)", self.shell("dumpsys battery"))
        return int(t.group(1)) / 10 if t else None

    def open(self, url):
        self.shell(f"am start -a android.intent.action.VIEW -n com.android.chrome/com.google.android.apps.chrome.Main -d '{url}'")

    def leave(self):
        self.log.terminate()


class Headless:
    device = dict(model="headless Chromium in the container", chrome=None)

    def __init__(self, out):
        self.profile = Path(tempfile.mkdtemp(dir=out))
        self.chrome = os.environ.get("CHROME") or next(iter(sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))), "chromium")
        self.proc = None

    def temperature(self):
        return None

    def open(self, url):
        self.proc = subprocess.Popen([self.chrome, "--headless=new", "--no-sandbox", f"--user-data-dir={self.profile}", url],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def leave(self):
        if self.proc:
            self.proc.terminate()
            self.proc.wait()
        shutil.rmtree(self.profile, ignore_errors=True)


def run(device_kind, out, forms_dir, data, clips, rounds, query):
    out.mkdir(parents=True, exist_ok=True)
    rows_path = out / "rows.jsonl"
    rows_path.unlink(missing_ok=True)
    device = Phone(out) if device_kind == "phone" else Headless(out)
    files = {"/hwclip/clips.json": json.dumps(catalogue(forms_dir, data, clips)).encode()}
    for clip in clips:
        files[f"/hwclip/source/{clip}"] = b"".join(p.read_bytes() for p in sorted((data / clip).glob("*.raw")))
        for form in ("L", "V"):
            files[f"/hwclip/units/{clip}/{form}"] = units(forms_dir / clip / form)
    ended, lock = threading.Event(), threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, body, kind="application/octet-stream"):
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path in files:
                return self.reply(files[path])
            local = path.lstrip("/")
            if local.startswith(SERVED) and (ROOT / local).is_file():
                kind = {".js": "text/javascript", ".html": "text/html"}.get(Path(local).suffix, "application/octet-stream")
                return self.reply((ROOT / local).read_bytes(), kind)
            self.send_error(404)

        def do_POST(self):
            row = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if row["kind"] == "round":
                row["temperature"] = device.temperature()
                print(f"  {row['clip']} {row['form']} round {row['round'] + 1}/{rounds}, battery {row['temperature']} °C", flush=True)
            if row["kind"] == "env":
                row["device"] = device.device
            with lock, rows_path.open("a") as fh:
                fh.write(json.dumps(row) + "\n")
            self.reply(b"{}", "application/json")
            if row["kind"] == "end":
                ended.set()

    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        device.open(f"http://127.0.0.1:{PORT}/lab/devices/hwclip.html?rounds={rounds}{'&' + query if query else ''}")
        if not ended.wait(WAIT_S):
            sys.exit(f"stopped: no end from the page in {WAIT_S} s; {rows_path} holds what landed")
    finally:
        server.shutdown()
        device.leave()


def decoders(log_lines, start_ms, end_ms):
    """The AV1 decoder names the device log printed between a run's wall-clock start and end."""
    names = set()
    for line in log_lines:
        m = re.match(r"\s*(\d+\.\d+)\s", line)
        if m and start_ms <= float(m.group(1)) * 1000 <= end_ms:
            names.update(DECODER.findall(line))
    return names


def hardware_run(names):
    return bool(names) and not any(SOFTWARE.match(n) for n in names)


def spread(values):
    v = sorted(values)
    return dict(median=round(statistics.median(v), 1), low=round(v[0], 1), high=round(v[-1], 1), n=len(v)) if v else dict(n=0)


def late(paced):
    """The paced run's frames after its first: late (output after its due time, or never), and fed more than a period late."""
    p = paced["periodMs"]
    out = []
    for k in range(1, len(paced["fedMs"])):
        fed, got = paced["fedMs"][k], paced["outMs"][k]
        fed_late = fed is None or fed > p
        out.append(dict(late=fed_late or got is None or got > LEAD * p, fedLate=fed_late))
    return out


def keys_as_exactness(run):
    """The paced run marks unit k key exactly where the exactness pass marks unit k mod n."""
    frames, keys = run.get("frames", []), (run.get("paced") or {}).get("keys", [])
    marks = [f.get("key") for f in frames]
    return None in marks or all(key == marks[k % len(marks)] for k, key in enumerate(keys))


def verdict(runs, log_lines):
    """Protocol A's verdict for one form of every clip: the rounds that were hardware, exactness, the late count, latency."""
    by_round = {}
    for r in runs:
        r["decoders"] = sorted(decoders(log_lines, r.get("wallStart", 0), r.get("wallEnd", 0)))
        by_round.setdefault((r["clip"], r["round"]), []).append(r)
    hw = {key for key, rs in by_round.items()
          if all(hardware_run(r["decoders"]) for r in rs if r["acceleration"] != "prefer-software")}
    counted = hw or set(by_round)
    out = dict(rounds=len(by_round), hardwareRounds=len(hw),
               counted="hardware rounds" if hw else "no hardware round: every round, read as not hardware")
    for name, pick in (("hardwareArm", lambda r: r["acceleration"] != "prefer-software"), ("software", lambda r: r["acceleration"] == "prefer-software")):
        rs = [r for key in counted for r in by_round[key] if pick(r)]
        frames = [f for r in rs for f in r.get("frames", [])]
        judged = [f for f in frames if f.get("judged")]
        paced = {r["clip"]: [] for r in rs}
        for r in rs:
            if r.get("paced"):
                paced[r["clip"]] += late(r["paced"])
        pooled = [x for v in paced.values() for x in v]
        out[name] = dict(
            runs=len(rs), errors=sum(1 for r in rs if r.get("error") or r.get("events")),
            formats=sorted({str(f.get("format")) for f in frames}), readbacks=sorted({str(f.get("readback")) for f in frames if "readback" in f}),
            missing=sum(1 for f in frames if f.get("missing")), unread=sum(1 for f in frames if f.get("error")),
            judged=len(judged), exact=sum(1 for f in judged if f["exact"]), notJudged=sum(1 for f in frames if f.get("judged") is False),
            limitedRange=sum(1 for f in judged if f.get("limitedRange")),
            keysAsExactness=all(keys_as_exactness(r) for r in rs),
            chromaNotNeutral=sum(1 for f in frames if (f.get("chroma") or 0) > 0),
            largestChromaStep=max((f.get("chroma") or 0 for f in frames), default=0),
            late=sum(x["late"] for x in pooled), fedLate=sum(x["fedLate"] for x in pooled), paced=len(pooled),
            latePerClip={c: sum(x["late"] for x in v) for c, v in paced.items()},
            firstDecodeMs=spread([f["ms"] for f in frames if f.get("i") == 0 and "ms" in f]),
            decodeMs=spread([f["ms"] for f in frames if f.get("i", 0) > 0 and "ms" in f]),
            decoders=sorted({d for r in rs for d in r["decoders"]}),
            colourSpaces=sorted({json.dumps(r.get("colorSpace"), sort_keys=True) for r in rs}),
            referenceArms=sorted({str(r.get("referenceArm")) for r in rs}))
    h, sw = out["hardwareArm"], out["software"]
    lost = h["missing"] + h["unread"] + sw["missing"] + sw["unread"]
    off = h["judged"] - h["exact"]
    if not hw:
        out["verdict"] = "no hardware round"
    elif lost:
        out["verdict"] = f"incomplete: {h['missing'] + sw['missing']} frames missing, {h['unread'] + sw['unread']} not read back"
    elif not h["judged"]:
        out["verdict"] = "unresolved: no frame judged"
    elif off and h["limitedRange"] == off:
        out["verdict"] = f"read as limited range: {off} of {h['judged']} judged frames off by exactly the range expansion"
    elif off:
        out["verdict"] = f"not exact: {off} of {h['judged']} judged frames off ({h['limitedRange']} by the range expansion)"
    elif h["late"] <= h["paced"] / 100:
        out["verdict"] = "yes"
    else:
        out["verdict"] = "exact but slow"
    return out


def read(out_dir):
    rows = [json.loads(line) for line in (out_dir / "rows.jsonl").read_text().splitlines()]
    log = out_dir / "logcat.txt"
    log_lines = log.read_text(errors="replace").splitlines() if log.exists() else []
    env = next((r for r in rows if r["kind"] == "env"), {})
    runs = [r for r in rows if r["kind"] == "run"]
    summary = dict(env=env, end=next((r for r in rows if r["kind"] == "end"), None),
                   temperatures=[r["temperature"] for r in rows if r["kind"] == "round"],
                   forms={form: verdict([r for r in runs if r["form"] == form], log_lines) for form in sorted({r["form"] for r in runs})})
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    return summary


def expect(summary, kind):
    """The dry run's claims: what a run of each kind must read before the phone's run counts."""
    forms = summary["forms"]
    every = lambda f: forms[f]["hardwareArm"]["judged"] + forms[f]["software"]["judged"]
    exact = lambda f: forms[f]["hardwareArm"]["exact"] + forms[f]["software"]["exact"]
    arms = lambda f: (forms[f]["hardwareArm"], forms[f]["software"])  # noqa: E731
    claims = {"every form ran, with no page error": summary["end"] and "error" not in summary["end"] and set(forms) == {"L", "V"}}
    if kind == "software":
        claims["every frame of both forms judged and exact"] = all(every(f) and exact(f) == every(f) and not forms[f]["hardwareArm"]["notJudged"] for f in forms)
        claims["no frame missing or not read back"] = all(not a["missing"] and not a["unread"] for f in forms for a in arms(f))
        claims["V's chroma read neutral in every software frame"] = forms["V"]["software"]["chromaNotNeutral"] == 0
        claims["V's reference is a software run"] = forms["V"]["hardwareArm"]["referenceArms"] == ["prefer-software"]
        claims["no paced frame fed late"] = all(a["paced"] and not a["fedLate"] for f in forms for a in arms(f))
        claims["the paced runs mark keys where the exactness pass does"] = all(a["keysAsExactness"] for f in forms for a in arms(f))
    if kind == "plane":
        claims["?mutate=plane: frames judged on both arms, every one not exact"] = all(
            a["judged"] and not a["exact"] for f in forms for a in arms(f))
    if kind == "rgba":
        s = forms["L"]["software"]
        claims["?readback=rgba: every software L frame read as RGBA, judged and exact"] = (
            s["readbacks"] == ["RGBA"] and s["judged"] and s["exact"] == s["judged"] and not s["missing"] and not s["unread"])
    if kind == "chroma":
        claims["?mutate=chroma: no V frame judged, so V is unresolved"] = forms["V"]["hardwareArm"]["judged"] == 0 and forms["V"]["hardwareArm"]["notJudged"] > 0
    if kind == "phone":
        claims["the prefer-hardware arm recorded on every run"] = all(forms[f]["hardwareArm"]["runs"] for f in forms)
    return claims


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="step", required=True)
    f = sub.add_parser("forms")
    for a in ("build", "data", "out"):
        f.add_argument(a, type=Path)
    f.add_argument("clips", nargs="+")
    r = sub.add_parser("run")
    r.add_argument("device", choices=["phone", "dry"])
    for a in ("out", "forms", "data"):
        r.add_argument(a, type=Path)
    r.add_argument("clips", nargs="+")
    r.add_argument("--rounds", type=int, default=8)
    r.add_argument("--query", default="")
    d = sub.add_parser("read")
    d.add_argument("out", type=Path)
    d.add_argument("--expect", choices=["phone", "software", "plane", "chroma", "rgba"])
    a = p.parse_args()
    if a.step == "forms":
        forms(a.build, a.data, a.out, a.clips)
    elif a.step == "run":
        run(a.device, a.out, a.forms, a.data, a.clips, a.rounds, a.query)
    else:
        s = read(a.out)
        for form, v in s["forms"].items():
            h, sw = v["hardwareArm"], v["software"]
            print(f"{form}: {v['verdict']} ({v['hardwareRounds']} of {v['rounds']} rounds hardware; {v['counted']})")
            for name, x in (("hardware arm", h), ("software arm", sw)):
                print(f"  {name}: {x['runs']} runs, {x['exact']}/{x['judged']} judged exact ({x['limitedRange']} off by the range expansion), "
                      f"{x['notJudged']} not judged, {x['missing']} missing, {x['unread']} not read back, read as {x['readbacks']}, "
                      f"{x['late']}/{x['paced']} late ({x['fedLate']} fed late), formats {x['formats']}, decoders {x['decoders']}, "
                      f"decode ms {x['decodeMs']}, first {x['firstDecodeMs']}, colour {x['colourSpaces']}")
        if a.expect:
            claims = expect(s, a.expect)
            for claim, ok in claims.items():
                print(f"{'PASS' if ok else 'FAIL'} {claim}")
            sys.exit(0 if all(claims.values()) else 1)


if __name__ == "__main__":
    main()
