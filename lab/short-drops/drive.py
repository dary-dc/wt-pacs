"""One browser by its WebDriver: rounds of (arm, cut) in a seeded order across a removed address or a dropping filter.
docs/transport/evidence/short-drops.md §Protocol"""
import argparse
import json
import os
import random
import subprocess
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROUND_S = 90
CUTS = {"none": (None, 0), "removed-3s": ("removed", 3), "removed-20s": ("removed", 20), "dropped-3s": ("dropped", 3)}
ARMS = ("wt", "ws", "h3")
DRIVER = "http://127.0.0.1:4444"
HERE = Path(__file__).resolve().parent


def capabilities(browser, addr, spki):
    if browser == "safari":
        return {"browserName": "safari"}
    if browser == "chrome":
        return {"browserName": "chrome", "goog:chromeOptions": {"args": [
            f"--origin-to-force-quic-on={addr}:4434", f"--ignore-certificate-errors-spki-list={spki}",
            "--no-first-run", "--no-default-browser-check"]}}
    return {"browserName": "firefox", "moz:firefoxOptions": {"prefs": {
        "security.enterprise_roots.enabled": True,
        "network.http.http3.disable_when_third_party_roots_found": False,
        "network.http.http3.alt-svc-mapping-for-testing": f"{addr};h3=:4434"}}}


def driver_command(browser):
    if browser == "safari":
        return ["safaridriver", "-p", "4444"]
    if browser == "chrome":
        return [os.path.join(os.environ.get("CHROMEWEBDRIVER", ""), "chromedriver"), "--port=4444"]
    return [os.path.join(os.environ.get("GECKOWEBDRIVER", ""), "geckodriver"), "--port", "4444"]


def call(method, path, body=None):
    req = urllib.request.Request(DRIVER + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)["value"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path}: {e.code} {e.read().decode()[:400]}") from None


def path(how, addr, present):
    if how == "removed":
        subprocess.run(["sudo", "ifconfig", "lo0", "alias" if present else "-alias", addr], check=True)
    else:
        subprocess.run(["sudo", "pfctl", "-q", "-F", "states", "-f", str(HERE / ("pass.conf" if present else "drop.conf"))], check=True)


def poll(sid, js, until_s):
    deadline = time.monotonic() + until_s
    while time.monotonic() < deadline:
        got = call("POST", f"/session/{sid}/execute/sync", {"script": js, "args": []})
        if got:
            return got
        time.sleep(0.1)
    return None


def one_round(a, arm, cut):
    v = call("POST", "/session", {"capabilities": {"alwaysMatch": capabilities(a.browser, a.addr, a.spki)}})
    sid, version = v["sessionId"], v["capabilities"].get("browserVersion")
    how, gone_s = CUTS[cut]
    row = {"browser": a.browser, "version": version, "arm": arm, "cut": cut, "quiet": a.quiet}
    try:
        call("POST", f"/session/{sid}/url", {"url": f"{a.base}/lab/short-drops/page.html?arm={arm}{'&quiet' if a.quiet else ''}"})
        if not poll(sid, "const d = document.documentElement.dataset; return d.armed ?? d.roundResult ?? null", 30):
            return {**row, "error": "not armed in 30 s"}
        row["removedAt"] = int(time.time() * 1000)
        if how:
            path(how, a.addr, False)
        call("POST", f"/session/{sid}/execute/sync", {"script": "document.documentElement.dataset.cutAt = arguments[0]", "args": [row["removedAt"]]})
        if how:
            time.sleep(gone_s)
            path(how, a.addr, True)
            row["restoredAt"] = int(time.time() * 1000)
            call("POST", f"/session/{sid}/execute/sync", {"script": "document.documentElement.dataset.restoredAt = arguments[0]", "args": [row["restoredAt"]]})
        got = poll(sid, "return document.documentElement.dataset.roundResult ?? null", ROUND_S)
        return {**row, **json.loads(got)} if got else {**row, "error": f"no result in {ROUND_S} s"}
    finally:
        if how and "restoredAt" not in row:
            path(how, a.addr, True)
        call("DELETE", f"/session/{sid}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--browser", choices=("safari", "chrome", "firefox"), required=True)
    p.add_argument("--base", default="http://127.0.0.1:8765")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--addr", required=True, help="the lo0 alias the page dials")
    p.add_argument("--spki", default="", help="the leaf's SPKI SHA-256, base64, for Chrome's QUIC")
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--seed", type=int, default=1223)
    p.add_argument("--cuts", default=",".join(CUTS))
    p.add_argument("--quiet", action="store_true", help="the page sends nothing from the cut until 1 s after the restore")
    a = p.parse_args()
    cuts = [c for c in a.cuts.split(",") if not (a.quiet and c == "none")]
    order = [(arm, cut, r) for r in range(a.rounds) for arm in ARMS for cut in cuts]
    random.Random(a.seed).shuffle(order)
    driver = subprocess.Popen(driver_command(a.browser))
    try:
        time.sleep(3)
        with (a.out / "rows.jsonl").open("a") as rows:
            for k, (arm, cut, r) in enumerate(order):
                try:
                    row = one_round(a, arm, cut)
                except Exception as e:  # a driver failure is a row too, never a lost round
                    row = {"browser": a.browser, "arm": arm, "cut": cut, "quiet": a.quiet, "error": f"driver: {e}"}
                rows.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "order": k, "round": r, **row}) + "\n")
                rows.flush()
                print(f"round {k}: {a.browser} {arm} {cut}{' quiet' if a.quiet else ''} frames={len(row.get('frames', []))} "
                      f"closed={row.get('closed')} {row.get('error', '')}", flush=True)
    finally:
        driver.terminate()


main()
