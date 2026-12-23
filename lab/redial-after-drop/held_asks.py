"""Safari's viewer stepped on demand with no cut, by arm: pace, step count, transport, and the telemetry panel as the
view worker's probe. docs/client/evidence/where-safari-holds-the-asks.md §3"""
import argparse
import base64
import json
import random
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import drive

PAGES = {**drive.PAGES, "ws": "http://127.0.0.1:8767", "chrome-preserve": "http://127.0.0.1:8768", "safari-preserve": "http://127.0.0.1:8769"}
# arm: browser, page, query, ms between steps, steps; `as-counted` is drive.py's control round, unchanged; `-preserve`, variant.sh's copy.
ARMS = {
    "as-counted": None,
    "500ms": ("safari", "safari", "&telemetry=1", 500, 7),
    "2s": ("safari", "safari", "&telemetry=1", 2000, 7),
    "one": ("safari", "safari", "&telemetry=1", 500, 1),
    "ws-500ms": ("safari", "ws", "&telemetry=1", 500, 7),
    "chrome-500ms": ("chrome", "chrome", "&telemetry=1", 500, 7),
    "500ms-preserve": ("safari", "safari-preserve", "&telemetry=1", 500, 7),
    "one-preserve": ("safari", "safari-preserve", "&telemetry=1", 500, 1),
    "chrome-500ms-preserve": ("chrome", "chrome-preserve", "&telemetry=1", 500, 7),
    "after-restore": ("safari", "safari", "&telemetry=1", 500, 1),
}
# `after-restore`: once the loss is shown and the view worker draws after it, this many more steps, as `500ms` paces them.
AFTER_RESTORE_STEPS = 7
RESTORE_WAIT_S = 45
HOLD_S = 30
PAINT_WAIT_S = 60

# Every change of the frame number, the status line and the telemetry panel, on the host's clock; beat.js's posts, if loaded.
WATCH = """
if (window.heldWatch) return true;
const w = window.heldWatch = { log: [], probe: [], steps: [], done: false };
const num = document.getElementById("number"), st = document.getElementById("status"), tel = document.getElementById("telemetry");
let last = "";
const note = () => {
  const r = { at: Date.now(), number: num.textContent, status: st.textContent };
  if (r.number + r.status !== last && w.log.length < 4000) (last = r.number + r.status, w.log.push(r));
};
for (const el of [num, st]) new MutationObserver(note).observe(el, { childList: true, characterData: true, subtree: true });
new MutationObserver(() => w.probe.length < 4000 && w.probe.push(Date.now())).observe(tel, { childList: true, characterData: true, subtree: true });
note();
const beats = w.beats = [];
new BroadcastChannel("lab-beat").onmessage = (e) => beats.length < 40000 && beats.push({ ...e.data, got: Date.now() });
return true;
"""
STEPS = """
const [everyMs, count] = arguments, w = window.heldWatch, num = document.getElementById("number"), from = w.steps.length;
w.done = false;
const step = () => {
  dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true, cancelable: true }));
  w.steps.push({ at: Date.now(), number: num.textContent });
  const k = w.steps.length - from;
  if (k < count) setTimeout(step, w.steps[from].at + k * everyMs - Date.now());
  else w.done = true;
};
step();
"""
PAINTED = "return window.heldWatch.log.find((r) => r.at >= arguments[1] && r.number === arguments[0])?.at ?? null;"
# The loss as the page shows it, and the view worker's first beat whose draws pass its last count before the loss: [lost, drawn].
REDRAWN = """
const w = window.heldWatch, lost = w.log.find((r) => r.at >= arguments[0] && r.status.includes("context was lost"))?.at;
if (!lost) return null;
const view = w.beats.filter((b) => b.who.startsWith("view-worker") && "draws" in b);
const before = view.filter((b) => b.got <= lost).at(-1)?.draws ?? 0;
return [lost, view.find((b) => b.got > lost && b.draws > before)?.got ?? null];
"""


def one_round(a, arm):
    browser, page, query, every_ms, count = ARMS[arm]
    v = drive.call(browser, "POST", "/session", {"capabilities": {"alwaysMatch": drive.capabilities(browser, a.spki)}})
    sid = v["sessionId"]
    run = lambda js, *args: drive.call(browser, "POST", f"/session/{sid}/execute/sync", {"script": js, "args": list(args)})
    row = {"browser": browser, "version": v["capabilities"].get("browserVersion"), "openedAt": int(time.time() * 1000)}
    try:
        drive.call(browser, "POST", f"/session/{sid}/url", {"url": f"{PAGES[page]}/?preset=on-demand{query}"})
        first = f"1 / {a.frames}"
        deadline = time.monotonic() + 60
        while run("return document.getElementById('number')?.textContent ?? null") != first:
            if time.monotonic() > deadline:
                return {**row, "error": "frame 1 not painted in 60 s", "status": run("return document.getElementById('status')?.textContent ?? null")}
            time.sleep(0.2)
        run(WATCH)
        row["firstStepAt"] = int(time.time() * 1000)
        run(STEPS, every_ms, count)
        while not run("return window.heldWatch.done"):
            time.sleep(0.1)
        if arm == "after-restore":
            deadline = time.monotonic() + RESTORE_WAIT_S
            while not (seen := run(REDRAWN, row["firstStepAt"])) or seen[1] is None:
                if time.monotonic() > deadline:
                    break
                time.sleep(0.2)
            row["lostAt"], row["redrawnAt"] = seen or (None, None)
            row["restepAt"] = int(time.time() * 1000)
            run(STEPS, every_ms, AFTER_RESTORE_STEPS)
            while not run("return window.heldWatch.done"):
                time.sleep(0.1)
        row["lastStepAt"] = int(time.time() * 1000)
        row["owed"] = run("return document.getElementById('number').textContent").split(" · ")[0]
        hold = time.monotonic() + HOLD_S
        deadline = time.monotonic() + PAINT_WAIT_S
        while time.monotonic() < deadline:
            row["paintedAt"] = run(PAINTED, row["owed"], row.get("restepAt", row["firstStepAt"]))
            if row["paintedAt"] is not None and time.monotonic() > hold:
                break
            time.sleep(0.2)
        row["page"] = run("return window.heldWatch")
        row["status"] = run("return document.getElementById('status').textContent")
        shot = drive.call(browser, "GET", f"/session/{sid}/screenshot")
        (a.out / f"held-{a.order}-{arm}.png").write_bytes(base64.b64decode(shot))
        return row
    finally:
        row["closedAt"] = int(time.time() * 1000)
        drive.call(browser, "DELETE", f"/session/{sid}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--addr", required=True)
    p.add_argument("--spki", default="")
    p.add_argument("--frames", type=int, default=80)
    p.add_argument("--rounds", type=int, default=2)
    p.add_argument("--seed", type=int, default=1224)
    p.add_argument("--arms", default=",".join(ARMS))
    a = p.parse_args()
    order = [(arm, r) for r in range(a.rounds) for arm in a.arms.split(",")]
    random.Random(a.seed).shuffle(order)
    drivers = [subprocess.Popen(drive.driver_command(b)) for b in drive.DRIVERS]
    try:
        time.sleep(3)
        with (a.out / "held.jsonl").open("a") as rows:
            for k, (arm, r) in enumerate(order):
                a.order = k
                try:
                    row = drive.one_round(a, "safari", "none") if ARMS[arm] is None else one_round(a, arm)
                except Exception as e:  # a driver failure is a row too, never a lost round
                    row = {"error": f"driver: {e}"}
                rows.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "order": k, "round": r, "arm": arm, **row}) + "\n")
                rows.flush()
                print(f"round {k}: {arm} owed={row.get('owed')} painted={row.get('paintedAt')} {row.get('error', '')}", flush=True)
    finally:
        for d in drivers:
            d.terminate()


main()
