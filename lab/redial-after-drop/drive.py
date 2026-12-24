"""Chrome and Safari by their WebDriver, interleaved: the product's viewer, a reader stepping across a removed address.
docs/transport/evidence/redial-after-a-drop.md §3"""
import argparse
import base64
import json
import os
import random
import subprocess
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

GONE_S = {"none": 3, "removed-3s": 3, "removed-20s": 20}
STEP_MS = 500
PAINT_WAIT_S = 60
DRIVERS = {"chrome": 4444, "safari": 4445}
PAGES = {("chrome", "fix"): "http://127.0.0.1:8765", ("safari", "fix"): "http://127.0.0.1:8766",
         ("chrome", "current"): "http://127.0.0.1:8767", ("safari", "current"): "http://127.0.0.1:8768"}

# The page's own status line, watched: each change of the frame number or of the error it shows, on the host's clock.
WATCH = """
if (window.redialWatch) return true;
const num = document.getElementById("number"), st = document.getElementById("status");
const w = window.redialWatch = { log: [], steps: [], timer: null };
let last = "";
const note = () => {
  const error = (st.textContent.split(" · ").find((p) => p.startsWith("error: ")) ?? "");
  const r = { at: Date.now(), number: num.textContent, error };
  if (r.number + error !== last && w.log.length < 2000) (last = r.number + error, w.log.push(r));
};
for (const el of [num, st]) new MutationObserver(note).observe(el, { childList: true, characterData: true, subtree: true });
note();
return true;
"""
STEP = """
const w = window.redialWatch, num = document.getElementById("number");
const step = () => {
  dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true, cancelable: true }));
  w.steps.push({ at: Date.now(), number: num.textContent });
};
step();
w.timer = setInterval(step, arguments[0]);
"""
LOSSLESS_SHOWN = "return !document.getElementById('lossless').hidden;"
LOSSLESS = "document.getElementById('lossless').click();"
STOP = "clearInterval(window.redialWatch.timer); return document.getElementById('number').textContent;"
PAINTED = "return window.redialWatch.log.find((r) => r.at >= arguments[1] && r.number === arguments[0])?.at ?? null;"  # from the cut: a ride paints before the restore
READ = "return window.redialWatch;"
# The page's own report, as its button saves it, caught before the download: docs/client/evidence/breaks-by-cause.md §2.
REPORT = """
const done = arguments[arguments.length - 1];
URL.createObjectURL = (blob) => (blob.text().then((text) => done({ at: Date.now(), text })), "about:blank");
HTMLAnchorElement.prototype.click = () => {};
document.getElementById("report").click();
"""


def capabilities(browser, spki, netlog):
    if browser == "safari":
        return {"browserName": "safari"}
    return {"browserName": "chrome", "goog:chromeOptions": {"args": [
        f"--ignore-certificate-errors-spki-list={spki}", "--no-first-run", "--no-default-browser-check",
        f"--log-net-log={netlog}", "--net-log-capture-mode=Everything"]}}


def driver_command(browser):
    if browser == "safari":
        return ["safaridriver", "-p", str(DRIVERS["safari"])]
    return [os.path.join(os.environ.get("CHROMEWEBDRIVER", ""), "chromedriver"), f"--port={DRIVERS['chrome']}"]


def call(browser, method, path, body=None):
    req = urllib.request.Request(f"http://127.0.0.1:{DRIVERS[browser]}{path}", method=method,
                                 data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)["value"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path}: {e.code} {e.read().decode()[:400]}") from None


def address(addr, present):
    subprocess.run(["sudo", "ifconfig", "lo0", "alias" if present else "-alias", addr], check=True)


def one_round(a, browser, arm, cut):
    v = call(browser, "POST", "/session", {"capabilities": {"alwaysMatch": capabilities(browser, a.spki, (a.out / f"netlog-{a.order}.json").resolve())}})
    sid = v["sessionId"]
    run = lambda js, *args: call(browser, "POST", f"/session/{sid}/execute/sync", {"script": js, "args": list(args)})
    run_async = lambda js: call(browser, "POST", f"/session/{sid}/execute/async", {"script": js, "args": []})
    row = {"browser": browser, "arm": arm, "version": v["capabilities"].get("browserVersion"), "cut": cut, "openedAt": int(time.time() * 1000), "pair": a.pair}
    removed = False
    try:
        call(browser, "POST", f"/session/{sid}/url", {"url": f"{PAGES[browser, arm]}/?preset=on-demand"})
        first = f"1 / {a.frames}"
        deadline = time.monotonic() + 60
        while run("return document.getElementById('number')?.textContent ?? null") != first:
            if time.monotonic() > deadline:
                return {**row, "error": "frame 1 not painted in 60 s", "status": run("return document.getElementById('status')?.textContent ?? null")}
            time.sleep(0.2)
        # A pair's exact session asks only when the reader presses lossless: once before the cut, once before the restore.
        while a.pair and not run(LOSSLESS_SHOWN):
            if time.monotonic() > deadline:
                return {**row, "error": "no lossless button in 60 s"}
            time.sleep(0.2)
        if a.pair:
            run(LOSSLESS)
            time.sleep(2)
        run(WATCH)
        row["cutAt"] = int(time.time() * 1000)
        if cut != "none":
            address(a.addr, False)
            removed = True
        run(STEP, STEP_MS)
        time.sleep(GONE_S[cut] - a.pair * 0.5)
        if a.pair:
            run(LOSSLESS)
            time.sleep(0.5)
        if removed:
            address(a.addr, True)
            removed = False
        row["restoredAt"] = int(time.time() * 1000)
        row["owed"] = run(STOP).split(" · ")[0]
        deadline = time.monotonic() + PAINT_WAIT_S
        while (painted := run(PAINTED, row["owed"], row["cutAt"])) is None and time.monotonic() < deadline:
            time.sleep(0.2)
        row["paintedAt"] = painted
        row["page"] = run(READ)
        row["status"] = run("return document.getElementById('status').textContent")
        caught = run_async(REPORT)
        report = json.loads(caught["text"])
        row["report"] = {"at": caught["at"], "openMs": report["openMs"], "breaks": report["breaks"], "breaksLeftOut": report["breaksLeftOut"]}
        shot = call(browser, "GET", f"/session/{sid}/screenshot")
        (a.out / f"round-{a.order}-{browser}-{arm}-{cut}.png").write_bytes(base64.b64decode(shot))
        return row
    finally:
        if removed:
            address(a.addr, True)
        row["closedAt"] = int(time.time() * 1000)
        try:
            call(browser, "DELETE", f"/session/{sid}")
        except RuntimeError as e:  # the round's reads stay; its cleanup's failure is noted on it
            row["cleanup"] = str(e)[:200]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--addr", required=True, help="the lo0 alias the page dials")
    p.add_argument("--spki", default="", help="the leaf's SPKI SHA-256, base64, for Chrome's QUIC")
    p.add_argument("--frames", type=int, default=80)
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--seed", type=int, default=1223)
    p.add_argument("--cuts", default=",".join(GONE_S))
    p.add_argument("--browsers", default=",".join(DRIVERS))
    p.add_argument("--pair", action="store_true", help="run.sh's PAIR=1: the reader presses lossless before the cut and the restore")
    p.add_argument("--arms", default="fix", help="fix: this tree's page; current: the page before the fix (run.sh)")
    a = p.parse_args()
    browsers = a.browsers.split(",")
    order = [(b, arm, cut, r) for r in range(a.rounds) for b in browsers for arm in a.arms.split(",") for cut in a.cuts.split(",")]
    random.Random(a.seed).shuffle(order)
    drivers = [subprocess.Popen(driver_command(b)) for b in browsers]
    try:
        time.sleep(3)
        with (a.out / "rows.jsonl").open("a") as rows:
            for k, (browser, arm, cut, r) in enumerate(order):
                a.order = k
                try:
                    row = one_round(a, browser, arm, cut)
                except Exception as e:  # a driver failure is a row too, never a lost round
                    row = {"browser": browser, "arm": arm, "cut": cut, "error": f"driver: {e}"}
                rows.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "order": k, "round": r, **row}) + "\n")
                rows.flush()
                wait = row.get("paintedAt") and row["paintedAt"] - row["restoredAt"]
                print(f"round {k}: {browser} {arm} {cut} owed={row.get('owed')} painted R+{wait} ms {row.get('error', '')}", flush=True)
    finally:
        for d in drivers:
            d.terminate()


if __name__ == "__main__":
    main()
