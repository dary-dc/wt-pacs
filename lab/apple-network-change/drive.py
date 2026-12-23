"""Safari by safaridriver: rounds of (arm, cut) in a seeded order, the cut made by removing the session's address.
docs/transport/evidence/apple-network-change.md §Protocol"""
import argparse
import json
import random
import subprocess
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROUND_S = 90
CUTS = {"none": None, "blip": 3, "lost": 20}  # seconds the address is gone
QUIET_CUTS = ("blip", "lost")
DRIVER = "http://127.0.0.1:4444"


def call(method, path, body=None):
    req = urllib.request.Request(DRIVER + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)["value"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path}: {e.code} {e.read().decode()[:400]}") from None


def lo0(addr, present):
    subprocess.run(["sudo", "ifconfig", "lo0", "alias" if present else "-alias", addr], check=True)


def poll(sid, js, until_s):
    deadline = time.monotonic() + until_s
    while time.monotonic() < deadline:
        got = call("POST", f"/session/{sid}/execute/sync", {"script": js, "args": []})
        if got:
            return got
        time.sleep(0.1)
    return None


def one_round(base, arm, cut, addr, quiet):
    v = call("POST", "/session", {"capabilities": {"alwaysMatch": {"browserName": "safari"}}})
    sid, version = v["sessionId"], v["capabilities"].get("browserVersion")
    gone_s = CUTS[cut]
    row = {"safari": version, "arm": arm, "cut": cut, "quiet": quiet}
    try:
        call("POST", f"/session/{sid}/url", {"url": f"{base}/lab/apple-network-change/page.html?arm={arm}{'&quiet' if quiet else ''}"})
        if not poll(sid, "return globalThis.armed ?? globalThis.roundResult ?? null", 30):
            return {**row, "error": "not armed in 30 s"}
        row["removedAt"] = int(time.time() * 1000)
        if gone_s:
            lo0(addr, False)
        call("POST", f"/session/{sid}/execute/sync", {"script": "globalThis.cutAt = arguments[0]", "args": [row["removedAt"]]})
        if gone_s:
            time.sleep(gone_s)
            lo0(addr, True)
            row["restoredAt"] = int(time.time() * 1000)
            call("POST", f"/session/{sid}/execute/sync", {"script": "globalThis.restoredAt = arguments[0]", "args": [row["restoredAt"]]})
        got = poll(sid, "return globalThis.roundResult ?? null", ROUND_S)
        return {**row, **json.loads(got)} if got else {**row, "error": f"no result in {ROUND_S} s"}
    finally:
        if gone_s and "restoredAt" not in row:
            lo0(addr, True)
        call("DELETE", f"/session/{sid}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="http://127.0.0.1:8765")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--addr", required=True, help="the lo0 alias the session dials")
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--seed", type=int, default=1222)
    p.add_argument("--quiet", action="store_true", help="the page sends nothing from the cut until 1 s after the restore")
    a = p.parse_args()
    order = [(arm, cut, r) for r in range(a.rounds) for arm in ("wt", "ws") for cut in (QUIET_CUTS if a.quiet else CUTS)]
    random.Random(a.seed).shuffle(order)
    driver = subprocess.Popen(["safaridriver", "-p", "4444"])
    try:
        time.sleep(3)
        with (a.out / "rows.jsonl").open("a") as rows:
            for k, (arm, cut, r) in enumerate(order):
                try:
                    row = one_round(a.base, arm, cut, a.addr, a.quiet)
                except Exception as e:  # a driver failure is a row too, never a lost round
                    row = {"arm": arm, "cut": cut, "error": f"driver: {e}"}
                rows.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "order": k, "round": r, **row}) + "\n")
                rows.flush()
                print(f"round {k}: {arm} {cut} frames={len(row.get('frames', []))} closed={row.get('closed')} {row.get('error', '')}", flush=True)
    finally:
        driver.terminate()


main()
