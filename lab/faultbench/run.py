#!/usr/bin/env python3
"""One fault for one frame, per decoder path and engine, and what the check, the second decode and the page do:
a sample flipped on the first decode (`sample`) or on every decode (`sample-always`), the decoder given half the
frame's coded bytes (`truncate`), and a decode that never returns (`hang`); `none` is the control. The fault lives in
lab/faultbench/decode/, which wraps the product's codec modules and runs the product's decoder.js unchanged.
lab/faultbench/README.md

    lab/faultbench/run.py --firefox FIREFOX [--chrome CHROME] [--rounds 1] --out rows.jsonl
    lab/faultbench/run.py --summary rows.jsonl
    lab/faultbench/run.py --viewer [--rounds 1] --out rows.jsonl   # cells 3, 6 and 12 in the product's viewer, by visit.mjs
"""
import argparse
import http.server
import json
import os
import shutil
import signal
import socket
import subprocess
import tempfile
import threading
import urllib.parse

import xxhash

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORK = os.path.join(ROOT, "lab/.av1-work/faultbench")
FAULTS = ["none", "sample", "sample-always", "truncate", "hang", "flip-coded", "hang-damaged", "throw"]
PATHS = {"htj2k": ("htj2k", "on"), "dav1d": ("av1", "off"), "webcodecs": ("av1", "on")}
AT = 2
HTJ2K = ["client/contract/frames/grey-16"] * 6
AV1 = [f"client/contract/av1/payloads/optimized/{n}" for n in ("g8", "g10", "s11", "s13", "c8", "g9")]


def free_udp():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def series(name, bases, codec, ext):
    d = os.path.join(WORK, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    digests, coded = [], []
    for i, base in enumerate(bases):
        frame = os.path.join(ROOT, f"{base}.{'j2c' if ext == 'htj2k' else 'av1'}")
        os.symlink(frame, os.path.join(d, f"{i:03}.{ext}"))
        digests.append(open(os.path.join(ROOT, f"{base}.xxh3")).read().strip())
        coded.append(xxhash.xxh3_64_hexdigest(open(frame, "rb").read()))
    with open(os.path.join(d, "coded.json"), "w") as f:
        json.dump(coded, f)
    meta = {"frameCount": len(bases), "seriesLabel": name, "digests": {"algorithm": "xxh3-64", "frames": digests}}
    if codec == "av1":
        meta["codec"] = "av1"
    with open(os.path.join(d, "metadata.json"), "w") as f:
        json.dump(meta, f)
    subprocess.run([os.path.join(ROOT, "target/release/pack-series"), "--metadata", f"{d}/metadata.json", "--frames", d,
                    "--output", f"{d}/series.sbnd"], check=True, capture_output=True)
    return d


def start_server(d, tmp):
    port = free_udp()
    srv = subprocess.Popen([os.path.join(ROOT, "target/release/series-server"), "--port", str(port), "--bind", "127.0.0.1",
                            "--series", f"{d}/series.sbnd", "--cert-pem", f"{tmp}/cert.pem", "--key-pem", f"{tmp}/key.pem"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    banner = ""
    for line in srv.stdout:
        banner += line
        if line.startswith("transport="):
            break
    threading.Thread(target=lambda: [None for _ in srv.stdout], daemon=True).start()
    cert = banner.split("cert_sha256=")[1].split()[0]
    return srv, f"https://127.0.0.1:{port}/", cert


class Collector:
    def __init__(self):
        self.result, self.got = {}, threading.Event()
        me = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                me.result = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                me.got.set()
                self.send_response(200)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()

            def log_message(self, *a):
                pass

        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}/"


def launch(engine, binary, url, profile):
    if engine == "firefox":
        with open(os.path.join(profile, "user.js"), "w") as f:
            f.write('user_pref("browser.shell.checkDefaultBrowser", false);\n')
        cmd = [binary, "--headless", "--no-remote", "--profile", profile, url]
    else:
        cmd = [binary, "--headless=new", "--no-sandbox", "--no-first-run", f"--user-data-dir={profile}", url]
    return subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
                            env={**os.environ, "MOZ_CRASHREPORTER_DISABLE": "1"})


def run(args):
    tmp = tempfile.mkdtemp(prefix="faultbench-")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1",
                    "-keyout", f"{tmp}/key.pem", "-out", f"{tmp}/cert.pem", "-days", "2", "-nodes",
                    "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"],
                   check=True, capture_output=True)
    dirs = {"htj2k": series("htj2k", HTJ2K, "htj2k", "htj2k"), "av1": series("av1", AV1, "av1", "av1")}
    servers = {k: start_server(d, tmp) for k, d in dirs.items()}
    static_log = open(f"{tmp}/static.log", "w+")
    static = subprocess.Popen(["python3", os.path.join(ROOT, "server/dev-server.py"), "--port", "0"], cwd=ROOT,
                              stdout=static_log, stderr=subprocess.STDOUT)
    while "port=" not in open(f"{tmp}/static.log").read():
        threading.Event().wait(0.1)
    port = open(f"{tmp}/static.log").read().split("port=")[1].split()[0]
    collector = Collector()
    engines = [("chromium", args.chrome)] + ([("firefox", args.firefox)] if args.firefox else [])
    try:
        for rnd in range(args.rounds):
            for engine, binary in engines:
                for path, (codec, webcodecs) in [(p, PATHS[p]) for p in args.paths.split(",")]:
                    for fault, arm in [(f, a) for f in args.faults.split(",") for a in args.arms.split(",")]:
                        _, wt, cert = servers[codec]
                        collector.result, _ = {}, collector.got.clear()
                        profile = tempfile.mkdtemp(dir=tmp)
                        url = (f"http://127.0.0.1:{port}/lab/faultbench/index.html?dir=/{os.path.relpath(dirs[codec], ROOT)}"
                               f"&fault={fault}&at={AT}&webcodecs={webcodecs}&arm={arm}&wt={wt}&hash={cert}&quiet={args.quiet_ms}"
                               f"&post={collector.url}")
                        browser = launch(engine, binary, url, profile)
                        collector.got.wait(90)
                        os.killpg(browser.pid, signal.SIGKILL)
                        browser.wait()
                        row = {"round": rnd, "engine": engine, "path": path, "fault": fault, "arm": arm, **collector.result}
                        if not collector.result:
                            row["error"] = "no result in 90 s"
                        with open(args.out, "a") as f:
                            f.write(json.dumps(row) + "\n")
                        print(line(row), flush=True)
    finally:
        static.kill()
        for srv, _, _ in servers.values():
            srv.kill()
        shutil.rmtree(tmp, ignore_errors=True)


# Cell 3: one digit of each display parameter, and of frame 0's digest; the window spans the 16-bit range.
DISPLAY = {"rescale": {"slope": 1, "intercept": 0}, "window": {"center": [32768], "width": [65536]},
           "photometric": "MONOCHROME2", "bitsStored": 16, "width": 160, "height": 160}
DAMAGE = {"slope": ("rescale", {"slope": 4, "intercept": 0}), "centre": ("window", {"center": [38768], "width": [65536]}),
          "bits": ("bitsStored", 18), "photometric": ("photometric", "MONOCHROME1")}
# Cells 6 and 12: onto frame 2, then 20 steps off it and back.
STEPS = ",".join(["ArrowRight"] * 2 + ["ArrowLeft", "ArrowRight"] * 10)
VISITS = [("3", v, "none", 1, "") for v in ["base", *DAMAGE, "digest"]] + [
    (cell, meta, fault, fill, STEPS) for cell, meta, fault in [("6", "base", "sample-always"), ("6", "nodigest", "none"),
                                                               ("12", "base", "throw"), ("12", "base", "hang")]
    for fill in (1, 0)] + [
    # Each frame its own window, so a slice's picture tells which frame it is: what a reader sees while frame 2 is owed.
    ("12", "distinct", fault, fill, STEPS) for fault in ("hang", "throw") for fill in (1, 0)]


def metadata_variants(d):
    meta = {**json.load(open(f"{d}/metadata.json")), **DISPLAY}
    variants = {"base": meta, **{k: {**meta, key: v} for k, (key, v) in DAMAGE.items()}}
    frames = meta["digests"]["frames"]
    flipped = ("0" if frames[0][0] != "0" else "1") + frames[0][1:]
    variants["digest"] = {**meta, "digests": {**meta["digests"], "frames": [flipped, *frames[1:]]}}
    variants["nodigest"] = {**meta, "digests": {**meta["digests"], "frames": [*frames[:AT], None, *frames[AT + 1:]]}}
    variants["distinct"] = {**meta, "perFrame": {"window": [{"center": [16384 + 8192 * i], "width": [65536]} for i in range(len(frames))]}}
    for k, m in variants.items():
        with open(f"{d}/metadata-{k}.json", "w") as f:
            json.dump(m, f)


def viewer(args):
    tmp = tempfile.mkdtemp(prefix="faultbench-")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1",
                    "-keyout", f"{tmp}/key.pem", "-out", f"{tmp}/cert.pem", "-days", "2", "-nodes",
                    "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"],
                   check=True, capture_output=True)
    d = series("viewer", HTJ2K, "htj2k", "htj2k")
    metadata_variants(d)
    srv, wt, cert = start_server(d, tmp)
    static_log = open(f"{tmp}/static.log", "w+")
    static = subprocess.Popen(["python3", os.path.join(ROOT, "server/dev-server.py"), "--port", "0"], cwd=ROOT,
                              stdout=static_log, stderr=subprocess.STDOUT)
    while "port=" not in open(f"{tmp}/static.log").read():
        threading.Event().wait(0.1)
    port = open(f"{tmp}/static.log").read().split("port=")[1].split()[0]
    try:
        for rnd in range(args.rounds):
            # Rotated per round, never in blocks: page-runs.md §6.
            visits = [v for v in VISITS if v[0] in args.cells.split(",")]
            for cell, meta, fault, fill, steps in visits[rnd % len(visits):] + visits[:rnd % len(visits)]:
                at = 0 if cell == "3" else AT
                worker = f"/lab/faultbench/decode/decoder.js?fault={fault}&at={at}&webcodecs=on&post=POSTURL"
                url = (f"http://127.0.0.1:{port}/client/viewer/index.html?wt={wt}&hash={cert}"
                       f"&metadata=/{os.path.relpath(d, ROOT)}/metadata-{meta}.json&fill={fill}"
                       f"&opts={urllib.parse.quote(json.dumps({'decoderWorker': worker}))}")
                out = subprocess.run(["node", os.path.join(HERE, "visit.mjs"), url, steps], capture_output=True, text=True,
                                     env={**os.environ, "CHROME_PATH": args.chrome}, timeout=300)
                row = {"round": rnd, "cell": cell, "metadata": meta, "fault": fault, "fill": fill}
                try:
                    row.update(json.loads(out.stdout.strip().splitlines()[-1]))
                except (IndexError, json.JSONDecodeError):
                    row["error"] = out.stderr[-600:]
                with open(args.out, "a") as f:
                    f.write(json.dumps(row) + "\n")
                first = row.get("reads", [{}])[0]
                print(f"round {rnd} cell {cell} {meta} {fault} fill={fill}: decodes {len(row.get('decodes', []))}, "
                      f"open: mark {first.get('mark')!r} lit {first.get('lit')} picture {first.get('picture')} {row.get('error', '')[:200]}",
                      flush=True)
    finally:
        static.kill()
        srv.kill()
        shutil.rmtree(tmp, ignore_errors=True)


def line(row):
    if not row.get("ok"):
        return f"{row['engine']} {row['path']} {row['fault']}: ERROR {row.get('error')}"
    frames, failed, missing = row["frames"], row["failed"], row["missing"]
    at = frames.get(str(AT))
    if at:
        what = f"delivered exact={at['exact']} path={at['path']}" + (f" at {at['ms']} ms" if "ms" in at else "")
        what += f" rescued from {at['mismatchOn']}" if at["mismatchOn"] else ""
        if at["reason"]:
            what += f" ({at['reason'][:90]})"
    elif str(AT) in failed:
        why = failed[str(AT)]
        what = f"failed by name after {why['ms']} ms: {why['reason'][:90]}" if isinstance(why, dict) else f"failed by name: {why[:90]}"
    else:
        what = "never arrived, no failure"
    others = [i for i in range(len(frames) + len(failed) + len(missing)) if i != AT]
    exact = sum(1 for i in others if frames.get(str(i), {}).get("exact") is True)
    return (f"{row['engine']} {row['path']} {row['fault']}: frame {AT} {what}; others {exact}/{len(others)} exact,"
            f" missing {[m for m in missing if m != AT]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chrome", default=os.environ.get("CHROME_PATH", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome"))
    ap.add_argument("--firefox")
    ap.add_argument("--rounds", type=int, default=1)
    ap.add_argument("--paths", default=",".join(PATHS))
    ap.add_argument("--faults", default=",".join(FAULTS[:5]))
    # today: the frame check alone; coded: the coded bytes hashed before every decode (cells 1 and 2, not built)
    ap.add_argument("--arms", default="today")
    # Past two of the downloader's decode deadlines, so a hung frame is seen to fail.
    ap.add_argument("--quiet-ms", type=int, default=30000)
    ap.add_argument("--out", default="rows.jsonl")
    ap.add_argument("--summary")
    ap.add_argument("--viewer", action="store_true")
    ap.add_argument("--cells", default="3,6,12")
    args = ap.parse_args()
    if args.viewer:
        return viewer(args)
    if args.summary:
        for r in map(json.loads, open(args.summary)):
            print(line(r))
        return
    run(args)


if __name__ == "__main__":
    main()
