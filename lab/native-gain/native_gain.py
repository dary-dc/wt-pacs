#!/usr/bin/env python3
"""The page as shipped against our own Rust transport at a network change, on one Android emulator: `run` interleaves
the arms' tries in a seeded order, `read` gives each moment's wait by one rule for every arm.
docs/app/evidence/native-gain-android.md. Standard library only.

  native_gain.py run --cell DIR --out DIR --app PKG/ACTIVITY --base URL --url URL --cert-sha256 HEX [--seed N] [--rounds 8]
  native_gain.py read DIR
"""
import argparse
import json
import os
import random
import statistics
import subprocess
import sys
import time

ARMS = ("page", "native", "reconnect", "migrate")
CYCLES = ("read", "fill")
FRAMES = 60
PACE_MS = 1000
JUMP = (8, 40)
LOSS_MS = {"read": 7900, "fill": 300}
BACK_AFTER_MS = 12000
TIE_MS = 100
MOST = 6
CLIENT = "/data/local/tmp/switch-client"
CUT, CUTS = "/data/local/tmp/cut", "/data/local/tmp/cuts.txt"
CUT_ASK, CUT_AFTER_ASK_MS, PLACED_MS = 7, 900, 50


def orders(rounds, seed, cycles=CYCLES):
    tries = [(arm, cycle) for cycle in cycles for arm in ARMS]
    rng = random.Random(seed)
    return [rng.sample(tries, len(tries)) for _ in range(rounds)]


def page_url(base, cycle):
    if cycle == "read":
        return f"{base}/lab/session-survival/index.html?variant=built&fill={FRAMES}&pace={PACE_MS}&jump={JUMP[0]}:{JUMP[1]}"
    return f"{base}/lab/session-survival/index.html?variant=built&fill={FRAMES}&pace=0"


def client_args(arm, cycle, url, cert, rows):
    mode = {"native": "native", "reconnect": "reconnect", "migrate": "migrate"}[arm]
    loss = LOSS_MS[cycle]
    args = [CLIENT, "--url", url, "--cert-sha256", cert, "--mode", mode, "--trigger", "os", "--frames", f"0-{FRAMES - 1}",
            "--rows", rows, "--timeout-s", "120",
            "--switch", f"{loss}={' '.join(cut_args(False))}",
            "--switch", f"{loss + BACK_AFTER_MS}={' '.join(cut_args(True))}"]
    if cycle == "read":
        return args + ["--ask", "pace", "--pace-ms", str(PACE_MS), "--ahead", "1", "--jump", f"{JUMP[0]}:{JUMP[1]}"]
    return args + ["--ask", "fill"]


def cut_args(on, at="now"):
    return [CUT, CUTS, str(at), "cmd", "wifi", "set-wifi-enabled", "enabled" if on else "disabled"]


def quoted(args):
    return " ".join("'" + a.replace("'", "'\\''") + "'" for a in args)


def wifi(adb, on):
    subprocess.run([adb, "shell", "cmd", "wifi", "set-wifi-enabled", "enabled" if on else "disabled"], check=True)


def page_try(devtools, adb, port, app, url, cycle):
    """One page try: the cuts placed on the page's clock (read: at its frame 7's ask + 900 ms; fill: 300 ms after it can
    ask), run on the device at that moment; the page's result."""
    tab = devtools.open_tab(port, url, adb, app)
    page = devtools.Page(tab["webSocketDebuggerUrl"])
    try:
        opened = time.monotonic()
        while not devtools.evaluate(page, "!!globalThis.__wtpacsReady"):
            if time.monotonic() - opened > 30:
                return {"result": None, "why": "never ready"}
            time.sleep(0.05)
        ready = time.monotonic()
        network = devtools.evaluate(page, "navigator.connection ? navigator.connection.type : null")
        if cycle == "read":
            while (asked := devtools.evaluate(page, f"globalThis.__wtpacsAsks?.[{CUT_ASK}] ?? null")) is None:
                if time.monotonic() - ready > 30:
                    return {"network": network, "result": None, "why": f"frame {CUT_ASK} never asked"}
                time.sleep(0.02)
            loss = asked + CUT_AFTER_ASK_MS
        else:
            loss = devtools.evaluate(page, "globalThis.__wtpacsReadyAt") + LOSS_MS["fill"]
        wall = devtools.evaluate(page, "Date.now() - (performance.timeOrigin + performance.now())")
        switches = []
        for on, at in ((False, loss), (True, loss + BACK_AFTER_MS)):
            switches.append({"to": "wifi" if on else "mobile", "at": at, "wall_less_page": wall})
            subprocess.run([adb, "shell", quoted(cut_args(on, round(at + wall)))], check=False)
        while not devtools.evaluate(page, "!!globalThis.__wtpacsDone"):
            if time.monotonic() - ready > 120:
                return {"network": network, "switches": switches, "result": None, "why": "not done in 120 s"}
            time.sleep(0.5)
        return {"network": network, "switches": switches, "result": devtools.evaluate(page, "globalThis.__wtpacsResult")}
    finally:
        wifi(adb, True)
        page.call("Page.navigate", url="about:blank")
        page.ws.sock.close()


def rust_try(adb, arm, cycle, url, cert, out_rows):
    rows = "/data/local/tmp/native-gain.tsv"
    subprocess.run([adb, "shell", "rm", "-f", rows], check=True)
    started = time.time() * 1000
    done = subprocess.run([adb, "shell", quoted(client_args(arm, cycle, url, cert, rows))], capture_output=True, text=True, timeout=180)
    wifi(adb, True)
    subprocess.run([adb, "pull", rows, out_rows], capture_output=True, check=False)
    return {"exit": done.returncode, "stderr": done.stderr[-2000:], "started": started}


def run(a):
    sys.path.insert(0, os.path.join(a.cell, "lab", "session-survival"))
    import handover  # noqa: E402
    import devtools  # noqa: E402  (the cell's lab/phone, on the path handover.py sets)
    devtools.forward(a.adb, a.port, devtools.webview_socket(a.adb, a.app.split("/")[0]))
    os.makedirs(os.path.join(a.out, "rows"), exist_ok=True)
    plan = orders(a.rounds, a.seed, a.cycles.split(","))
    with open(os.path.join(a.out, "tries.jsonl"), "a") as out:
        out.write(json.dumps({"plan": [[f"{arm}:{cycle}" for arm, cycle in o] for o in plan], "seed": a.seed}) + "\n")
        n = 0
        for r, order in enumerate(plan):
            for arm, cycle in order:
                held = handover.cellular_down(a.adb, a.cellular_down_s)
                subprocess.run([a.adb, "shell", "rm", "-f", CUTS], check=True)
                row = {"try": n, "round": r, "arm": arm, "cycle": cycle, "began": time.time() * 1000, **held}
                if arm == "page":
                    row.update(page_try(devtools, a.adb, a.port, a.app, page_url(a.base, cycle), cycle))
                else:
                    rows = os.path.join(a.out, "rows", f"{n:03d}-{cycle}-{arm}.tsv")
                    row.update(rust_try(a.adb, arm, cycle, a.url, a.cert_sha256, rows), rows=os.path.basename(rows))
                cuts = os.path.join(a.out, "rows", f"{n:03d}-{cycle}-{arm}.cuts")
                if subprocess.run([a.adb, "pull", CUTS, cuts], capture_output=True).returncode == 0:
                    row["cuts"] = os.path.basename(cuts)
                row["ended"] = time.time() * 1000
                out.write(json.dumps(row) + "\n")
                out.flush()
                print(f"try {n} round {r} {arm} {cycle}: cellular up before: {held.get('cellular_up')}", flush=True)
                n += 1
                time.sleep(a.settle)


def rust_events_text(text):
    """The client's rows as (ms from its start, event, frame, note)."""
    events = []
    for line in text.splitlines()[1:]:
        t, event, frame, _, note = line.split("\t")
        events.append((int(t) / 1000, event, None if frame == "-" else int(frame), note))
    return sorted(events, key=lambda e: e[0])


def rust_events(path):
    with open(path) as f:
        return rust_events_text(f.read())


def cuts_text(text):
    """The cutter's lines (cut.c) as dicts of ns on both device clocks, in the order cut."""
    keys = ("monotonic", "realtime", "monotonic_after", "realtime_after", "exit")
    return [dict(zip(keys, map(int, line.split()))) for line in text.splitlines() if line.strip()]


def from_rust(events, cuts=None):
    """The client's rows as the page's result: when it first asked, each frame's arrival, ask and due, the switches
    (the cutter's stamps on the rows' clock when given, else the client's own `switch` rows)."""
    asked, due, frames, switches, seen, ready = {}, {}, [], [], [], []
    issued = None
    for t, event, frame, note in events:
        if event in ("ask", "fill") and issued is None:
            issued = t
        if event == "ask":
            asked.setdefault(frame, t)
        elif event == "due":
            due[frame] = t
        elif event == "last_byte":
            frames.append({"i": frame, "at": t})
        elif event == "switch":
            switches.append(t)
        elif event == "change":
            seen.append(t)
        elif event in ("handshake", "answered"):
            ready.append(t)
    for f in frames:
        f["askedAt"], f["due"] = asked.get(f["i"]), due.get(f["i"])
    if cuts is not None:
        start = next(int(n.split("=")[1]) for _, e, _, n in events if e == "clock")
        switches = [(c["monotonic"] - start) / 1e6 for c in cuts]
    redials = sum(e[1] == "dial" for e in events) - 1
    moves = sum(e[1] == "move" for e in events)
    return {"issuedAt": issued, "frames": frames, "switches": switches, "redials": redials, "moves": moves,
            "seen": seen, "ready": ready}


def from_page(row, cuts=None):
    """The page's result; the switches are the cutter's realtime stamps put on the page's clock by its `clock` pairs
    when given, else the driver's own stamps."""
    res = row["result"]
    frames = []
    for f in res["frames"]:
        asked = f.get("askedAt")
        frames.append({"i": f["i"], "at": f["at"], "askedAt": asked, "due": None if asked is None else asked + PACE_MS})
    events = res.get("events") or []
    seen = [e["at"] for e in events if e.get("kind") == "change" and (e.get("link") or {}).get("type") != "none"]
    ready = [e["at"] for e in events if e.get("kind") == "dial-ready"]
    switches = [s["at"] for s in row["switches"]]
    if cuts is not None:
        wall_less_page = statistics.mean(c["wall"] - c["at"] for c in res["clock"])
        switches = [c["realtime"] / 1e6 - wall_less_page for c in cuts]
    return {"issuedAt": res["issuedAt"], "frames": frames, "switches": switches,
            "redials": len(res["resumedAt"]), "moves": None, "seen": seen, "ready": ready}


def longest_gap(arrivals, start, end):
    gaps = [b - a for a, b in zip(arrivals, arrivals[1:]) if a < end and b > start]
    return max(gaps) if gaps else None


def since(times, start, end):
    """The first of `times` from `start` to `end`, in ms after `start`: when the client saw a network, or a new path was ready."""
    after = [x for x in times if start <= x < end]
    return round(min(after) - start) if after else None


def moments(t, cycle):
    """The wait each moment adds (the longest gap between arrivals over it less the longest before the loss), the jump's
    wait from its ask, and the frames whole after their due time."""
    if not t["switches"] or not t["frames"] or (cycle == "read" and len(t["switches"]) < 2):
        return None
    loss, back = (t["switches"] + [float("inf")])[:2]
    arrivals = sorted([t["issuedAt"]] + [f["at"] for f in t["frames"]])
    before = sorted(f["at"] for f in t["frames"] if f["at"] < loss)
    usual = longest_gap(before, -float("inf"), float("inf")) or 0
    gap = longest_gap(arrivals, loss, back)
    out = {f"loss_{cycle}": None if gap is None else round(gap - usual), "usual": round(usual),
           "seen": since(t["seen"], loss, back), "ready": since(t["ready"], loss, back)}
    if cycle == "read":
        after = longest_gap(arrivals, back, float("inf"))
        out["back"] = None if after is None else round(after - usual)
        j = next((f for f in t["frames"] if f["i"] == JUMP[1]), None)
        out["jump"] = None if j is None or j["askedAt"] is None else round(j["at"] - j["askedAt"])
        late = [f["at"] - f["due"] for f in t["frames"] if f["i"] != JUMP[1] and f["due"] is not None and f["at"] > f["due"]]
        out["late"], out["late_ms"] = len(late), round(sum(late))
        asks = [f["askedAt"] for f in t["frames"] if f["askedAt"] is not None and f["askedAt"] <= loss]
        out["loss_after_ask"] = round(loss - max(asks)) if asks else None
    return out


def void(row):
    if row.get("cellular_up"):
        return "cellular up before the drop"
    if row["arm"] == "page":
        if row.get("result") is None:
            return row.get("why", "no result")
        if row.get("network") not in (None, "wifi"):
            return f"started on {row['network']}"
        return None
    return None if row.get("exit") == 0 else f"exit {row.get('exit')}"


def misplaced(cuts, m, cycle):
    """Why a try's cuts void it: one failed, or a read's loss not at its frame 7's ask + 900 ms within 50 ms."""
    if any(c["exit"] for c in cuts):
        return "a cut did not exit 0"
    if cycle == "read" and (m["loss_after_ask"] is None or abs(m["loss_after_ask"] - CUT_AFTER_ASK_MS) > PLACED_MS):
        return f"the loss placed {m['loss_after_ask']} ms after the last ask"
    return None


def verdict(diffs):
    """A Rust arm against the page on one moment, from its paired differences (Rust less page, ms)."""
    n = len(diffs)
    shorter = sum(d <= -TIE_MS for d in diffs)
    longer = sum(d >= TIE_MS for d in diffs)
    tie = n - shorter - longer
    need = max(MOST, (3 * n + 3) // 4) if n >= 8 else n
    if n and shorter >= need:
        return "native shorter"
    if n and longer >= need:
        return "page shorter"
    if n and tie >= need:
        return "tie"
    return "not decided at this n"


def read(a):
    tries = [json.loads(l) for l in open(os.path.join(a.dir, "tries.jsonl")) if l.strip()]
    tries = [t for t in tries if "try" in t]
    table = {}
    for row in tries:
        why = void(row)
        m = None
        if why is None:
            cuts = None
            if row.get("cuts"):
                with open(os.path.join(a.dir, "rows", row["cuts"])) as f:
                    cuts = cuts_text(f.read())
            t = from_page(row, cuts) if row["arm"] == "page" else from_rust(rust_events(os.path.join(a.dir, "rows", row["rows"])), cuts)
            m = moments(t, row["cycle"])
            why = None if m else "the switches not seen"
            if m and cuts is not None:
                why = misplaced(cuts, m, row["cycle"])
                m["cut_ms"] = round((cuts[0]["monotonic_after"] - cuts[0]["monotonic"]) / 1e6)
            if m:
                m.update(redials=t["redials"], moves=t["moves"])
        print(json.dumps({"try": row["try"], "round": row["round"], "arm": row["arm"], "cycle": row["cycle"], "void": why, **(m or {})}))
        if m and why is None:
            table.setdefault((row["round"], row["cycle"]), {})[row["arm"]] = m
    names = ("loss_read", "jump", "back", "late_ms", "loss_fill")
    for arm in ARMS[1:]:
        for name in names:
            diffs = [cell[arm][name] - cell["page"][name] for cell in table.values()
                     if "page" in cell and arm in cell and cell[arm].get(name) is not None and cell["page"].get(name) is not None]
            own = [cell[arm][name] for cell in table.values() if arm in cell and cell[arm].get(name) is not None]
            page = [cell["page"][name] for cell in table.values() if "page" in cell and cell["page"].get(name) is not None]
            print(json.dumps({"arm": arm, "moment": name, "n": len(diffs),
                              "median_diff": statistics.median(diffs) if diffs else None,
                              "diffs": diffs, "arm_range": [min(own), max(own)] if own else None,
                              "page_range": [min(page), max(page)] if page else None, "verdict": verdict(diffs)}))


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--cell", required=True, help="a checkout of the web view cell's tools")
    r.add_argument("--out", required=True)
    r.add_argument("--adb", default="adb")
    r.add_argument("--port", type=int, default=9222)
    r.add_argument("--app", required=True)
    r.add_argument("--base", required=True, help="the static host the emulator reaches, serving this repository")
    r.add_argument("--url", required=True, help="the server's raw QUIC URL as the emulator dials it")
    r.add_argument("--cert-sha256", required=True)
    r.add_argument("--seed", type=int, default=20261225)
    r.add_argument("--rounds", type=int, default=8)
    r.add_argument("--cycles", default=",".join(CYCLES))
    r.add_argument("--settle", type=float, default=10)
    r.add_argument("--cellular-down-s", type=float, default=90)
    d = sub.add_parser("read")
    d.add_argument("dir")
    a = ap.parse_args(argv)
    {"run": run, "read": read}[a.cmd](a)


if __name__ == "__main__":
    main()
