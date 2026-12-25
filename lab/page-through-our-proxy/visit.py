#!/usr/bin/env python3
"""The release's viewer in one WebView, through our relay or straight, driven over DevTools: docs/app/evidence/page-through-our-proxy.md.
Standard library only; the checks are release-on-android/visits.py's.

  visit.py plan --seed S --rounds R                         the units in their seeded order, one JSON a line
  visit.py unit --port P --url URL --unit JSON --out rows.jsonl --adb ADB --counts CMD
      CMD prints one JSON of the server's counts (websocket, webtransport, tunnels, moves); the row holds each visit's change
  visit.py read rows.jsonl                                  each check's passes by arm, visit and mutant
"""
import argparse
import json
import random
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "phone"))
sys.path.insert(0, str(HERE.parents[0] / "release-on-android"))
import devtools  # noqa: E402
from visits import (FILL_S, OPEN_S, SCROLL_JS, SEEN, STATE_JS, WIFI_SLICE_MS, WIFI_SLICES, WIFI_SWITCH,  # noqa: E402
                    exact_all, painted, parse_status, settled)

ARMS = ("direct", "proxied")
VISITS = ("open", "wifi")
MUTANTS = ({"arm": "proxied", "visit": "open", "mutant": "alter"}, {"arm": "proxied", "visit": "open", "mutant": "unused"})


def plan(seed, rounds):
    """Every arm's visits once a round, shuffled by `seed`; the mutants after the last round."""
    out = []
    for r in range(rounds):
        units = [{"round": r, "arm": a, "visit": v, "mutant": None} for a in ARMS for v in VISITS]
        random.Random(f"{seed}:{r}").shuffle(units)
        out += units
    return out + [{"round": rounds, **m} for m in MUTANTS]


class Page:
    """The WebView's one page, the watch installed before it is navigated."""

    def __init__(self, port):
        until = time.monotonic() + 30
        while True:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5) as r:
                    target = next(t for t in json.load(r) if t.get("type") == "page")
                break
            except (OSError, StopIteration, ValueError):
                if time.monotonic() > until:
                    raise
                time.sleep(0.5)
        self.page = devtools.Page(target["webSocketDebuggerUrl"])
        for m in ("Runtime.enable", "Page.enable"):
            self.page.call(m)
        self.page.call("Page.addScriptToEvaluateOnNewDocument", source=SEEN)

    def eval(self, expr):
        until = time.monotonic() + 10
        while True:
            try:
                return devtools.evaluate(self.page, expr)
            except RuntimeError as e:
                if time.monotonic() > until or ("__visit" not in str(e) and "context" not in str(e)):
                    raise
                time.sleep(0.3)

    def until(self, done, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            s = self.eval(STATE_JS)
            if s and done(s):
                return s
            time.sleep(0.5)
        return None


def unit(a):
    u = json.loads(a.unit)
    row = {**u, "checks": {}, "switches": []}
    counts = lambda: json.loads(subprocess.run(a.counts, shell=True, capture_output=True, text=True, timeout=60).stdout)
    before = counts()
    p = Page(a.port)
    p.page.call("Page.navigate", url=a.url)
    first = p.until(lambda s: s["n"] and painted(0)(s), OPEN_S)
    row["checks"]["first_picture"] = first is not None
    if first and u["visit"] == "wifi":
        slices = list(range(1, min(first["n"], WIFI_SLICES + 1)))
        p.eval(SCROLL_JS % (json.dumps(slices), WIFI_SLICE_MS))
        t0 = time.monotonic()
        for at, what in WIFI_SWITCH:
            time.sleep(max(0.0, t0 + at - time.monotonic()))
            subprocess.run([a.adb, "shell", "svc", "wifi", what], check=True, timeout=60)
            row["switches"].append(what)
        p.until(lambda s: s["scrolled"], OPEN_S)
        row["checks"]["scroll_end_painted"] = p.until(painted(slices[-1]), OPEN_S) is not None
    s = p.until(lambda s: parse_status(s["status"])["filled"] or "error: " in (s["status"] or ""), FILL_S) or p.eval(STATE_JS)
    st = parse_status(s["status"])
    row.update(status=s["status"], page_errors=s["errors"], counts=st)
    row["checks"].update(exact_all=exact_all(st), no_error=st["error"] is None and not s["errors"], fill_ended=st["filled"])
    p.page.call("Page.navigate", url="about:blank")
    after = settled(lambda: counts())
    row["server"] = {k: after[k] - before.get(k, 0) for k in after}
    t = row["server"]
    through = t["tunnels"] > 0 and t["webtransport"] == 0
    row["checks"]["through_relay"] = through if u["arm"] == "proxied" else not through
    if u["visit"] == "wifi" and u["arm"] == "proxied":
        row["checks"]["socket_kept"] = t["websocket"] == 1
    with open(a.out, "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps({k: row[k] for k in ("round", "arm", "visit", "mutant", "checks", "server")}))


def read(path):
    """Each check's passes per (arm, visit, mutant); a mutant passes when a check it targets fails."""
    rows = [json.loads(l) for l in open(path) if l.strip()]
    tally = {}
    for r in rows:
        key = (r["arm"], r["visit"], r["mutant"] or "-")
        for k, v in r["checks"].items():
            t = tally.setdefault(key, {}).setdefault(k, [0, 0])
            t[0] += bool(v)
            t[1] += 1
    for key in sorted(tally):
        print(" ".join(key), " ".join(f"{k} {p}/{n}" for k, (p, n) in tally[key].items()))
    caught = {"alter": lambda r: not (r["checks"]["exact_all"] and r["checks"]["no_error"]),
              "unused": lambda r: not r["checks"]["through_relay"]}
    for r in rows:
        if r["mutant"]:
            print(f"mutant {r['mutant']}: {'caught' if caught[r['mutant']](r) else 'NOT caught'}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--seed", required=True)
    p.add_argument("--rounds", type=int, default=3)
    u = sub.add_parser("unit")
    for k in ("--port", "--url", "--unit", "--out", "--adb", "--counts"):
        u.add_argument(k, required=True)
    r = sub.add_parser("read")
    r.add_argument("rows")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        for x in plan(a.seed, a.rounds):
            print(json.dumps(x))
    elif a.cmd == "unit":
        unit(a)
    else:
        read(a.rows)


if __name__ == "__main__":
    main()
