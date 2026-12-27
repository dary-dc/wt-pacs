"""The viewer's three ways to paint (?paint=), each in Safari and Chrome by their WebDriver, arms interleaved: the page's
own check, the held asks' steps, a step's and a cine's paint with the page's thread watched, and a change made while the
page's thread is held on purpose, read off the screen. docs/client/evidence/safari-paint-three-ways.md §3"""
import argparse
import http.server
import json
import random
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from draws import COLLECTOR, KEY, PAGE, PAGES, Collector, Tab, check_part, driver_command, DRIVERS, png_pixels, posted

WAYS = ("transferred", "worker-bitmap", "page-bitmap")
PARTS = ("check", "steps", "cost", "held")
ARMS = [f"{page}-{part}-{way}" for page in ("safari-wt", "chrome-wt") for part in PARTS for way in WAYS]
# where-safari-holds-the-asks.md §3, arm `500ms`: seven steps 500 ms apart, then watched.
STEPS = 7
STEP_MS = 500
WATCH_S = 30
FIRST_S = 60
LONG_WAIT_S = 10
COST_STEPS = 20
COST_CINE_S = 5
# The held part: the page's thread held HOLD_MS from just after the change; the screen read DURING_S and AFTER_S after it.
HOLD_MS = 6000
DURING_S = 3
AFTER_S = 9

WATCH = """const w = (globalThis.__ways = { log: [] });
const num = document.getElementById("number"), st = document.getElementById("status");
const note = () => w.log.length < 4000 && w.log.push({ at: Date.now(), number: num.textContent, status: st.textContent });
for (const el of [num, st]) new MutationObserver(note).observe(el, { childList: true, characterData: true, subtree: true });
note();"""
# The page's thread watched by a chain of messages: any gap over 1 ms between two of them is time it spent on other work.
BUSY = """const b = (globalThis.__busy = { gaps: [], until: Date.now() + arguments[0] });
const ch = new MessageChannel();
let last = performance.timeOrigin + performance.now();
ch.port1.onmessage = () => {
  const t = performance.timeOrigin + performance.now();
  if (t - last > 1 && b.gaps.length < 200000) b.gaps.push([last, t]);
  last = t;
  if (Date.now() < b.until) ch.port2.postMessage(0);
};
ch.port2.postMessage(0);"""
HOLD = """dispatchEvent(new KeyboardEvent("keydown", { key: arguments[1], bubbles: true, cancelable: true }));
setTimeout(() => { const a = performance.now(); while (performance.now() - a < arguments[0]); }, 0);"""
RECT = """const r = document.getElementById("view").getBoundingClientRect();
return [screenX + r.left, screenY + (outerHeight - innerHeight) + r.top, r.width, r.height, devicePixelRatio];"""


def check_shown(row, way):
    """On "page-bitmap" the page's canvas must show the last paint read back, digest for digest (client/viewer/check.mjs)."""
    r = row.get("result") or {}
    last, on_page = (r.get("readbacks") or [{}])[-1], r.get("shown") or {}
    if way == "page-bitmap" and not (on_page.get("sha256") == last.get("sha256") and on_page.get("size") == last.get("size")):
        row["fails"].append(f"the page's canvas shows {json.dumps(on_page)[:200]}, not the last paint read back {last.get('sha256')}")
    row["shownAsRead"] = bool(on_page.get("sha256")) and on_page.get("sha256") == last.get("sha256")
    return row


def shown(entry):
    """The frame a number entry shows, 1-based, or None while it waits (" · …")."""
    n = entry["number"] or ""
    return None if "…" in n or "/" not in n else int(n.split("/")[0])


def open_on_demand(tab, base, way):
    tab.do("POST", "/url", {"url": f"{base}/?preset=on-demand&paint={way}"})
    tab.run(WATCH)
    deadline = time.monotonic() + FIRST_S
    while time.monotonic() < deadline:
        if any(shown(e) == 1 for e in tab.run("return globalThis.__ways.log")):
            return True
        time.sleep(0.2)
    return False


def steps_part(tab, base, way, steps=STEPS):
    """`steps` steps 500 ms apart; each step's wait, until a frame at or past it shows; the driver's stamps and the page's log kept."""
    if not open_on_demand(tab, base, way):
        return {"fails": [f"frame 1 not shown in {FIRST_S} s"], "page": tab.run(PAGE)}
    sent, back = [], []
    for _ in range(steps):
        sent.append(int(time.time() * 1000))
        tab.run(KEY, "ArrowRight")
        back.append(int(time.time() * 1000))
        time.sleep(STEP_MS / 1000)
    deadline = time.monotonic() + WATCH_S
    while time.monotonic() < deadline and not any(shown(e) == steps + 1 for e in tab.run("return globalThis.__ways.log")):
        time.sleep(0.2)
    log = tab.run("return globalThis.__ways.log")
    waits = []
    for k, at in enumerate(sent):
        seen = next((e["at"] for e in log if e["at"] >= at and (shown(e) or 0) >= k + 2), None)
        waits.append(None if seen is None else seen - at)
    lost = any("context was lost" in (e["status"] or "") for e in log)
    long = [w for w in waits if w is None or w > LONG_WAIT_S * 1000]
    fails = ([f"{len(long)} of {steps} steps waited over {LONG_WAIT_S} s or never showed"] if long else []) + (["context was lost"] if lost else [])
    return {"fails": fails, "waitsMs": waits, "lost": lost, "status": log[-1]["status"], "sent": sent, "back": back, "log": log}


def cost_part(tab, base, way):
    """A step's paint (decoded to painted) on demand, then a cine's paints with the page's thread watched through it."""
    post = f"&post=http://127.0.0.1:{COLLECTOR}/&paint={way}"
    steps = posted(tab, f"{base}/?preset=on-demand&after={COST_STEPS}{post}", 120)
    Collector.got.clear()
    tab.do("POST", "/url", {"url": f"{base}/?cine={COST_CINE_S}{post}"})
    tab.run(BUSY, 90_000)
    deadline = time.monotonic() + 120
    while "result" not in Collector.got and time.monotonic() < deadline:
        time.sleep(0.2)
    cine = Collector.got.get("result")
    fails = [f"{name}: {'no result' if r is None else r.get('error')}" for name, r in (("steps", steps), ("cine", cine)) if r is None or r.get("error")]
    out = {"fails": fails, "canvas": tab.run("const c = document.getElementById('view'); return [c.width, c.height, devicePixelRatio];"),
           "steps": [s["screen"] for s in (steps or {}).get("after", [])]}
    c = (cine or {}).get("cine") or {}
    out["cine"] = [round(d["end"] - d["start"], 3) for d in c.get("draws", [])]
    if c.get("t0"):
        a, b = c["t0"], c["t0"] + c["ms"]
        gaps = tab.run("return globalThis.__busy.gaps")
        out["busyMsPerS"] = round(sum(max(0, min(y, b) - max(x, a)) for x, y in gaps) / (c["ms"] / 1000), 1)
        out["longestGapMs"] = round(max([y - x for x, y in gaps if y > a and x < b] or [0]), 1)
    return out


def screen(rect, path):
    x, y, w, h = (round(v) for v in rect[:4])
    subprocess.run(["screencapture", "-x", "-t", "png", f"-R{x},{y},{w},{h}", str(path)], check=True, timeout=30)
    return path.read_bytes()


def differ(a, b):
    """Mean |Δ| over the RGB of two captures of one size, in levels."""
    wa, ha, ca, ra = png_pixels(a)
    wb, hb, cb, rb = png_pixels(b)
    if (wa, ha) != (wb, hb):
        return None
    total = n = 0
    for la, lb in zip(ra[::2], rb[::2]):
        for x in range(0, wa, 2):
            total += sum(abs(la[x * ca + k] - lb[x * cb + k]) for k in range(3))
            n += 3
    return round(total / max(1, n), 3)


def held_part(tab, base, way, out, stem):
    """The page's thread held HOLD_MS twice: first with no change (the captures' noise), then from just after an invert."""
    if not open_on_demand(tab, base, way):
        return {"fails": [f"frame 1 not shown in {FIRST_S} s"]}
    time.sleep(2)
    rect = tab.run(RECT)
    shots = {}

    def hold(key, name):
        before = screen(rect, out / f"{stem}-{name}-before.png")
        timers = [threading.Timer(s, lambda s=s, k=k: shots.__setitem__(f"{name}-{k}", screen(rect, out / f"{stem}-{name}-{k}.png")))
                  for s, k in ((DURING_S, "during"), (AFTER_S, "after"))]
        for t in timers:
            t.start()
        tab.run(HOLD, HOLD_MS, key)
        for t in timers:
            t.join()
        return before

    still = hold("Shift", "still")
    changed = hold("i", "invert")
    d = {"stillDuring": differ(still, shots["still-during"]), "stillAfter": differ(still, shots["still-after"]),
         "during": differ(changed, shots["invert-during"]), "after": differ(changed, shots["invert-after"])}
    seen = d["after"] is not None and d["after"] > 4 * max(1, d["stillDuring"] or 0, d["stillAfter"] or 0)
    verdict = "void" if not seen else "shown under hold" if d["during"] > d["after"] / 2 else "not shown until the hold ends" if d["during"] < d["after"] / 10 else "between"
    return {"fails": [] if seen else ["the change not seen on the screen after the hold"], "rect": rect, "diff": d, "verdict": verdict}


def post_part(tab):
    """What arrives on the page of a bitmap a worker posts, each way post-probe-worker.js makes one, as each lands."""
    tab.do("POST", "/url", {"url": "http://127.0.0.1:8768/post-probe.html"})
    deadline = time.monotonic() + 30
    while not (got := tab.run("return globalThis.__post ?? null") or {}).get("done") and time.monotonic() < deadline:
        time.sleep(0.2)
    cases = got.get("cases") or []
    fails = [f"{g['case']}: {g.get('error') or g['arrived']}" for g in cases if g.get("error") or g.get("arrived") != "object"]
    if not got.get("done"):
        fails.append(f"the worker stopped after {len(cases)} cases")
    return {"fails": fails, "cases": cases}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--spki", default="")
    p.add_argument("--frames", type=int, default=80)
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--seed", type=int, default=1227)
    p.add_argument("--arms", default=",".join(ARMS))
    a = p.parse_args()
    threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", COLLECTOR), Collector).serve_forever, daemon=True).start()
    order = [(arm, r) for r in range(a.rounds) for arm in a.arms.split(",")]
    random.Random(a.seed).shuffle(order)
    drivers = [subprocess.Popen(driver_command(b)) for b in DRIVERS]
    try:
        time.sleep(3)
        with (a.out / "ways.jsonl").open("a") as rows:
            for k, (arm, r) in enumerate(order):
                browser, transport, part, way = (arm.split("-", 2) + ["-"])[:4] if arm.endswith("-post") else arm.split("-", 3)
                page = f"{browser}-{transport}"
                row = {"order": k, "round": r, "arm": arm, "browser": browser, "part": part, "way": way}
                try:
                    tab = Tab(browser, a.spki)
                    row["version"] = tab.version
                    try:
                        if part == "check":
                            row.update(check_shown(check_part(tab, page, a.frames, PAGES[page], f"&paint={way}"), way))
                        elif part == "post":
                            row.update(post_part(tab))
                        elif part == "steps":
                            row.update(steps_part(tab, PAGES[page], way))
                        elif part == "steps10":
                            row.update(steps_part(tab, PAGES[page], way, 10))
                        elif part == "cost":
                            row.update(cost_part(tab, PAGES[page], way))
                        else:
                            row.update(held_part(tab, PAGES[page], way, a.out, f"round-{k}-{arm}"))
                    finally:
                        tab.close()
                except Exception as e:  # a driver failure is a row too, never a lost round
                    row.setdefault("fails", []).append(f"driver: {str(e)[:300]}")
                row["pass"] = not row.get("fails")
                rows.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **row}) + "\n")
                rows.flush()
                print(f"round {k}: {arm} {'pass' if row['pass'] else 'FAIL ' + '; '.join(row['fails'])[:400]}", flush=True)
    finally:
        for d in drivers:
            d.terminate()


if __name__ == "__main__":
    main()
