#!/usr/bin/env python3
"""PR 464's six mutants, re-run on the merged tree (claude/release-ws-switch-merged): each must fail its test.
   python3 -I mutants.py <worktree>   (the worktree's ts node_modules, vendor and wasm pkg in place)"""
import json, os, subprocess, sys
W = sys.argv[1]
env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
CRAFTED = ["node", "client/viewer/crafted.mjs"]
PRODUCT = ["bash", "client/transport/ts/product_test.sh"]
DEV = ["python3", "server/dev-server.test.py"]
MUTANTS = [
    ("M1 the URL ignored", "client/viewer/head.js", 'q.get("client") ?? t.client ?? "ts"', 't.client ?? "ts"', CRAFTED),
    ("M2 ws mapped to the WebTransport bundle", "client/viewer/head.js", 'ws: ["/client/transport/ts/dist/ws-session.js"]', 'ws: ["/client/transport/ts/dist/session.js"]', CRAFTED),
    ("M3 --product without the ws bundle", "client/transport/ts/build.sh",
     'bundle ws-session.ts dist/ws-session.js browser\n# --product', '# --product', PRODUCT),
    ("M4 ts mapped to the ws bundle", "client/viewer/head.js", 'ts: ["/client/transport/ts/dist/session.js"]', 'ts: ["/client/transport/ts/dist/ws-session.js"]', CRAFTED),
    ("M5 entrypoint origin without wss:", "deploy/nginx/entrypoint.sh", "#https://\\1 wss://\\1#", "#https://\\1#", CRAFTED),
    ("M6 dev host policy without wss:", "server/dev-server.py", '("http", "https", "wss")', '("http", "https")', DEV),
]
def run(cmd):
    p = subprocess.run(cmd, cwd=W, env=env, capture_output=True, text=True, timeout=900)
    return p.returncode, (p.stdout + p.stderr).strip().splitlines()[-1:] 
base = {name: run(cmd)[0] for name, cmd in [("crafted", CRAFTED), ("product", PRODUCT), ("dev", DEV)]}
print(json.dumps({"unmutated": base}), flush=True)
for name, f, old, new, cmd in MUTANTS:
    path = os.path.join(W, f); src = open(path).read()
    assert src.count(old) == 1, (name, "anchor not found once")
    open(path, "w").write(src.replace(old, new))
    try:
        if f.endswith("build.sh") and cmd is not PRODUCT: pass
        code, tail = run(cmd)
    finally:
        open(path, "w").write(src)
    print(json.dumps({"mutant": name, "exit": code, "killed": code != 0, "last": tail}), flush=True)
