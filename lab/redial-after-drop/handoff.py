"""The hand-off stand-in, by arm, Safari and Chrome interleaved: a first paint, then seven 500 ms apart, then 30 s
watched; Safari's stacks during the hold and its WebKit log after, with --stacks. docs/client/evidence/where-safari-holds-the-asks.md §10, §15, §17"""
import argparse
import json
import random
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import drive

ARMS = {
    "transferred": "safari", "bitmap": "safari", "copied": "safari", "worker-bitmap": "safari",
    "chrome-transferred": "chrome", "chrome-bitmap": "chrome", "chrome-copied": "chrome", "chrome-worker-bitmap": "chrome",
}
STACKS = Path(__file__).with_name("held_stacks.sh")
STEPS = 7
STEP_MS = 500
WATCH_S = 30


def one_round(a, arm, tag):
    browser = ARMS[arm]
    v = drive.call(browser, "POST", "/session", {"capabilities": {"alwaysMatch": drive.capabilities(browser, a.spki)}})
    sid = v["sessionId"]
    run = lambda js, *args: drive.call(browser, "POST", f"/session/{sid}/execute/sync", {"script": js, "args": list(args)})
    row = {"browser": browser, "version": v["capabilities"].get("browserVersion")}
    began = time.monotonic()
    try:
        page = f"{drive.PAGES[browser]}/lab/redial-after-drop/handoff.html?arm={arm.removeprefix('chrome-')}"
        drive.call(browser, "POST", f"/session/{sid}/url", {"url": page})
        deadline = time.monotonic() + 30
        while not run("return !!globalThis.handoff?.events.some((e) => e.kind === 'ready')"):
            if time.monotonic() > deadline:
                return {**row, "error": "the worker not ready in 30 s"}
            time.sleep(0.1)
        run("globalThis.paint(0)")
        time.sleep(1)
        row["firstStepAt"] = int(time.time() * 1000)
        for i in range(1, STEPS + 1):
            run("globalThis.paint(arguments[0])", i)
            time.sleep(STEP_MS / 1000)
        traced = a.stacks and browser == "safari"
        stacks = subprocess.Popen([STACKS, "stacks", a.out / "stacks", tag]) if traced else None
        time.sleep(WATCH_S)
        if traced:
            stacks.wait()
            subprocess.run([STACKS, "log", a.out / "stacks", tag, f"{int(time.monotonic() - began) + 1}s"])
        row["closedAt"] = int(time.time() * 1000)
        row["page"] = run("return globalThis.handoff")
        return row
    finally:
        drive.call(browser, "DELETE", f"/session/{sid}")


def summary(row):
    if "error" in row:
        return f"VOID {row['error'][:200]}"
    t0, events = row["firstStepAt"], row["page"]["events"]
    s = lambda ms: f"{ms / 1000:.2f}"
    painted = [next((s(e["at"] - t0) for e in events if e["kind"] == "painted" and e.get("i") == i and not e.get("error")), "-") for i in range(STEPS + 1)]
    got = [t0] + sorted(b["got"] for b in row["page"]["beats"] if "call" not in b and b["got"] >= t0) + [row["closedAt"]]
    gap, at = max((b - x, x) for x, b in zip(got, got[1:]))
    lost = [s(e["at"] - t0) for e in events if e["kind"] in ("lost", "restored")]
    return f"painted {painted}; worker's longest silence {s(gap)} s from {s(at - t0)}; lost, restored at {lost or 'never'}"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--addr", required=True)
    p.add_argument("--spki", default="")
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--seed", type=int, default=1224)
    p.add_argument("--arms", default=",".join(ARMS))
    p.add_argument("--stacks", action="store_true")
    a = p.parse_args()
    order = [(arm, r) for r in range(a.rounds) for arm in a.arms.split(",")]
    random.Random(a.seed).shuffle(order)
    drivers = [subprocess.Popen(drive.driver_command(b)) for b in drive.DRIVERS]
    try:
        time.sleep(3)
        with (a.out / "handoff.jsonl").open("a") as rows, (a.out / "handoff.txt").open("a") as text:
            for k, (arm, r) in enumerate(order):
                try:
                    row = one_round(a, arm, f"{arm}-{k}")
                except Exception as e:  # a driver failure is a row too, never a lost round
                    row = {"error": f"driver: {e}"}
                rows.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "order": k, "round": r, "arm": arm, **row}) + "\n")
                rows.flush()
                line = f"{arm} order {k} {row.get('version')}: {summary(row)}"
                print(line, flush=True)
                text.write(line + "\n")
    finally:
        for d in drivers:
            d.terminate()


main()
