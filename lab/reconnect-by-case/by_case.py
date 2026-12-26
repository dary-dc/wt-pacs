#!/usr/bin/env python3
"""Reconnect, move and the page at one kind of network change on one Android emulator, mobile data kept up: `run`
interleaves arms and cycles in a seeded order, `read` gives each try's added wait and each kind's paired verdict.
docs/native/evidence/reconnect-after-a-loss.md §8. Standard library only.

  by_case.py run --kind KIND --cell DIR --out DIR --app PKG/ACTIVITY --base URL --url URL --cert-sha256 HEX [--rounds 15]
      [--arms reconnect,move] [--cycles fill]
  by_case.py read DIR
"""
import argparse
import json
import os
import random
import statistics
import subprocess
import sys
import time
from dataclasses import dataclass

ARMS = ("reconnect", "move", "page")
CYCLES = ("read", "fill")
FRAMES = {"read": 40, "fill": 60}
PACE_MS = 1000
CHANGE_MS = {"read": 7900, "fill": 3000}
WINDOW_MS = 25000
TIE_MS = 100
MOST = 6
CLIENT, CUT, CUTS = "/data/local/tmp/switch-client", "/data/local/tmp/cut", "/data/local/tmp/cuts.txt"
WIFI_OFF, WIFI_ON = "cmd wifi set-wifi-enabled disabled", "cmd wifi set-wifi-enabled enabled"
DROP = "tc qdisc replace dev wlan0 root netem loss 100% && for t in iptables ip6tables; do $t -w -I INPUT -i wlan0 -j DROP; done"
UNDROP = "tc qdisc del dev wlan0 root 2> /dev/null; for t in iptables ip6tables; do $t -w -D INPUT -i wlan0 -j DROP; done; true"
REBIND = "echo rebind | timeout 2 toybox nc -u 10.0.2.2 4499; true"


@dataclass(frozen=True)
class Kind:
    change: str
    starts_on: str = "WIFI"
    restore: str = ""
    restore_after_ms: int = 0


KINDS = {
    "lost": Kind(WIFI_OFF),
    "back": Kind(WIFI_ON, starts_on="CELLULAR"),
    "silent": Kind(DROP, restore=UNDROP, restore_after_ms=20000),
    "both": Kind(f"{WIFI_OFF}; svc data disable", restore=f"svc data enable; {WIFI_ON}", restore_after_ms=5000),
    "port": Kind(REBIND),
}


def orders(rounds, seed, arms=ARMS, cycles=CYCLES):
    tries = [(arm, cycle) for cycle in CYCLES if cycle in cycles for arm in ARMS if arm in arms]
    rng = random.Random(seed)
    return [rng.sample(tries, len(tries)) for _ in range(rounds)]


def cut(command, at="now"):
    return [CUT, CUTS, str(at), "sh", "-c", command]


def cuts_of(kind):
    """(ms after the change, command) for the change and its restore, if the kind has one."""
    k = KINDS[kind]
    return [(0, k.change)] + ([(k.restore_after_ms, k.restore)] if k.restore else [])


def quoted(args):
    return " ".join("'" + a.replace("'", "'\\''") + "'" for a in args)


def client_args(arm, cycle, kind, url, cert, rows, network, standby):
    args = [CLIENT, "--url", url, "--cert-sha256", cert, "--mode", {"reconnect": "reconnect", "move": "migrate"}[arm],
            "--trigger", "os", "--frames", f"0-{FRAMES[cycle] - 1}", "--rows", rows, "--timeout-s", "120",
            "--network", str(network)]
    if standby is not None:
        args += ["--standby", str(standby)]
    for after, command in cuts_of(kind):
        args += ["--switch", f"{CHANGE_MS[cycle] + after}={quoted(cut(command))}"]
    if cycle == "read":
        return args + ["--ask", "pace", "--pace-ms", str(PACE_MS), "--ahead", "1"]
    return args + ["--ask", "fill"]


def page_url(base, cycle):
    return f"{base}/lab/session-survival/index.html?variant=built&fill={FRAMES[cycle]}&pace={PACE_MS if cycle == 'read' else 0}"


def shell(adb, command, check=False):
    return subprocess.run([adb, "shell", command], capture_output=True, text=True, check=check)


def prepare(adb, kind, networks, timeout_s=90):
    """Both networks restored, then the kind's start: Wi-Fi off for `back`. Returns the state it waited for."""
    shell(adb, f"{UNDROP}; svc data enable; {WIFI_OFF if KINDS[kind].starts_on == 'CELLULAR' else WIFI_ON}")
    start = time.monotonic()
    while True:
        state = networks.read(adb)
        cellular = networks.net_of(state, "CELLULAR")
        if networks.default_transport(state) == KINDS[kind].starts_on and cellular is not None:
            return {"default": networks.default_transport(state), "network": state["default"], "cellular": cellular,
                    "wifi": networks.net_of(state, "WIFI"), "waited_s": round(time.monotonic() - start, 1)}
        if time.monotonic() - start > timeout_s:
            return {"default": networks.default_transport(state), "why": f"start not {KINDS[kind].starts_on} in {timeout_s} s"}
        time.sleep(0.5)


def settled(devtools, page, expression):
    """The expression's value, or None while the new page has no context to run it in."""
    try:
        return devtools.evaluate(page, expression)
    except RuntimeError:
        return None


def page_try(devtools, adb, port, app, url, cycle, kind):
    """The cuts placed on the page's clock at its ready moment plus the cycle's offset, run on the device then."""
    tab = devtools.open_tab(port, url, adb, app)
    page = devtools.Page(tab["webSocketDebuggerUrl"])
    try:
        opened = time.monotonic()
        while not settled(devtools, page, "!!globalThis.__wtpacsReady"):
            if time.monotonic() - opened > 30:
                return {"result": None, "why": "never ready"}
            time.sleep(0.05)
        ready = time.monotonic()
        network = devtools.evaluate(page, "navigator.connection ? navigator.connection.type : null")
        change = devtools.evaluate(page, "globalThis.__wtpacsReadyAt") + CHANGE_MS[cycle]
        wall = devtools.evaluate(page, "Date.now() - (performance.timeOrigin + performance.now())")
        for after, command in cuts_of(kind):
            subprocess.run([adb, "shell", quoted(cut(command, round(change + after + wall)))], capture_output=True)
        while not devtools.evaluate(page, "!!globalThis.__wtpacsDone"):
            if time.monotonic() - ready > 120:
                return {"network": network, "result": None, "why": "not done in 120 s"}
            time.sleep(0.5)
        return {"network": network, "result": devtools.evaluate(page, "globalThis.__wtpacsResult")}
    finally:
        page.call("Page.navigate", url="about:blank")
        page.ws.sock.close()


def rust_try(adb, arm, cycle, kind, a, start, out_rows):
    rows = "/data/local/tmp/by-case.tsv"
    shell(adb, f"rm -f {rows}", check=True)
    standby = start["cellular"] if start["default"] == "WIFI" else None
    args = client_args(arm, cycle, kind, a.url, a.cert_sha256, rows, start["network"], standby)
    done = subprocess.run([adb, "shell", quoted(args)], capture_output=True, text=True, timeout=180)
    subprocess.run([adb, "pull", rows, out_rows], capture_output=True, check=False)
    return {"exit": done.returncode, "stderr": done.stderr[-2000:]}


def run(a):
    sys.path.insert(0, os.path.join(a.cell, "lab", "session-survival"))
    sys.path.insert(0, os.path.join(a.cell, "lab", "phone"))
    import devtools  # noqa: E402
    import emulator_networks as networks  # noqa: E402
    if "page" in a.arms:
        devtools.forward(a.adb, a.port, devtools.webview_socket(a.adb, a.app.split("/")[0]))
    os.makedirs(os.path.join(a.out, "rows"), exist_ok=True)
    plan = orders(a.rounds, a.seed, a.arms, a.cycles)
    with open(os.path.join(a.out, "tries.jsonl"), "a") as out:
        out.write(json.dumps({"kind": a.kind, "seed": a.seed, "plan": [[f"{x}:{c}" for x, c in o] for o in plan]}) + "\n")
        n = 0
        for r, order in enumerate(plan):
            for arm, cycle in order:
                start = prepare(a.adb, a.kind, networks)
                shell(a.adb, f"rm -f {CUTS}", check=True)
                name = f"{n:03d}-{cycle}-{arm}"
                row = {"try": n, "round": r, "kind": a.kind, "arm": arm, "cycle": cycle, "began": time.time() * 1000,
                       "start": start}
                if "why" not in start and arm == "page":
                    row.update(page_try(devtools, a.adb, a.port, a.app, page_url(a.base, cycle), cycle, a.kind))
                elif "why" not in start:
                    row.update(rust_try(a.adb, arm, cycle, a.kind, a, start, os.path.join(a.out, "rows", f"{name}.tsv")),
                               rows=f"{name}.tsv")
                if subprocess.run([a.adb, "pull", CUTS, os.path.join(a.out, "rows", f"{name}.cuts")],
                                  capture_output=True).returncode == 0:
                    row["cuts"] = f"{name}.cuts"
                row["ended"] = time.time() * 1000
                out.write(json.dumps(row) + "\n")
                out.flush()
                print(f"try {n} round {r} {a.kind} {arm} {cycle}: {start.get('why', 'started')}", flush=True)
                n += 1
                time.sleep(a.settle)
    prepare(a.adb, "lost", networks)


def rust_events_text(text):
    """The client's rows as (ms from its start, event, frame, bytes, note)."""
    events = []
    for line in text.splitlines()[1:]:
        t, event, frame, size, note = line.split("\t")
        events.append((int(t) / 1000, event, None if frame == "-" else int(frame), None if size == "-" else int(size), note))
    return sorted(events, key=lambda e: e[0])


def cuts_text(text):
    """The cutter's lines (cut.c): ns on both device clocks before and after, and the command's exit."""
    keys = ("monotonic", "realtime", "monotonic_after", "realtime_after", "exit")
    return [dict(zip(keys, map(int, line.split()))) for line in text.splitlines() if line.strip()]


def from_rust(events, cuts):
    """Arrivals, the cuts on the rows' clock, and what the client did: dials, moves, frames whole twice and their bytes."""
    start = next(int(note.split("=")[1]) for _, e, _, _, note in events if e == "clock")
    issued = next((t for t, e, *_ in events if e in ("ask", "fill")), None)
    whole = {f: b for _, e, f, b, _ in events if e == "last_byte"}
    twice = [b for _, e, _, b, _ in events if e == "again"]
    return {"issuedAt": issued, "arrivals": sorted(t for t, e, *_ in events if e == "last_byte"),
            "cuts": [(c["monotonic"] - start) / 1e6 for c in cuts], "frames": len(whole),
            "redials": sum(e == "dial" for _, e, *_ in events) - 1, "moves": sum(e == "move" for _, e, *_ in events),
            "twice_bytes": sum(b or 0 for b in twice), "needed_bytes": sum(b or 0 for b in whole.values())}


def from_page(result, cuts):
    """Arrivals on the page's clock, and the cutter's realtime stamps put on it by the page's `clock` pairs."""
    wall_less_page = statistics.mean(c["wall"] - c["at"] for c in result["clock"])
    return {"issuedAt": result["issuedAt"], "arrivals": sorted(f["at"] for f in result["frames"]),
            "cuts": [c["realtime"] / 1e6 - wall_less_page for c in cuts], "frames": len(result["frames"]),
            "redials": len(result.get("resumedAt") or []), "moves": None, "twice_bytes": None, "needed_bytes": None}


def longest_gap(arrivals, start, end):
    gaps = [b - a for a, b in zip(arrivals, arrivals[1:]) if a < end and b > start]
    return max(gaps) if gaps else None


def wait_at_change(t):
    """The longest gap between arrivals over the change's window less the longest before the change."""
    change = t["cuts"][0]
    arrivals = sorted([t["issuedAt"]] + t["arrivals"])
    usual = longest_gap([x for x in t["arrivals"] if x < change], -float("inf"), float("inf")) or 0
    gap = longest_gap(arrivals, change, change + WINDOW_MS)
    return None if gap is None else round(gap - usual), round(usual)


def unfinished(row):
    """A client that did not end its frames in 120 s: an outcome of the change, not of the harness."""
    if row["arm"] == "page":
        return row.get("why") == "not done in 120 s"
    return row.get("exit") != 0 and "timed out" in row.get("stderr", "")


def void(row, cuts, kind):
    if "why" in row.get("start", {}):
        return row["start"]["why"]
    if row["arm"] == "page" and row.get("result") is None and not unfinished(row):
        return row.get("why", "no result")
    if row["arm"] != "page" and row.get("exit") != 0 and not unfinished(row):
        return f"exit {row.get('exit')}"
    if row["arm"] == "page" and row.get("network") != KINDS[kind].starts_on.lower():
        return f"started on {row.get('network')}"
    if cuts is None or len(cuts) != len(cuts_of(kind)) or any(c["exit"] != 0 for c in cuts):
        return "a cut missing or failed"
    return None


def verdict(diffs):
    """One arm against the reconnect on one kind and cycle, from paired differences (arm less reconnect, ms)."""
    n = len(diffs)
    shorter = sum(d <= -TIE_MS for d in diffs)
    longer = sum(d >= TIE_MS for d in diffs)
    need = max(MOST, (3 * n + 3) // 4) if n >= 8 else n
    if n and shorter >= need:
        return "shorter"
    if n and longer >= need:
        return "longer"
    if n and n - shorter - longer >= need:
        return "within 0.1 s"
    return "not decided at this n"


def read_try(d, row, kind):
    cuts = None
    if row.get("cuts"):
        with open(os.path.join(d, "rows", row["cuts"])) as f:
            cuts = cuts_text(f.read())
    why = void(row, cuts, kind)
    if why:
        return {"void": why}
    if unfinished(row):
        return {"void": None, "failed": "not done in 120 s", "wait": None}
    if row["arm"] == "page":
        t = from_page(row["result"], cuts)
    else:
        with open(os.path.join(d, "rows", row["rows"])) as f:
            t = from_rust(rust_events_text(f.read()), cuts)
    if t["frames"] < FRAMES[row["cycle"]]:
        return {"void": None, "failed": f"{t['frames']} of {FRAMES[row['cycle']]} frames whole", "wait": None}
    wait, usual = wait_at_change(t)
    twice = None if t["needed_bytes"] is None else round(1 + t["twice_bytes"] / t["needed_bytes"], 3)
    return {"void": None, "failed": None, "wait": wait, "usual": usual, "redials": t["redials"], "moves": t["moves"], "sent_per_needed": twice}


def difference(wait, reconnect):
    """Arm less reconnect, ms; a failed try is an endless wait, and two failed ones are the same outcome."""
    return 0 if wait == reconnect == float("inf") else wait - reconnect


def read(a):
    with open(os.path.join(a.dir, "tries.jsonl")) as f:
        lines = [json.loads(line) for line in f if line.strip()]
    kind = next(x["kind"] for x in lines if "plan" in x)
    cells = {}
    for row in (x for x in lines if "try" in x):
        m = read_try(a.dir, row, kind)
        print(json.dumps({"try": row["try"], "round": row["round"], "kind": kind, "arm": row["arm"], "cycle": row["cycle"], **m}))
        if m["void"] is None:
            cells.setdefault((row["cycle"], row["round"]), {})[row["arm"]] = float("inf") if m["failed"] else m["wait"]
    for cycle in CYCLES:
        rounds = [v for (c, _), v in sorted(cells.items()) if c == cycle]
        own = {arm: [r[arm] for r in rounds if arm in r] for arm in ARMS}
        for arm in ARMS[1:]:
            diffs = [difference(r[arm], r["reconnect"]) for r in rounds if arm in r and "reconnect" in r]
            print(json.dumps({"kind": kind, "cycle": cycle, "arm": arm, "against": "reconnect", "n": len(diffs),
                              "median_diff": statistics.median_low(diffs) if diffs else None, "diffs": diffs,
                              "median": {x: statistics.median(v) if v else None for x, v in own.items()},
                              "failed": {x: sum(w == float("inf") for w in v) for x, v in own.items()},
                              "verdict": verdict(diffs)}))


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--kind", required=True, choices=sorted(KINDS))
    r.add_argument("--cell", required=True, help="a checkout holding lab/phone/devtools.py and lab/session-survival")
    r.add_argument("--out", required=True)
    r.add_argument("--adb", default="adb")
    r.add_argument("--port", type=int, default=9222)
    r.add_argument("--app", required=True)
    r.add_argument("--base", required=True, help="the static host the emulator reaches, serving the page's tree")
    r.add_argument("--url", required=True, help="the server's raw QUIC URL as the emulator dials it")
    r.add_argument("--cert-sha256", required=True)
    r.add_argument("--seed", type=int, default=20261226)
    r.add_argument("--rounds", type=int, default=15)
    r.add_argument("--settle", type=float, default=5)
    r.add_argument("--arms", type=lambda v: v.split(","), default=list(ARMS), help="a subset of ARMS, comma-separated")
    r.add_argument("--cycles", type=lambda v: v.split(","), default=list(CYCLES))
    d = sub.add_parser("read")
    d.add_argument("dir")
    a = ap.parse_args(argv)
    {"run": run, "read": read}[a.cmd](a)


if __name__ == "__main__":
    main()
