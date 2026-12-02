"""Serves the checkout on loopback, opens the probe in a headless Chrome with a throwaway profile, prints its rows."""
import json, os, shutil, subprocess, sys, threading
from collections import defaultdict
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
got, done = {}, threading.Event()
class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(self, *a): pass
    def end_headers(self):
        for k, v in (("Cross-Origin-Opener-Policy", "same-origin"), ("Cross-Origin-Embedder-Policy", "require-corp"), ("Cache-Control", "no-store")): self.send_header(k, v)
        super().end_headers()
    def do_POST(self):
        got.update(json.loads(self.rfile.read(int(self.headers["Content-Length"])))); self.send_response(204); self.end_headers(); done.set()
srv = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
profile = Path.home() / ".var/app/com.google.Chrome/cache/wtpacs-edge-probe"
shutil.rmtree(profile, ignore_errors=True)
cmd = ["flatpak", "run", "com.google.Chrome", "--headless=new", f"--user-data-dir={profile}", "--no-first-run", "--password-store=basic", "--ignore-gpu-blocklist", *sys.argv[2:],
       f"http://127.0.0.1:{srv.server_port}/client/paint/edge/probe.html"]
p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, start_new_session=True)
ok = done.wait(90)
subprocess.run(["pkill", "-f", "--", f"--user-data-dir={profile}"]); 
try: p.wait(10)
except Exception: pass
shutil.rmtree(profile, ignore_errors=True)
if not ok: print("no result", p.stderr.read()[-1500:].decode()); sys.exit(2)
Path(sys.argv[1]).write_text(json.dumps(got, indent=1))
print(got["renderer"]); groups = defaultdict(list)
for r in got["out"]:
    if "error" in r: print("ERROR", r["error"]); continue
    groups[r["kind"]].append(r)
for k, rs in groups.items():
    bad = [r for r in rs if r["rows"] or r["cols"]]
    print(f"  {k:26} wrong row or column in {len(bad)}/{len(rs)}; elsewhere max |d| {max(r['worstSmall'] for r in rs)}" + (f"; e.g. {bad[0]['name']}: rows {bad[0]['rows']} cols {bad[0]['cols']}" if bad else ""))
