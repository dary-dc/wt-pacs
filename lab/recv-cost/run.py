#!/usr/bin/env python3
"""Receive CPU per 10^6 B and the fill's ceiling, Chrome against a quinn client at its best, on Linux, macOS or
Windows. Arms run in a Williams order inside each (cell, round); every frame is checked by SHA-256 against the digest
written when the series was made. docs/native/evidence/computer-receive-cost.md

    lab/recv-cost/run.py make DIR
    lab/recv-cost/run.py run DIR --rounds 7 [--cells ...] [--arms ...] --out rows.jsonl
    lab/recv-cost/run.py summary rows.jsonl
"""
import argparse
import hashlib
import http.server
import json
import os
import re
import shutil
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time

import psutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "lab/scripts"))
from order import order  # noqa: E402

LINUX, MAC = sys.platform.startswith("linux"), sys.platform == "darwin"
EXE = ".exe" if sys.platform == "win32" else ""
CHROME = os.environ.get("CHROME_PATH", "google-chrome")
SERVER = os.path.join(ROOT, f"target/release/series-server{EXE}")
PACK = os.path.join(ROOT, f"target/release/pack-series{EXE}")
NATIVE = {"quinn": os.path.join(ROOT, f"target/release/recv-cost{EXE}"),  # lab/.cargo/config.toml's target-dir
          "quinn-apple": os.path.join(ROOT, f"target/apple-fast/release/recv-cost{EXE}"),
          "quinn-ack10": os.path.join(ROOT, f"target/release/recv-cost{EXE}")}
SESSION_JS = os.path.join(ROOT, "client/transport/ts/dist/session.js")
SERIES = {"f250k": (800, 250_000), "f32k": (800, 32_000)}
CELLS = {  # name: (series, relay arguments or None for loopback)
    "loop-250k": ("f250k", None),
    "loop-32k": ("f32k", None),
    "r20-loss2": ("f32k", ["--rate-kbit", "20000", "--loss", "2"]),
    "r50-loss2": ("f32k", ["--rate-kbit", "50000", "--loss", "2"]),
}
RELAY_COMMON = ["--delay-ms", "20", "--queue-pkts", "200"]
ARMS = ["chrome", "quinn", "quinn-ack10"] if LINUX else ["chrome", "quinn", "quinn-apple"] if MAC else ["chrome", "quinn"]
PIN = {"server": "0", "client": "1-2", "relay": "3"} if LINUX and shutil.which("taskset") else None
PEER_ACK_EVERY = "10"
ANSI = re.compile(r"\x1b\[[0-9;]*m")

PAGE = """<!doctype html><meta charset="utf-8"><script>
const worker = new Worker("/worker.js", { type: "module" });
worker.postMessage(Object.fromEntries(new URLSearchParams(location.search)));
</script>"""

# The product's transport in a dedicated worker, with the downloader's options (client/transport/downloader.js
# openSession: 3 decoders x 2 + 2 wire buffers, a 5 s dial deadline, the whole series as the opening fill).
WORKER = """import { TransportSession } from "/session.js";
const post = (path, r) => fetch(path, { method: "POST", body: JSON.stringify(r) });
self.onmessage = async ({ data }) => {
  const count = Number(data.count);
  try {
    await post("/start", {});
    const t0 = performance.now();
    const frames = new Array(count);
    let got = 0, session = null;
    const whole = new Promise((resolve, reject) => {
      TransportSession.connect(data.wt, data.hash, {
        wireBuffers: 8,
        dialMs: 5000,
        fill: {
          from: 0,
          to: count - 1,
          onFrame: (f) => {
            frames[f.frameIndex] = f.bytes.slice();
            session?.releaseWireBuffer(f.bytes.buffer);
            if (++got === count) resolve();
          },
          onError: (i, reason) => reject(new Error(`frame ${i}: ${reason}`)),
        },
      }).then((s) => { session = s; }, reject);
    });
    await whole;
    const fillMs = performance.now() - t0;
    await post("/end", { fill_ms: fillMs });
    const digests = [];
    for (const f of frames) {
      const d = new Uint8Array(await crypto.subtle.digest("SHA-256", f));
      digests.push(Array.from(d, (b) => b.toString(16).padStart(2, "0")).join(""));
    }
    session.close();
    await post("/result", { ok: true, digests, ua: navigator.userAgent });
  } catch (e) {
    await post("/result", { ok: false, error: String(e) });
  }
};
"""


def pinned(role, cmd):
    return ["taskset", "-c", PIN[role], *cmd] if PIN else cmd


def free_udp():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def make(directory):
    for name, (count, size) in SERIES.items():
        d = os.path.join(directory, name)
        os.makedirs(d, exist_ok=True)
        digests = []
        for i in range(count):
            body = os.urandom(size)
            with open(os.path.join(d, f"{i:03}.htj2k"), "wb") as f:
                f.write(body)
            digests.append(hashlib.sha256(body).hexdigest())
        with open(os.path.join(d, "digests.txt"), "w", newline="\n") as f:
            f.write("\n".join(digests) + "\n")
        with open(os.path.join(d, "metadata.json"), "w") as f:
            json.dump({"frameCount": count, "seriesLabel": name}, f)
        packed = subprocess.run([PACK, "--metadata", os.path.join(d, "metadata.json"), "--frames", d,
                                 "--output", os.path.join(d, f"{name}.sbnd")], capture_output=True, text=True)
        if packed.returncode != 0:
            sys.exit(f"pack-series: {packed.stderr.strip()}")
        print(f"{name}: {count} x {size} B, packed")


def tree(pid):
    try:
        p = psutil.Process(pid)
        return [p, *p.children(recursive=True)]
    except psutil.NoSuchProcess:
        return []


def kind(p):
    try:
        line = " ".join(p.cmdline())
    except (psutil.Error, OSError):
        return "other"
    if "network.mojom.NetworkService" in line:
        return "network"
    if "--type=renderer" in line:
        return "renderer"
    if "--type=gpu-process" in line:
        return "gpu"
    return "other" if "--type=" in line else "browser"


def cpu_ms(pid, by_kind=False):
    """User + system ms of `pid` and its descendants now; with `by_kind`, split as Chrome's processes."""
    out = {}
    for p in tree(pid):
        try:
            t = p.cpu_times()
            if by_kind and "chrom" not in p.name().lower():
                continue
        except (psutil.Error, OSError):
            continue
        k = kind(p) if by_kind else "all"
        out[k] = out.get(k, 0.0) + (t.user + t.system) * 1e3
    return out


class Page:
    def __init__(self):
        self.events, self.got, self.browser = {}, threading.Event(), None
        page = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                path = self.path.split("?")[0]
                if path == "/session.js":
                    body, kind_ = open(SESSION_JS, "rb").read(), "text/javascript"
                elif path == "/worker.js":
                    body, kind_ = WORKER.encode(), "text/javascript"
                elif path == "/":
                    body, kind_ = PAGE.encode(), "text/html"
                else:
                    self.send_response(404)
                    self.end_headers()
                    return
                self.send_response(200)
                self.send_header("Content-Type", kind_)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self):
                data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path in ("/start", "/end") and page.browser is not None:
                    data["cpu"] = cpu_ms(page.browser, by_kind=True)
                    data["server_cpu"] = cpu_ms(page.server)["all"]
                page.events[self.path] = data
                if self.path == "/result":
                    page.got.set()
                self.send_response(204)
                self.end_headers()

            def log_message(self, *a):
                pass

        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


def make_cert(tmp):
    subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1",
                    "-keyout", os.path.join(tmp, "key.pem"), "-out", os.path.join(tmp, "cert.pem"), "-days", "2",
                    "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"],
                   check=True, capture_output=True)
    der = subprocess.run(["openssl", "x509", "-in", os.path.join(tmp, "cert.pem"), "-outform", "DER"],
                         check=True, capture_output=True).stdout
    return hashlib.sha256(der).hexdigest()


def kill_tree(proc):
    for p in reversed(tree(proc.pid)):
        try:
            p.kill()
        except psutil.Error:
            pass
    proc.wait()


def chrome_fill(row, url, cert_hash, count, page, tmp, server):
    page.events.clear()
    page.got.clear()
    page.server = server.pid
    profile = tempfile.mkdtemp(dir=tmp)
    cmd = [CHROME, f"--user-data-dir={profile}", "--no-first-run", "--no-default-browser-check",
           f"http://127.0.0.1:{page.httpd.server_address[1]}/?wt={url}&hash={cert_hash}&count={count}"]
    if LINUX and os.geteuid() == 0:
        cmd.insert(1, "--no-sandbox")  # a root container only, never a runner
    if LINUX:
        cmd = ["xvfb-run", "-a", *cmd]
    browser = subprocess.Popen(pinned("client", cmd), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    page.browser = browser.pid
    page.got.wait(900)
    page.browser = None
    kill_tree(browser)
    shutil.rmtree(profile, ignore_errors=True)
    result = page.events.get("/result", {"ok": False, "error": "no result in 900 s"})
    start, end = page.events.get("/start"), page.events.get("/end")
    if not (result.get("ok") and start and end):
        row["error"] = result.get("error") or "no start or end mark"
        return None, None
    cpu = {k: end["cpu"].get(k, 0.0) - start["cpu"].get(k, 0.0) for k in set(start["cpu"]) | set(end["cpu"])}
    row.update(fill_ms=round(end["fill_ms"], 1), client_cpu_ms=round(sum(cpu.values()), 1),
               cpu_by_process={k: round(v, 1) for k, v in sorted(cpu.items())}, frames=len(result["digests"]),
               ua=result.get("ua"))
    row["server_cpu_ms"] = round(end["server_cpu"] - start["server_cpu"], 1)
    return result["digests"], None


def native_fill(row, arm, url, digests_path, server):
    client = subprocess.Popen(pinned("client", [NATIVE[arm], "--url", url, "--digests", digests_path]),
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    marks = {}
    try:
        for name in ("start", "end"):
            line = client.stdout.readline().strip()
            if line != name:
                break
            marks[name] = (cpu_ms(client.pid)["all"], cpu_ms(server.pid)["all"])
            client.stdin.write("\n")
            client.stdin.flush()
        out, err = client.communicate(timeout=900)
    except subprocess.TimeoutExpired:
        kill_tree(client)
        out, err = "", "timed out"
    if client.returncode != 0 or len(marks) != 2:
        row["error"] = (err or "").strip()[-400:] or f"exit {client.returncode}"
        return
    row.update(json.loads(out.strip().splitlines()[-1]))
    row["client_cpu_ms"] = round(marks["end"][0] - marks["start"][0], 1)
    row["server_cpu_ms"] = round(marks["end"][1] - marks["start"][1], 1)


def visit(arm, cell, rnd, series_dir, tmp, cert_hash, page):
    series_name, relay_args = CELLS[cell]
    d = os.path.join(series_dir, series_name)
    digests_path = os.path.join(d, "digests.txt")
    digests = open(digests_path).read().split()
    port = free_udp()
    flags = ["--port", str(port), "--bind", "127.0.0.1", "--series", os.path.join(d, f"{series_name}.sbnd"),
             "--cert-pem", os.path.join(tmp, "cert.pem"), "--key-pem", os.path.join(tmp, "key.pem")]
    tuning = (["--congestion", "cubic-restart"] if relay_args is not None else []) + \
        (["--peer-ack-every", PEER_ACK_EVERY] if arm == "quinn-ack10" else [])
    flags += tuning
    server = subprocess.Popen(pinned("server", [SERVER, *flags]), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              text=True)
    banner = []
    for line in server.stdout:
        banner.append(line.strip())
        if line.startswith("transport="):
            break
    if server.poll() is not None:
        sys.exit(f"series-server exited {server.returncode}: {' '.join(flags)}")
    paths = []
    threading.Thread(target=lambda: [paths.append(ANSI.sub("", ln).strip()) for ln in server.stdout
                                     if "session path" in ln], daemon=True).start()
    relay, target = None, port
    if relay_args is not None:
        target = free_udp()
        relay = subprocess.Popen(pinned("relay", [sys.executable, os.path.join(ROOT, "lab/scripts/link_impair.py"),
                                                  "--udp", f"{target}:{port}", "--seed", str(rnd),
                                                  *RELAY_COMMON, *relay_args]),
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        relay.stdout.readline()
    url = f"https://127.0.0.1:{target}/"
    row = {"round": rnd, "cell": cell, "arm": arm, "platform": sys.platform, "relay": relay_args and RELAY_COMMON + relay_args,
           "server_flags": tuning}
    if arm == "chrome":
        got, _ = chrome_fill(row, url, cert_hash, len(digests), page, tmp, server)
        if got is not None:
            row["exact"] = sum(a == b for a, b in zip(got, digests))
    else:
        native_fill(row, arm, url, digests_path, server)
    time.sleep(0.2)
    for p in (relay, server):
        if p is not None:
            kill_tree(p)
    row["server_path"] = paths[-1].split("session path", 1)[1].strip() if paths else None
    row["mb"] = round(SERIES[series_name][0] * SERIES[series_name][1] / 1e6, 3)
    if "client_cpu_ms" in row and "fill_ms" in row:
        row["client_ms_per_mb"] = round(row["client_cpu_ms"] / row["mb"], 3)
        row["client_cores"] = round(row["client_cpu_ms"] / row["fill_ms"], 3)
        row["server_cores"] = round(row["server_cpu_ms"] / row["fill_ms"], 3)
        row["mb_per_s"] = round(row["mb"] / row["fill_ms"] * 1e3, 1)
    return row, banner


def run(args):
    page = Page()
    tmp = tempfile.mkdtemp(prefix="recv-cost-")
    cert_hash = make_cert(tmp)
    cells, arms = args.cells.split(","), args.arms.split(",")
    print(json.dumps({"platform": sys.platform, "cores": psutil.cpu_count(), "arms": arms, "cells": cells,
                      "chrome": CHROME, "pin": PIN}), flush=True)
    printed = False
    for rnd in range(args.first_round, args.first_round + args.rounds):
        for cell in cells:
            for arm in order(arms, rnd):
                row, banner = visit(arm, cell, rnd, args.dir, tmp, cert_hash, page)
                row["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                if not printed:
                    print("server:", " ".join(banner), flush=True)
                    printed = True
                with open(args.out, "a") as f:
                    f.write(json.dumps(row) + "\n")
                print(json.dumps({k: row.get(k) for k in ("round", "cell", "arm", "fill_ms", "mb_per_s",
                                                          "client_ms_per_mb", "client_cores", "server_cores", "exact",
                                                          "frames", "gro_segments", "error")}), flush=True)


def summary(paths):
    rows = [json.loads(line) for path in paths for line in open(path) if line.strip()]
    groups = {}
    for r in rows:
        groups.setdefault((r["platform"], r["cell"], r["arm"]), []).append(r)

    def stalls(ok):
        rates = [r["mb_per_s"] for r in ok]
        return sum(x < statistics.median(rates) / 3 for x in rates) if rates else 0

    def stat(v, fmt):
        v = sorted(v)
        return f"{fmt.format(statistics.median(v))} [{fmt.format(v[0])}–{fmt.format(v[-1])}]" if v else "—"

    print("| system | cell | arm | n | exact | client ms per 10⁶ B | 10⁶ B/s | client cores | server cores | network service ms per 10⁶ B | stalls |")
    print("| --- | --- | --- | --: | --: | --: | --: | --: | --: | --: | --: |")
    for (plat, cell, arm), rs in sorted(groups.items()):
        ok = [r for r in rs if "client_ms_per_mb" in r]
        exact = sum(r.get("exact", 0) for r in rs)
        frames = sum(r.get("frames", 0) for r in rs)
        net = [r["cpu_by_process"].get("network", 0) / r["mb"] for r in ok if "cpu_by_process" in r]
        print(f"| {plat} | {cell} | {arm} | {len(ok)}/{len(rs)} | {exact}/{frames} |"
              f" {stat([r['client_ms_per_mb'] for r in ok], '{:.2f}')} | {stat([r['mb_per_s'] for r in ok], '{:.0f}')} |"
              f" {stat([r['client_cores'] for r in ok], '{:.2f}')} | {stat([r['server_cores'] for r in ok], '{:.2f}')} |"
              f" {stat(net, '{:.2f}') if net else '—'} | {stalls(ok)} |")
    print()
    print("| system | cell | arm | Chrome's fill time ÷ the arm's, by round: median [min–max] | rounds Chrome slower |")
    print("| --- | --- | --- | --: | --: |")
    by_round = {}
    for r in rows:
        if "fill_ms" in r and "client_ms_per_mb" in r:
            by_round[(r["platform"], r["cell"], r["round"], r["arm"])] = r["fill_ms"]
    for (plat, cell, arm) in sorted(groups):
        if arm == "chrome":
            continue
        ratios = [by_round[(p, c, rnd, "chrome")] / ms for (p, c, rnd, a), ms in by_round.items()
                  if (p, c, a) == (plat, cell, arm) and (p, c, rnd, "chrome") in by_round]
        if ratios:
            print(f"| {plat} | {cell} | {arm} | {stat(ratios, '{:.3f}')} | {sum(x > 1 for x in ratios)}/{len(ratios)} |")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("dir")
    r = sub.add_parser("run")
    r.add_argument("dir")
    r.add_argument("--rounds", type=int, default=7)
    r.add_argument("--first-round", type=int, default=0)
    r.add_argument("--cells", default="loop-250k,loop-32k,r20-loss2,r50-loss2" if LINUX else "loop-250k,loop-32k")
    r.add_argument("--arms", default=",".join(ARMS))
    r.add_argument("--out", default="rows.jsonl")
    s = sub.add_parser("summary")
    s.add_argument("rows", nargs="+")
    args = ap.parse_args()
    if args.cmd == "make":
        make(args.dir)
    elif args.cmd == "run":
        run(args)
    else:
        summary(args.rows)


if __name__ == "__main__":
    main()
