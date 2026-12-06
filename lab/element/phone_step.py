#!/usr/bin/env python3
"""Cell S of docs/design/us-element.md §6: element-step's page on the phone, a fresh browser an open, the device log per open.

usage: phone_step.py run phone|dry CLIPS OUT [--rounds N]   OUT/rows.jsonl, and on the phone OUT/logcat.txt
       phone_step.py read OUT [--plant K | --exact]        the verdict in OUT/summary.json; exits 1 if the claim fails
"""
import argparse
import json
import statistics
import sys
import threading
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "devices"), str(HERE.parent / "scripts")]
from hwclip import PORT, WAIT_S, Headless, Phone, decoders, hardware_run, visit  # noqa: E402
from order import order  # noqa: E402

GROUPS = (1, 8, 16)
KINDS = ("forward", "back", "random")
SLOW_PERIODS = 1.3


def run(device_kind, clips, out, rounds):
    out.mkdir(parents=True, exist_ok=True)
    rows_path = out / "rows.jsonl"
    rows_path.unlink(missing_ok=True)
    device = Phone(out) if device_kind == "phone" else Headless(out)
    ended = threading.Event()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, body, kind):
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            name = self.path.split("?")[0].lstrip("/")
            if name == "step.html":
                return self.reply((HERE / name).read_bytes(), "text/html")
            if name.endswith(".mp4") and (clips / name).is_file():
                return self.reply((clips / name).read_bytes(), "video/mp4")
            self.send_error(404)

        def do_POST(self):
            row = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            row.update({k: int(row[k]) for k in ("g", "round", "seq")}, temperature=device.temperature(), device=device.device)
            with rows_path.open("a") as fh:
                fh.write(json.dumps(row) + "\n")
            moves = row.get("moves", [])
            wrong = sum(m["read"] != m["asked"] for m in moves)
            print(f"  open {row['seq']}: G {row['g']}, {row.get('error') or f'{wrong} of {len(moves)} moves not exact'}", flush=True)
            self.reply(b"{}", "application/json")
            ended.set()

    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        if not visit(device, urls(rounds), ended):
            sys.exit(f"stopped: no row from the page in {WAIT_S} s; {rows_path} holds what landed")
    finally:
        server.shutdown()
        device.leave()


def urls(rounds):
    """Each round's opens in a Williams row over G; T0 first in even rounds (element-step.md §1)."""
    opens = [(r, g) for r in range(rounds) for g in order(GROUPS, r)]
    return [f"http://127.0.0.1:{PORT}/step.html?" + urlencode(dict(clip=f"g{g}.mp4", g=g, round=r, first="TM" if r % 2 else "T0", seq=i))
            for i, (r, g) in enumerate(opens)]


def spread(v):
    v = sorted(v)
    return dict(median=round(statistics.median(v), 2), p90=round(v[int(0.9 * (len(v) - 1))], 2), n=len(v)) if v else dict(n=0)


def verdict(rows, log_lines):
    """§6's cell S over hardware opens, or over every open when none is hardware."""
    for r in rows:
        names = decoders(log_lines, r["start"], r["end"])
        r["decoders"] = sorted(names)
        r["path"] = "hardware" if hardware_run(names) else "software" if names else "none named"
    paths = {p: sum(r["path"] == p for r in rows) for p in ("hardware", "software", "none named")}
    counted = [r for r in rows if r["path"] == "hardware"] or rows
    exact, slow, cost, per_open = defaultdict(lambda: dict(moves=0, unread=0, wrong=[])), defaultdict(int), defaultdict(list), defaultdict(list)
    for r in counted:
        for m in r.get("moves", []):
            e = exact[f"G{r['g']} {m['rule']}"]
            e["moves"] += 1
            e["unread"] += m["read"] is None
            if m["read"] is not None and m["read"] != m["asked"]:
                e["wrong"].append([r["seq"], m["kind"], m["asked"], m["read"]])
            if m["kind"] in KINDS:
                key = f"G{r['g']} {m['kind']}"
                cost[key].append(m["callbackMs"])
                slow[key] += m["callbackMs"] is None or m["callbackMs"] > SLOW_PERIODS * r["periodMs"]
        for kind in KINDS:
            times = [m["callbackMs"] for m in r.get("moves", []) if m["kind"] == kind and m["callbackMs"] is not None]
            if times:
                per_open[f"G{r['g']} {kind}"].append(statistics.median(times))
    moves = sum(e["moves"] for e in exact.values())
    unread = sum(e["unread"] for e in exact.values())
    timed = {k: [x for x in v if x is not None] for k, v in cost.items()}
    widths = {k: max(v) - min(v) for k, v in per_open.items()}
    differs = {}
    for g in GROUPS[1:]:
        for kind in KINDS:
            k, ref = f"G{g} {kind}", f"G1 {kind}"
            if timed.get(k) and timed.get(ref):
                diff = statistics.median(timed[k]) - statistics.median(timed[ref])
                differs[k] = dict(minus_g1=round(diff, 2), bound=round(max(widths[k], widths[ref]), 2),
                                  differs=abs(diff) > max(widths[k], widths[ref]))
    return dict(
        opens=len(rows), paths=paths, counted="hardware" if paths["hardware"] else "every open (none hardware)",
        errors=[[r["seq"], r["error"]] for r in rows if "error" in r],
        decoders=sorted({n for r in rows for n in r["decoders"]}),
        device=rows[0]["device"] if rows else None, user_agent=next((r["userAgent"] for r in rows if "userAgent" in r), None),
        period_ms=spread([r["periodMs"] for r in counted if "periodMs" in r]),
        temperature=spread([r["temperature"] for r in rows if r.get("temperature") is not None]),
        void=moves == 0 or unread > 0.01 * moves, moves=moves, unread=unread, exact=dict(exact),
        callback_ms={k: spread(v) | dict(no_callback=len(cost[k]) - len(v), slow=slow[k]) for k, v in sorted(timed.items())},
        differs_from_g1=differs,
        loop={f"G{g}": sorted({f"{r['loop']['dropped']}/{r['loop']['total']}" for r in counted if r["g"] == g and "loop" in r}) for g in GROUPS},
    )


def claims(s, plant, want_exact):
    """The planted round: every move asked K read K + 1, at every G and rule, and no other move wrong; --exact: none wrong."""
    wrong = [w for e in s["exact"].values() for w in e["wrong"]]
    out = {"no open failed, the cell not void": not s["errors"] and not s["void"]}
    if plant is not None:
        out[f"every wrong move was asked {plant} and read {plant + 1}"] = all(w[2:] == [plant, plant + 1] for w in wrong)
        out["the plant read wrong at every G and rule"] = len(s["exact"]) == 2 * len(GROUPS) and all(e["wrong"] for e in s["exact"].values())
    if want_exact:
        out["every move read the frame asked"] = not wrong
    return out


def read(out_dir, plant, want_exact):
    rows = [json.loads(line) for line in (out_dir / "rows.jsonl").read_text().splitlines()]
    log = out_dir / "logcat.txt"
    s = verdict(rows, log.read_text(errors="replace").splitlines() if log.exists() else [])
    s["claims"] = claims(s, plant, want_exact)
    (out_dir / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    print(f"{s['opens']} opens, paths {s['paths']}, counted {s['counted']}, decoders {s['decoders']}, {s['moves']} moves, {s['unread']} unread")
    for k, e in s["exact"].items():
        print(f"  {k}: {e['moves']} moves, {e['unread']} unread, {len(e['wrong'])} wrong")
    for k, c in s["callback_ms"].items():
        print(f"  {k}: to the callback {c}")
    for k, ok in s["claims"].items():
        print(f"  {'ok  ' if ok else 'FAIL'} {k}")
    return all(s["claims"].values())


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("device", choices=("phone", "dry"))
    r.add_argument("clips", type=Path)
    r.add_argument("out", type=Path)
    r.add_argument("--rounds", type=int, default=6)
    d = sub.add_parser("read")
    d.add_argument("out", type=Path)
    d.add_argument("--plant", type=int)
    d.add_argument("--exact", action="store_true")
    a = p.parse_args()
    if a.cmd == "run":
        run(a.device, a.clips, a.out, a.rounds)
    elif not read(a.out, a.plant, a.exact):
        sys.exit(1)


if __name__ == "__main__":
    main()
