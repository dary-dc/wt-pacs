"""Safari by safaridriver, over W3C WebDriver with the standard library alone: the rounds, then the viewer.
docs/transport/evidence/safari-session.md §Protocol"""
import argparse
import base64
import json
import random
import subprocess
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

DRIVER = "http://127.0.0.1:4444"
ROUND_S = 900


def call(method, path, body=None):
    req = urllib.request.Request(DRIVER + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)["value"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path}: {e.code} {e.read().decode()[:400]}") from None


def script(sid, js):
    return call("POST", f"/session/{sid}/execute/sync", {"script": js, "args": []})


def new_session():
    v = call("POST", "/session", {"capabilities": {"alwaysMatch": {"browserName": "safari"}}})
    return v["sessionId"], v["capabilities"].get("browserVersion")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def one_round(base, arm):
    sid, version = new_session()
    try:
        call("POST", f"/session/{sid}/url", {"url": f"{base}/lab/safari-session/page.html?arm={arm}"})
        deadline = time.monotonic() + ROUND_S
        while time.monotonic() < deadline:
            got = script(sid, "return globalThis.roundResult ?? null")
            if got:
                return {"safari": version, **json.loads(got)}
            time.sleep(1)
        return {"safari": version, "arm": arm, "error": f"no result in {ROUND_S} s"}
    finally:
        call("DELETE", f"/session/{sid}")


def viewer(base, client, out):
    sid, version = new_session()
    try:
        call("POST", f"/session/{sid}/url", {"url": f"{base}/" + (f"?client={client}" if client else "")})
        time.sleep(20)
        status = script(sid, "return document.getElementById('status')?.textContent ?? null")
        shot = out / f"viewer-{client or 'default'}.png"
        shot.write_bytes(base64.b64decode(call("GET", f"/session/{sid}/screenshot")))
        return {"safari": version, "viewer": client or "default", "status": status, "screenshot": shot.name}
    finally:
        call("DELETE", f"/session/{sid}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="http://127.0.0.1:8765")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--seed", type=int, default=22, help="shuffle the rounds with this seed; omitted by --alternate")
    p.add_argument("--alternate", action="store_true", help="wt ws wt ws ..., and no viewer")
    a = p.parse_args()
    order = [(arm, r) for r in range(a.rounds) for arm in ("wt", "ws")]
    if not a.alternate:
        random.Random(a.seed).shuffle(order)
    driver = subprocess.Popen(["safaridriver", "-p", "4444"])
    try:
        time.sleep(3)
        with (a.out / "rows.jsonl").open("a") as rows:
            for k, (arm, r) in enumerate(order):
                try:
                    row = one_round(a.base, arm)
                except Exception as e:  # a driver failure is a row too, never a lost round
                    row = {"arm": arm, "error": f"driver: {e}"}
                rows.write(json.dumps({"at": now(), "order": k, "round": r, **row}) + "\n")
                rows.flush()
                print(f"round {k}: {arm} {row.get('dial')} frames={len(row.get('frames', []))} {row.get('error', '')}", flush=True)
            for client in () if a.alternate else (None, "ws"):
                try:
                    row = viewer(a.base, client, a.out)
                except Exception as e:
                    row = {"viewer": client or "default", "error": f"driver: {e}"}
                rows.write(json.dumps({"at": now(), **row}) + "\n")
                print(f"viewer {client or 'default'}: {row.get('status')} {row.get('error', '')}", flush=True)
    finally:
        driver.terminate()


main()
