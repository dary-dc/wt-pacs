#!/usr/bin/env python3
"""The clip probe's host: protocol A of docs/design/us-element.md §5 on claude/us-element. lab/devices/README.md §The clip probe

usage: hwclip.py forms BUILD DATA FORMS CLIP...        each clip's L and V forms, through ingest_coded.py
       hwclip.py run phone|dry OUT FORMS DATA CLIP... [--rounds N] [--query Q]
       hwclip.py read OUT [--expect phone|software|plane|chroma|rgba]
       hwclip.py copies OUT [--expect phone|software|plane|draw]   cell C (?cell=copies): the check, the cine's time, CPU and PSS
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
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[2]
PORT = 8791
DEVTOOLS = 9223
ORIGIN = f"http://127.0.0.1:{PORT}/"
FRONT_S = 15
RATE = 32
LEAD = 2
SERVED = ("lab/devices/hwclip", "client/decode/av1-payload.js")
DECODER = re.compile(r"\b(?:c2|OMX)\.[\w.-]*av1[\w.-]*", re.I)
SOFTWARE = re.compile(r"^(?:c2\.android\.|OMX\.google\.)", re.I)
ARMS = ("copy", "frame", "software")
CODEC = re.compile(r"media\.(?:sw|hw)?codec|media\.c2|codec2", re.I)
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
        self.call("forward", f"tcp:{DEVTOOLS}", "localabstract:chrome_devtools_remote")
        self.call("logcat", "-c")
        self.log = subprocess.Popen([self.adb, "logcat", "-v", "epoch"], stdin=subprocess.DEVNULL, stdout=open(out / "logcat.txt", "wb"),
                                    stderr=subprocess.DEVNULL)
        self.device = dict(model=self.shell("getprop ro.product.model").strip(),
                           chrome=re.findall(r"versionName=(\S+)", self.shell("dumpsys package com.android.chrome"))[:1])

    def call(self, *args):
        r = subprocess.run([self.adb, *args], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=60)
        return r.stdout if r.returncode == 0 else ""

    def shell(self, command):
        return self.call("shell", command)

    def temperature(self):
        """The battery's temperature in °C, from dumpsys's tenths."""
        t = re.search(r"temperature: (\d+)", self.shell("dumpsys battery"))
        return int(t.group(1)) / 10 if t else None

    def processes(self):
        """Chrome's processes, pid to kind: its renderers, its GPU process, the browser; and the codec service's, kind codec."""
        out = {}
        for line in self.shell("ps -A -o PID,NAME").splitlines():
            m = re.match(r"\s*(\d+)\s+(\S+)", line)
            if m and CODEC.search(m.group(2)):
                out[int(m.group(1))] = "codec"
            elif m and m.group(2).startswith("com.android.chrome"):
                name = m.group(2)
                out[int(m.group(1))] = ("renderer" if "sandboxed" in name else "gpu" if "privileged" in name
                                        else "zygote" if name.endswith("_zygote") else "browser")
        return out

    def threads(self, pids):
        """Each thread's stat line of `pids`, in one adb call."""
        return self.shell(" ".join(f"cat /proc/{p}/task/*/stat 2>/dev/null;" for p in pids)).splitlines()

    def pss(self, pid):
        """kB; `dumpsys meminfo` needs no root, where another app's smaps_rollup does."""
        m = re.search(r"TOTAL PSS:\s+(\d+)|^\s*TOTAL\s+(\d+)", self.shell(f"dumpsys meminfo {pid}"), re.M)
        return int(m.group(1) or m.group(2)) if m else None

    def open(self, url):
        self.shell(f"am start -a android.intent.action.VIEW -n com.android.chrome/com.google.android.apps.chrome.Main -d '{url}'")
        front(url)

    def close(self):
        """The kit's tabs closed, so a restarted Chrome restores none of them, then Chrome stopped: the next open starts a fresh browser."""
        close_pages()
        self.shell("am force-stop com.android.chrome")

    def leave(self):
        self.close()
        self.log.terminate()


class Headless:
    device = dict(model="headless Chromium in the container", chrome=None)

    def __init__(self, out):
        self.out, self.proc = out, None
        self.chrome = os.environ.get("CHROME") or next(iter(sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))), "chromium")

    def temperature(self):
        return None

    def processes(self):
        kids, out = {}, {}
        for d in Path("/proc").iterdir():
            stat = read_text(d / "stat")
            if d.name.isdigit() and stat:
                kids.setdefault(int(stat[stat.rindex(")") + 2:].split()[1]), []).append(int(d.name))
        todo = [self.proc.pid] if self.proc else []
        while todo:
            pid = todo.pop()
            args = read_text(Path(f"/proc/{pid}/cmdline")).replace("\0", " ")
            kind = re.search(r"--type=(\S+)", args)
            out[pid] = {"gpu-process": "gpu"}.get(kind.group(1), kind.group(1)) if kind else "browser"
            todo += kids.get(pid, [])
        return out

    def threads(self, pids):
        return [read_text(s) for p in pids for s in Path(f"/proc/{p}/task").glob("*/stat")]

    def pss(self, pid):
        m = re.search(r"^Pss:\s+(\d+)", read_text(Path(f"/proc/{pid}/smaps_rollup")), re.M)
        return int(m.group(1)) if m else None

    def open(self, url):
        self.profile = Path(tempfile.mkdtemp(dir=self.out))
        self.proc = subprocess.Popen([self.chrome, "--headless=new", "--no-sandbox", f"--user-data-dir={self.profile}",
                                      f"--remote-debugging-port={DEVTOOLS}", url],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def close(self):
        if self.proc:
            self.proc.terminate()
            self.proc.wait()
            shutil.rmtree(self.profile, ignore_errors=True)
            self.proc = None

    leave = close


def devtools(path):
    return urlopen(f"http://127.0.0.1:{DEVTOOLS}/json/{path}", timeout=5).read()


def kit_pages():
    """The browser's tabs on the kit's own host; the owner's are never touched."""
    try:
        return [t for t in json.loads(devtools("list")) if t.get("type") == "page" and t.get("url", "").startswith(ORIGIN)]
    except OSError:
        return []


def close_pages(keep=None):
    for target in kit_pages():
        if target["url"] != keep:
            try:
                devtools(f"close/{target['id']}")
            except OSError:
                pass


def front(url, seconds=FRONT_S):
    """`url`'s tab brought to the front, any other kit tab closed: a killed run's tab, restored after a force-stop, can hide it."""
    for _ in range(seconds):
        close_pages(keep=url)
        if ours := [t for t in kit_pages() if t["url"] == url]:
            try:
                devtools(f"activate/{ours[0]['id']}")
            except OSError:
                pass
            return
        time.sleep(1)


def read_text(path):
    try:
        return path.read_text(errors="replace")
    except OSError:
        return ""


def chrome_kb(kinds):
    return sum(v for k, v in kinds.items() if k != "codec")


class Sampler:
    """The browser's processes, read by the host: PSS each second (peak over a span, and after a forced collection), CPU per thread."""

    def __init__(self, device, page="hwclip"):
        self.device, self.page, self.peak, self.stop, self.lock = device, page, 0, threading.Event(), threading.Lock()
        threading.Thread(target=self.loop, daemon=True).start()

    def kinds(self):
        """kB of PSS by process kind."""
        out = {}
        for pid, kind in self.device.processes().items():
            out[kind] = out.get(kind, 0) + (self.device.pss(pid) or 0)
        return out

    def sample(self):
        with self.lock:
            kinds = self.kinds()
            if chrome_kb(kinds) > self.peak:
                self.peak, self.peak_kinds = chrome_kb(kinds), kinds
            return kinds

    def loop(self):
        while not self.stop.wait(1):
            self.sample()

    def threads(self):
        """{(pid, tid, start time): ("kind/thread name", ticks)}, user and system, over every thread of the browser's processes."""
        out = {}
        for pid, kind in self.device.processes().items():
            for line in self.device.threads([pid]):
                if ")" not in line:
                    continue
                name = line[line.index("(") + 1:line.rindex(")")]
                f = line[line.rindex(")") + 2:].split()
                out[(pid, int(line.split()[0]), f[19])] = (f"{kind}/{re.sub(r'[0-9]+$', '', name).strip()}", int(f[11]) + int(f[12]))
        return out

    def start(self):
        with self.lock:
            self.before, self.peak, self.at = self.threads(), 0, time.monotonic()
        kinds = self.sample()
        return dict(pssKb=self.peak, pssKbByKind=kinds)

    def end(self):
        """At the run's end, its worker still alive: each thread's CPU seconds since the start, summed by kind and name, and the PSS
        peak. A thread that exited during the run is not counted: its ticks since the start are gone with it."""
        after, seconds = self.threads(), time.monotonic() - self.at
        hz = os.sysconf("SC_CLK_TCK")
        ticks = {}
        for thread, (key, v) in after.items():
            ticks[key] = ticks.get(key, 0) + v - self.before.get(thread, (key, 0))[1]
        cpu = {k: round(v / hz, 2) for k, v in ticks.items() if v > 0}
        self.sample()
        return dict(seconds=round(seconds, 1), cpuS=cpu, peakPssKb=self.peak, peakPssKbByKind=self.peak_kinds)

    def after(self):
        """Its worker gone: a collection forced in the page, then the PSS."""
        collected = subprocess.run(["node", str(ROOT / "lab/devices/collect.mjs"), str(DEVTOOLS), self.page], capture_output=True, text=True)
        time.sleep(1)
        kinds = self.kinds()
        return dict(afterCollectionPssKb=chrome_kb(kinds), afterPssKbByKind=kinds, collected=collected.returncode == 0, collectError=collected.stderr.strip()[-200:] or None)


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
    sampler = []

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
            if row["kind"] == "mark":
                sampler or sampler.append(Sampler(device))
                row.update(getattr(sampler[0], row["at"])())
            with lock, rows_path.open("a") as fh:
                fh.write(json.dumps(row) + "\n")
            self.reply(b"{}", "application/json")
            if row["kind"] == "end":
                ended.set()

    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        if not visit(device, pages(query, clips, rounds), ended):
            sys.exit(f"stopped: no end from the page in {WAIT_S} s; {rows_path} holds what landed")
    finally:
        for s in sampler:
            s.stop.set()
        server.shutdown()
        device.leave()


def pages(query, clips, rounds):
    url = f"http://127.0.0.1:{PORT}/lab/devices/hwclip.html?rounds={rounds}{'&' + query if query else ''}"
    return [url + "&" + urlencode(at) for at in cell_order(clips, rounds)] if parse_qs(query).get("cell") == ["copies"] else [url]


def visit(device, urls, ended):
    """Each page in a fresh browser, waiting for its end; False if one never ends."""
    for url in urls:
        ended.clear()
        device.close()
        device.open(url)
        if not ended.wait(WAIT_S):
            return False
    return True


def mirrored(arms, r):
    """Round r's order: each arm twice, mirrored, the first arm rotated a round (a Williams row for three arms)."""
    a = arms[r % len(arms):] + arms[:r % len(arms)]
    return a + a[::-1]


def cell_order(clips, rounds):
    """Cell C's runs, a fresh browser each: per clip the check pass on L, each arm once, then rounds of ARMS mirrored on V; seq is the order."""
    runs = []
    for c in clips:
        runs += [{"clip": c, "form": "L", "pass": "check", "round": 0, "run": k, "draw": d} for k, d in enumerate(ARMS)]
        runs += [{"clip": c, "form": "V", "pass": "cine", "round": r, "run": k, "draw": d} for r in range(rounds) for k, d in enumerate(mirrored(ARMS, r))]
    return [at | {"seq": i} for i, at in enumerate(runs)]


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
        out["verdict"] = f"read as limited range: {off} of {h['judged']} judged frames off by the range expansion"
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


def cine_late(cine):
    """The cine's frames after its first: late (drawn after its due time, or never), and fed more than a period late."""
    return late(dict(periodMs=cine["periodMs"], fedMs=cine["fedMs"], outMs=cine["outMs"]))


def per_frame_ms(cpu_s, drawn):
    return {k: round(1000 * v / drawn, 3) for k, v in cpu_s.items()} if drawn else {}


def copies(out_dir):
    rows = [json.loads(line) for line in (out_dir / "rows.jsonl").read_text().splitlines()]
    log = out_dir / "logcat.txt"
    out = cell_c(rows, log.read_text(errors="replace").splitlines() if log.exists() else [])
    (out_dir / "copies.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


def cell_c(rows, log_lines):
    """Cell C's reading: per arm, the check's exactness on L, and over the cine runs on V the late count, the draw's ms on its
    thread, the bytes copied in JS, each thread's CPU ms a frame drawn, and PSS growth (peak, and after a collection) in MiB;
    then the arms paired within a round."""
    marks = {(r["clip"], r["form"], r["round"], r["run"], r["at"]): r for r in rows if r["kind"] == "mark"}
    runs = [r for r in rows if r["kind"] == "run"]
    ends = [r for r in rows if r["kind"] == "end"]
    out = dict(env=next((r for r in rows if r["kind"] == "env"), {}), end=next((r for r in ends if "error" in r), ends[0] if ends else None),
               pages=len(ends), draws={})
    per_round = {}
    for draw in ARMS:
        check = [f for r in runs if r["pass"] == "check" and r["draw"] == draw for f in r.get("frames", [])]
        cines = [r for r in runs if r["pass"] == "cine" and r["draw"] == draw]
        x = dict(judged=sum(1 for f in check if f.get("judged")), exact=sum(1 for f in check if f.get("exact")),
                 missing=sum(1 for f in check if f.get("missing") or f.get("error")), runs=len(cines), errors=0, late=0, fedLate=0, paced=0,
                 workMs=[], copiedBytes=[], cpuMsPerFrame={}, pssPeakMiB=[], pssAfterMiB=[], pssPeakMiBByKind={}, pssAfterMiBByKind={}, collected=True, decoders=set(),
                 accelerations=sorted({str((r.get("config") or {}).get("hardwareAcceleration")) for r in runs if r["draw"] == draw}))
        for r in cines:
            start, end, after = (marks.get((r["clip"], r["form"], r["round"], r["run"], at), {}) for at in ("start", "end", "after"))
            c = r.get("cine") or {}
            x["errors"] += bool(r.get("error") or c.get("events"))
            x["decoders"] |= decoders(log_lines, r.get("wallStart", 0), r.get("wallEnd", 0))
            if not c:
                continue
            lates = cine_late(c)
            x["late"] += sum(v["late"] for v in lates)
            x["fedLate"] += sum(v["fedLate"] for v in lates)
            x["paced"] += len(lates)
            x["workMs"] += [v for v in c["workMs"][1:] if v is not None]
            x["copiedBytes"] += [v for v in c["copied"] if v is not None]
            drawn = sum(1 for v in c["outMs"] if v is not None)
            cpu = per_frame_ms(end.get("cpuS", {}), drawn)
            for k, ms in cpu.items():
                x["cpuMsPerFrame"].setdefault(k, []).append(ms)
            if cpu:
                per_round.setdefault((r["clip"], r["round"]), {}).setdefault(draw, []).append(cpu)
            if start.get("pssKb") and end.get("peakPssKb"):
                x["pssPeakMiB"].append(round((end["peakPssKb"] - start["pssKb"]) / 1024, 1))
                x["pssAfterMiB"].append(round((after["afterCollectionPssKb"] - start["pssKb"]) / 1024, 1))
            x["collected"] &= bool(after.get("collected"))
            for name, key in (("pssPeakMiBByKind", "peakPssKbByKind"), ("pssAfterMiBByKind", "afterPssKbByKind")):
                for kind, kb in (end if key.startswith("peak") else after).get(key, {}).items():
                    x[name].setdefault(kind, []).append(round((kb - start.get("pssKbByKind", {}).get(kind, 0)) / 1024, 1))
        x["decoders"] = sorted(x["decoders"])
        for k in ("workMs", "copiedBytes", "pssPeakMiB", "pssAfterMiB"):
            x[k] = spread(x[k])
        for k in ("cpuMsPerFrame", "pssPeakMiBByKind", "pssAfterMiBByKind"):
            x[k] = {kind: spread(v) for kind, v in sorted(x[k].items())}
        out["draws"][draw] = x
    out["paired"] = {f"{a} - {b}": {what: pair(per_round.values(), a, b, sums) for what, sums in COMPARED.items()}
                     for a, b in (("copy", "software"), ("frame", "software"), ("frame", "copy"))}
    return out


COMPARED = {"renderer": lambda cpu: sum(v for k, v in cpu.items() if k.startswith("renderer/")),
            "gpu": lambda cpu: sum(v for k, v in cpu.items() if k.startswith("gpu/")),
            "codec": lambda cpu: sum(v for k, v in cpu.items() if k.startswith("codec/")),
            "total": lambda cpu: sum(cpu.values())}


def pair(rounds, a, b, measure):
    """a − b paired within a round, each arm's two runs averaged; a tie inside the larger of the two arms' A/A spreads (each
    round's |run 2 − run 1|). rounds: per round, {arm: [each run's CPU ms a frame by "kind/thread"]}."""
    diffs, aa = [], []
    for arms in rounds:
        v = {arm: [measure(cpu) for cpu in arms.get(arm, [])] for arm in (a, b)}
        if all(len(x) == 2 for x in v.values()):
            diffs.append(statistics.mean(v[a]) - statistics.mean(v[b]))
            aa += [abs(x[1] - x[0]) for x in v.values()]
    if not diffs:
        return dict(n=0)
    m, bound = statistics.median(diffs), max(aa)
    d = dict(median=round(m, 3), low=round(min(diffs), 3), high=round(max(diffs), 3), n=len(diffs))
    return dict(msPerFrame=d, aaSpread=round(bound, 3),
                reading="a tie, inside the A/A spread" if abs(m) <= bound else f"{a} lower" if m < 0 else f"{b} lower")


def expect_copies(summary, kind):
    """The dry run's claims for cell C, before the phone's run counts."""
    d = summary["draws"]
    claims = {"every draw ran, with no page error": bool(summary["end"]) and "error" not in summary["end"] and all(d[k]["runs"] for k in d)}
    if kind == "software":
        claims["every L frame of every arm read back, judged and exact"] = all(x["judged"] and x["exact"] == x["judged"] and not x["missing"] for x in d.values())
        claims["no cine run with an error, no frame fed late"] = all(not x["errors"] and not x["fedLate"] and x["paced"] for x in d.values())
        claims["copy and software copy in JS, frame copies nothing"] = (
            d["copy"]["copiedBytes"]["low"] > 0 and d["software"]["copiedBytes"]["low"] > 0 and d["frame"]["copiedBytes"]["high"] == 0)
        claims["the arms alike but for the decoder: software asked prefer-software, copy and frame the hardware arm's preference"] = (
            d["software"]["accelerations"] == ["prefer-software"] and d["copy"]["accelerations"] == d["frame"]["accelerations"] != ["prefer-software"])
        claims["each arm twice a round, so every comparison paired with its A/A spread"] = all(
            "msPerFrame" in p[w] for p in summary["paired"].values() for w in COMPARED)
        claims["PSS read at the peak and after a forced collection"] = all(x["pssPeakMiB"]["n"] == x["runs"] and x["collected"] for x in d.values())
        claims["CPU read for the renderer's threads"] = all(any(k.startswith("renderer/") for k in x["cpuMsPerFrame"]) for x in d.values())
    if kind == "plane":
        claims["?mutate=plane: L frames judged on every arm, every one not exact"] = all(x["judged"] and not x["exact"] for x in d.values())
    if kind == "draw":
        claims["?mutate=draw: L frames judged on every arm, every one not exact"] = all(x["judged"] and not x["exact"] for x in d.values())
    if kind == "phone":
        claims["every arm recorded"] = all(x["runs"] for x in d.values())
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
    c = sub.add_parser("copies")
    c.add_argument("out", type=Path)
    c.add_argument("--expect", choices=["phone", "software", "plane", "draw"])
    d = sub.add_parser("read")
    d.add_argument("out", type=Path)
    d.add_argument("--expect", choices=["phone", "software", "plane", "chroma", "rgba"])
    a = p.parse_args()
    if a.step == "forms":
        forms(a.build, a.data, a.out, a.clips)
    elif a.step == "run":
        run(a.device, a.out, a.forms, a.data, a.clips, a.rounds, a.query)
    elif a.step == "copies":
        s = copies(a.out)
        for draw, x in s["draws"].items():
            print(f"{draw}: check {x['exact']}/{x['judged']} exact ({x['missing']} missing); cine {x['runs']} runs, {x['late']}/{x['paced']} late "
                  f"({x['fedLate']} fed late), draw ms {x['workMs']}, bytes copied {x['copiedBytes']}, PSS peak MiB {x['pssPeakMiB']}, "
                  f"after collection {x['pssAfterMiB']}, decoders {x['decoders']}")
            for k, v in x["cpuMsPerFrame"].items():
                print(f"  cpu ms a frame {k}: {v}")
            for k in x["pssPeakMiBByKind"]:
                print(f"  PSS MiB {k}: peak {x['pssPeakMiBByKind'][k]}, after collection {x['pssAfterMiBByKind'].get(k)}")
        for pairing, by in s["paired"].items():
            for what, v in by.items():
                print(f"{pairing}, {what} CPU ms a frame: {v}")
        if a.expect:
            claims = expect_copies(s, a.expect)
            for claim, ok in claims.items():
                print(f"{'PASS' if ok else 'FAIL'} {claim}")
            sys.exit(0 if all(claims.values()) else 1)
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
