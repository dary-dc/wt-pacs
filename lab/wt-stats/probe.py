#!/usr/bin/env python3
"""What each engine's WebTransport getStats() returns: at the session's ready, then after each of the series' frames.
docs/client/evidence/preview-vs-preview.md §13.3.

    lab/wt-stats/probe.py NAME=BROWSER [NAME=BROWSER ...] [--flags NAME=ARGS] [--server PATH] [--json OUT]
"""
import argparse
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import http.server

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from wtcompat import make_cert, launch, version_of  # noqa: E402

PAGE = """<!doctype html><meta charset="utf-8"><script type="module">
const q = new URLSearchParams(location.search);
const hash = Uint8Array.from(q.get("hash").match(/../g), (h) => parseInt(h, 16));
setTimeout(() => post({ ...out, error: "page timed out at 20 s" }), 20000);
const post = (r) => fetch("/result", { method: "POST", body: JSON.stringify(r) });
const out = { getStats: typeof WebTransport?.prototype?.getStats, samples: [] };
const flat = (s) => Object.fromEntries(Object.entries(s).map(([k, v]) => [k, v && typeof v === "object" ? { ...v } : v]));
const sample = async (wt, at) => {
  if (out.getStats !== "function") return;
  try { out.samples.push({ at, ms: performance.now(), stats: flat(await wt.getStats()) }); }
  catch (e) { out.samples.push({ at, error: String(e) }); }
};
try {
  const t0 = performance.now();
  const wt = new WebTransport(q.get("wt"), { serverCertificateHashes: [{ algorithm: "sha-256", value: hash }] });
  await wt.ready;
  out.readyMs = performance.now() - t0;
  await sample(wt, "ready");
  const control = await wt.createBidirectionalStream();
  const writer = control.writable.getWriter();
  let reader = null;
  let bytes = new Uint8Array(0);
  for (let frame = 0; frame < Number(q.get("frames")); frame++) {
    const ask = new TextEncoder().encode(JSON.stringify({ op: "request_frame", frame }));
    const message = new Uint8Array(4 + ask.length);
    new DataView(message.buffer).setUint32(0, ask.length, true);
    message.set(ask, 4);
    await writer.write(message);
    reader ??= (await wt.incomingUnidirectionalStreams.getReader().read()).value.getReader();
    while (bytes.length < 4 || bytes.length < 4 + new DataView(bytes.buffer).getUint32(0)) {
      const { value, done } = await reader.read();
      if (done) throw new Error(`frame ${frame}: the stream ended`);
      bytes = new Uint8Array([...bytes, ...value]);
    }
    const envelope = 4 + new DataView(bytes.buffer).getUint32(0);
    bytes = bytes.slice(envelope);
    await sample(wt, `frame ${frame}, ${envelope} B`);
  }
  wt.close();
} catch (e) { out.error = String(e); }
await post(out);
</script>"""


def serve(result, got):
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            result.update(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            got.set()
            self.send_response(204)
            self.end_headers()

        def log_message(self, *a):
            pass

    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("browsers", nargs="+")
    ap.add_argument("--server", default=os.path.join(os.environ.get("CARGO_TARGET_DIR", os.path.join(ROOT, "target")),
                                                     "release/series-server"))
    ap.add_argument("--series", default=os.path.join(ROOT, "fixtures/us_cine_smoke/us_cine_smoke.sbnd"))
    ap.add_argument("--frames", type=int, default=3)
    ap.add_argument("--flags", action="append", default=[])
    ap.add_argument("--json")
    args = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="wt-stats-")
    cert_hash = make_cert(tmp)
    flags = {k: v.split() for k, v in (f.split("=", 1) for f in args.flags)}
    rows = []
    for spec in args.browsers:
        name, binary = spec.split("=", 1)
        result, got = {}, threading.Event()
        httpd = serve(result, got)
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()
        server = subprocess.Popen([args.server, "--port", str(port), "--bind", "127.0.0.1", "--series", args.series,
                                   "--cert-pem", f"{tmp}/cert.pem", "--key-pem", f"{tmp}/key.pem"],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        for line in server.stdout:
            if line.startswith("transport="):
                break
        profile = tempfile.mkdtemp(dir=tmp)
        url = (f"http://127.0.0.1:{httpd.server_address[1]}/?wt=https://127.0.0.1:{port}/"
               f"&hash={cert_hash}&frames={args.frames}")
        browser = launch(binary, url, profile, f"{profile}.keys", flags.get(name, []))
        if not got.wait(60):
            result["error"] = "no result in 60 s"
        os.killpg(browser.pid, signal.SIGKILL)
        browser.wait()
        server.kill()
        server.wait()
        httpd.shutdown()
        rows.append({"name": name, "version": version_of(binary), "flags": flags.get(name, []), **result})
        print(json.dumps(rows[-1]))
    if args.json:
        with open(args.json, "w") as f:
            json.dump(rows, f, indent=1)


if __name__ == "__main__":
    main()
