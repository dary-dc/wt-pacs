"""Safari's hold with none of the product's code in the page: the smallest page, three.js's own example, and §15's
`transferred` stand-in as the positive control, interleaved; Chrome beside. docs/client/evidence/safari-hold-whose-fault.md §3"""
import argparse
import base64
import json
import os
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "safari-draws"))
import draws  # noqa: E402

CONTROL = "http://127.0.0.1:8766/lab/redial-after-drop/handoff.html?arm=transferred"
SMALLEST = "http://127.0.0.1:8770/lab/safari-hold-whose-fault/smallest.html"
THREE = "http://127.0.0.1:8771/examples/webgl_worker_offscreencanvas.html"
ARMS = {"transferred": "safari", "smallest": "safari", "three": "safari", "chrome-smallest": "chrome", "chrome-three": "chrome"}
STACKS = HERE.parent / "redial-after-drop" / "held_stacks.sh"
STEPS = 7
STEP_MS = 500
WATCH_S = 30
SAFARI = os.environ.get("SAFARI_NAME", "safari")
SAFARIDRIVER = os.environ.get("SAFARIDRIVER", "safaridriver")
LOG_LINES = "unresponsive|sendSync|send - failed|timeout|timed out|terminat|GPUProcess|lost|WebGL|Placeholder|IOSurface"


def wait_for(run, js, seconds):
    deadline = time.monotonic() + seconds
    while not run(js):
        if time.monotonic() > deadline:
            return False
        time.sleep(0.1)
    return True


def shot(do, selector, path):
    el = do("POST", "/element", {"using": "css selector", "value": selector})
    png = base64.b64decode(do("GET", f"/element/{next(iter(el.values()))}/screenshot"))
    path.write_bytes(png)
    w, h, ch, rows = draws.png_pixels(png)
    middle = [rows[y][x * ch:x * ch + 3] for y in range(h // 4, 3 * h // 4, 8) for x in range(w // 4, 3 * w // 4, 8)]
    return {"mean": [round(sum(p[k] for p in middle) / len(middle)) for k in range(3)], "file": path.name}


def webkit_log(since, path):
    """The WebKit log's lines since the round began, on the local clock `log show --start` reads."""
    r = subprocess.run(["sudo", "log", "show", "--start", since, "--style", "compact", "--predicate",
                        'process BEGINSWITH "com.apple.WebKit" OR process BEGINSWITH "Safari"'], capture_output=True, text=True)
    lines = [x for x in r.stdout.splitlines() if any(w.lower() in x.lower() for w in LOG_LINES.split("|"))]
    path.write_text("\n".join(lines[-400:]) + "\n")
    return {"flushFailed": sum("FlushContextSync" in x for x in lines), "unresponsive": sum("became unresponsive" in x for x in lines)}


def one_round(a, arm, tag):
    browser = ARMS[arm]
    caps = {"browserName": SAFARI} if browser == "safari" else {"browserName": "chrome", "goog:chromeOptions": {"args": ["--no-first-run", "--no-default-browser-check"]}}
    v = draws.call(browser, "POST", "/session", {"capabilities": {"alwaysMatch": caps}})
    sid = v["sessionId"]
    do = lambda method, path, body=None: draws.call(browser, method, f"/session/{sid}{path}", body)
    run = lambda js, *args: do("POST", "/execute/sync", {"script": js, "args": list(args)})
    row = {"browser": browser, "version": v["capabilities"].get("browserVersion")}
    since = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    traced = browser == "safari"
    try:
        page = arm.removeprefix("chrome-")
        do("POST", "/url", {"url": {"transferred": CONTROL, "smallest": SMALLEST, "three": THREE}[page]})
        if page == "three":
            time.sleep(3)
            row["shots"] = [shot(do, "#canvas2", a.out / f"{tag}-{k}.png") for k in ("a", "b")]
        else:
            ready = "return !!globalThis.%s?.events.some((e) => e.kind === 'ready')" % ("handoff" if page == "transferred" else "smallest")
            if not wait_for(run, ready, 30):
                return {**row, "error": "the worker not ready in 30 s"}
            if page == "transferred":
                run("globalThis.paint(0)")
                time.sleep(1)
                row["firstStepAt"] = int(time.time() * 1000)
                for i in range(1, STEPS + 1):
                    run("globalThis.paint(arguments[0])", i)
                    time.sleep(STEP_MS / 1000)
            else:
                run("globalThis.run()")
                time.sleep(1 + STEPS * STEP_MS / 1000)
                row["firstStepAt"] = run("return globalThis.smallest.startedAt")
        stacks = subprocess.Popen([STACKS, "stacks", a.out / "stacks", tag]) if traced else None
        time.sleep(WATCH_S)
        if stacks:
            stacks.wait()
        row["closedAt"] = int(time.time() * 1000)
        if page == "three":
            row["shots"] += [shot(do, "#canvas2", a.out / f"{tag}-{k}.png") for k in ("c", "d")]
        else:
            row["page"] = run("return globalThis.%s" % ("handoff" if page == "transferred" else "smallest"))
            if page == "transferred":
                row["page"].pop("beats", None)
            row["shots"] = [shot(do, "#c", a.out / f"{tag}-end.png")]
        return row
    finally:
        if traced:
            row["log"] = webkit_log(since, a.out / "stacks" / f"{tag}-log.txt")
        draws.call(browser, "DELETE", f"/session/{sid}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--seed", type=int, default=1226)
    p.add_argument("--arms", default=",".join(ARMS))
    a = p.parse_args()
    (a.out / "stacks").mkdir(parents=True, exist_ok=True)
    order = [(arm, r) for r in range(a.rounds) for arm in a.arms.split(",")]
    random.Random(a.seed).shuffle(order)
    drivers = [subprocess.Popen(draws.driver_command("chrome")), subprocess.Popen([SAFARIDRIVER, "-p", str(draws.DRIVERS["safari"])])]
    try:
        time.sleep(3)
        with (a.out / "rounds.jsonl").open("a") as rows:
            for k, (arm, r) in enumerate(order):
                try:
                    row = one_round(a, arm, f"{arm}-{k}")
                except Exception as e:  # a driver failure is a row too, never a lost round
                    row = {"error": f"driver: {e}"}
                rows.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "order": k, "round": r, "arm": arm, **row}) + "\n")
                rows.flush()
                print(f"{arm} order {k}: {json.dumps(row)[:300]}", flush=True)
    finally:
        for d in drivers:
            d.terminate()


main()
