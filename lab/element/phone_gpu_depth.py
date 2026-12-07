#!/usr/bin/env python3
"""gpu_depth.html on the phone or headless: a 10-bit ramp's levels kept by WebGPU's external texture, a fresh browser an open.

usage: phone_gpu_depth.py run phone|dry CLIPS OUT [--rounds N] [--mutate]   OUT/rows.jsonl, and on the phone OUT/logcat.txt
       phone_gpu_depth.py read OUT [--planted]   OUT/summary.json; exits 1 if the planes control fails, or with --planted if it passes
"""
import argparse
import json
import subprocess
import sys
import tempfile
import threading
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "devices"), str(HERE.parent / "scripts")]
from hwclip import DEVTOOLS, PORT, WAIT_S, Headless, Phone, decoders, hardware_run, visit  # noqa: E402
from order import order  # noqa: E402

CLIPS = (("r10_420", 10), ("r10_400", 10), ("r8_420", 8))
ACCELS = ("prefer-hardware", "prefer-software")
READS = ("planes", "load", "sample")


class GpuHeadless(Headless):
    """Headless Chromium whose WebGPU adapter can import a VideoFrame: SwiftShader's, with ANGLE on Vulkan."""

    def open(self, url):
        self.profile = Path(tempfile.mkdtemp(dir=self.out))
        self.proc = subprocess.Popen([self.chrome, "--headless=new", "--no-sandbox", f"--user-data-dir={self.profile}",
                                      f"--remote-debugging-port={DEVTOOLS}", "--enable-unsafe-webgpu", "--use-angle=vulkan",
                                      "--enable-features=Vulkan", "--disable-vulkan-surface", "--ignore-gpu-blocklist", url],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def run(device_kind, clips, out, rounds, mutate):
    out.mkdir(parents=True, exist_ok=True)
    rows_path = out / "rows.jsonl"
    rows_path.unlink(missing_ok=True)
    device = Phone(out) if device_kind == "phone" else GpuHeadless(out)
    ended = threading.Event()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, body, kind):
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            name = self.path.split("?")[0].lstrip("/")
            if name == "gpu_depth.html":
                return self.reply((HERE / name).read_bytes(), "text/html")
            if name.endswith(".ivf") and (clips / name).is_file():
                return self.reply((clips / name).read_bytes(), "application/octet-stream")
            self.send_error(404)

        def do_POST(self):
            row = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            row.update(temperature=device.temperature(), device=device.device)
            with rows_path.open("a") as fh:
                fh.write(json.dumps(row) + "\n")
            gpu = [r for r in row["reads"] if r["how"] != "planes" and "distinct" in r]
            said = row.get("error") or row.get("decodeError") or (f"WebGPU distinct {min(r['distinct'] for r in gpu)}-{max(r['distinct'] for r in gpu)}"
                                                                  if gpu else "no WebGPU read")
            print(f"  open {row['seq']}: {row['clip']} {row['accel']}: {said}", flush=True)
            self.reply(b"{}", "application/json")
            ended.set()

    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        if not visit(device, urls(rounds, mutate), ended):
            sys.exit(f"stopped: no row from the page in {WAIT_S} s; {rows_path} holds what landed")
    finally:
        server.shutdown()
        device.leave()


def urls(rounds, mutate):
    """Each round every clip under both preferences, the clips in a Williams row and the preferences alternating."""
    opens = [(r, c, a) for r in range(rounds) for i, c in enumerate(order(CLIPS, r)) for a in (ACCELS if (r + i) % 2 == 0 else ACCELS[::-1])]
    return [f"http://127.0.0.1:{PORT}/gpu_depth.html?" + urlencode(dict(clip=c, depth=d, accel=a, round=r, seq=i, mutate=int(mutate)))
            for i, (r, (c, d), a) in enumerate(opens)]


def verdict(rows, log_lines):
    """Per clip, preference, decoder kind and read: the frames read, and the fewest and most levels kept."""
    cells = defaultdict(lambda: dict(frames=0, exactFrames=0, distinct=[], worstCodes=0.0, falls=0, notGrey=0, errors=[], skipped=[]))
    for row in rows:
        names = decoders(log_lines, row.get("startMs", 0), row.get("endMs", 0)) if log_lines else set()
        kind = "hardware" if hardware_run(names) else "software" if names else "unnamed"
        base = (row["clip"], row["accel"], kind)
        if row.get("error") or row.get("decodeError"):
            cells[base + ("decode",)]["errors"].append(row.get("error") or row.get("decodeError"))
        for r in row["reads"]:
            c = cells[base + (r["how"],)]
            if "error" in r or "skipped" in r:
                c["errors" if "error" in r else "skipped"].append(r.get("error") or r.get("skipped"))
                continue
            c["frames"] += 1
            c["exactFrames"] += r["exact"] == r["of"]
            c["distinct"].append(r["distinct"])
            c["worstCodes"] = max(c["worstCodes"], r["worstCodes"])
            c["falls"] += r["falls"]
            c["notGrey"] += not r["grey"]
            c["of"] = r["of"]
            c["formats"] = sorted(set(c.get("formats", [])) | {r["format"]})
    out = {}
    for key, c in cells.items():
        d = c.pop("distinct")
        c.update(distinctLow=min(d, default=None), distinctHigh=max(d, default=None), worstCodes=round(c["worstCodes"], 3),
                 errors=sorted(set(c["errors"])), skipped=sorted(set(c["skipped"])))
        out[" ".join(key)] = c
    return out


def control(summary):
    """The planes read of every software frame must hold every level exactly; a planted shift of one level must break it."""
    planes = [c for k, c in summary.items() if k.endswith(" planes") and c["frames"]]
    return bool(planes) and all(c["exactFrames"] == c["frames"] and c["distinctLow"] == c["of"] for c in planes)


def read(out_dir, planted):
    rows = [json.loads(line) for line in (out_dir / "rows.jsonl").read_text().splitlines()]
    log = out_dir / "logcat.txt"
    log_lines = log.read_text(errors="replace").splitlines() if log.exists() else []
    summary = dict(device=rows[0].get("device"), adapter=rows[0].get("adapter"), userAgent=rows[0].get("userAgent"),
                   opens=len(rows), cells=verdict(rows, log_lines))
    summary["control"] = control(summary["cells"])
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    for key, c in summary["cells"].items():
        got = f"levels {c['distinctLow']}-{c['distinctHigh']} of {c.get('of')}, exact frames {c['exactFrames']}/{c['frames']}, worst {c['worstCodes']} codes, falls {c['falls']}, not grey {c['notGrey']}" if c["frames"] else ""
        print(f"{key:48} {got} {'; '.join(c['errors'] + c['skipped'])[:160]}")
    print(f"planes control {'held' if summary['control'] else 'FAILED'}")
    sys.exit(0 if summary["control"] != planted else 1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("device", choices=("phone", "dry"))
    r.add_argument("clips", type=Path)
    r.add_argument("out", type=Path)
    r.add_argument("--rounds", type=int, default=1)
    r.add_argument("--mutate", action="store_true")
    s = sub.add_parser("read")
    s.add_argument("out", type=Path)
    s.add_argument("--planted", action="store_true")
    a = p.parse_args()
    if a.cmd == "run":
        run(a.device, a.clips, a.out, a.rounds, a.mutate)
    else:
        read(a.out, a.planted)


if __name__ == "__main__":
    main()
