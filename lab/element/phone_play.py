#!/usr/bin/env python3
"""Protocol B's cells P, F and M (docs/design/us-element.md §6): play.html, a fresh browser an open, the device log per open.

usage: phone_play.py run phone|dry P|F|M FORMS OUT [--rounds N] [--seconds S] [--mutate drop|delay|idle]
       phone_play.py read P|F|M OUT [--expect software|phone|drop|delay|idle] [--against CLEAN]
FORMS is play_forms.mjs's output; OUT gets rows.jsonl, and on the phone logcat.txt; read writes OUT/summary.json.
"""
import argparse
import json
import statistics
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "lab/devices")]
from hwclip import COMPARED, PORT, WAIT_S, Headless, Phone, Sampler, decoders, hardware_run, mirrored, pair, per_frame_ms, spread, visit  # noqa: E402

SERVED = ("lab/devices/hwclip-worker.js", "client/decode/av1-payload.js")
LOOPS, SLACK_S, DELAY_MS = 3, 0.25, 100
OPENS_WITHOUT_DROPS = 9 / 10


def opens(cell, rounds, seconds, mutate):
    """Each open's query, seq its place in the cell's order: P alternates the forms; F runs E W W E a round; M runs E, W and S each
    twice a round, mirrored, the first arm rotated a round."""
    if cell == "P":
        forms = ["E420-drop"] if mutate == "drop" else ["E420", "E400"]
        runs = [dict(form=f, arm="E", round=r) for r in range(rounds) for f in (forms if r % 2 == 0 else forms[::-1])]
    elif mutate == "idle":
        runs = [dict(form="E420", arm="E", round=r, mutate=m) for r in range(rounds) for m in ("", "idle")]
    elif cell == "F":
        runs = [dict(form="E420", arm=a, round=r, run=k) for r in range(rounds) for k, a in enumerate("EWWE")]
    else:
        runs = [dict(form="E420", arm=a, round=r, run=k) for r in range(rounds) for k, a in enumerate(mirrored(("E", "W", "S"), r))]
    out = []
    for i, x in enumerate(runs):
        extra = dict(mutate=mutate) if mutate and "mutate" not in x else {}
        out.append(dict(cell=cell, seq=i, seconds=seconds, **x, **extra))
    return out


def run(device_kind, cell, forms_dir, out, rounds, seconds, mutate, hardware):
    out.mkdir(parents=True, exist_ok=True)
    rows_path = out / "rows.jsonl"
    rows_path.unlink(missing_ok=True)
    device = Phone(out) if device_kind == "phone" else Headless(out)
    sampler = Sampler(device, page="play.html")
    ended, lock = threading.Event(), threading.Lock()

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
            if name == "play.html":
                return self.reply((HERE / name).read_bytes(), "text/html")
            if name in SERVED:
                return self.reply((ROOT / name).read_bytes(), "text/javascript")
            if "/" not in name and (forms_dir / name).is_file():
                return self.reply((forms_dir / name).read_bytes(), "application/octet-stream")
            self.send_error(404)

        def do_POST(self):
            kind = self.path.strip("/")
            row = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            row["kind"] = kind
            if kind == "mark":
                row.update(getattr(sampler, row["at"])())
            if kind == "open":
                row.update(temperature=device.temperature(), device=device.device)
                print(f"  open {row['seq']}: {row['cell']} {row['form']} {row['arm']}: {brief(row)}", flush=True)
            with lock, rows_path.open("a") as fh:
                fh.write(json.dumps(row) + "\n")
            self.reply(b"{}", "application/json")
            if kind == "open":
                ended.set()

    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    urls = [f"http://127.0.0.1:{PORT}/play.html?" + urlencode({**o, **({"hardware": hardware} if hardware else {})})
            for o in opens(cell, rounds, seconds, mutate)]
    try:
        if not visit(device, urls, ended):
            sys.exit(f"stopped: no row from the page in {WAIT_S} s; {rows_path} holds what landed")
    finally:
        sampler.stop.set()
        server.shutdown()
        device.leave()


def brief(row):
    if "error" in row and row["error"]:
        return f"error {row['error']}"
    keys = ("loopsMs", "dropped", "total", "firstMs", "shown", "late")
    return ", ".join(f"{k} {round(row[k], 1) if isinstance(row[k], float) else row[k]}" for k in keys if k in row)


def load(out_dir):
    rows = [json.loads(line) for line in (out_dir / "rows.jsonl").read_text().splitlines()]
    log = out_dir / "logcat.txt"
    lines = log.read_text(errors="replace").splitlines() if log.exists() else []
    marks = {(int(r["seq"]), r["at"]): r for r in rows if r["kind"] == "mark"}
    out = []
    for r in (r for r in rows if r["kind"] == "open"):
        names = decoders(lines, r["wallStart"], r["wallEnd"])
        r["decoders"] = sorted(names)
        r["path"] = "hardware" if hardware_run(names) else "software" if names else "none named"
        r["marks"] = {k: marks.get((int(r["seq"]), k), {}) for k in ("start", "end", "after")}
        r["round"], r["seq"] = int(r["round"]), int(r["seq"])
        out.append(r)
    return out


def costs(r, frames):
    """The run's CPU ms a frame by process kind and thread, ms a second, and PSS growth in MiB over its start (peak, after collection)."""
    start, end, after = (r["marks"][k] for k in ("start", "end", "after"))
    cpu = end.get("cpuS", {})
    out = dict(cpuMsPerFrame=per_frame_ms(cpu, frames), cpuMsPerSecond=per_frame_ms(cpu, end.get("seconds")),
               renderer=sum(v for k, v in cpu.items() if k.startswith("renderer/")))
    if start.get("pssKb") and end.get("peakPssKb"):
        out["pssPeakMiB"] = round((end["peakPssKb"] - start["pssKb"]) / 1024, 1)
    if start.get("pssKb") and after.get("afterCollectionPssKb"):
        out["pssAfterMiB"] = round((after["afterCollectionPssKb"] - start["pssKb"]) / 1024, 1)
    out["collected"] = bool(after.get("collected"))
    return out


def by_kind(rows, key):
    kinds = {}
    for c in rows:
        for k, v in c[key].items():
            kinds.setdefault(k, []).append(v)
    return {k: spread(v) for k, v in sorted(kinds.items())}


def cell_p(rows, frames):
    """Per form: hardware, and *without dropped frames* in at least 9 of 10 opens; gaps, CPU and PSS described."""
    out = {}
    budget_ms = 1000 * (LOOPS * frames / 32 + SLACK_S)
    for form in sorted({r["form"] for r in rows}):
        rs = [r for r in rows if r["form"] == form]
        each = []
        for r in rs:
            if r.get("error"):
                each.append(dict(seq=r["seq"], error=r["error"]))
                continue
            stall = r["loopsMs"] is None or r["loopsMs"] > budget_ms
            clean = not stall and r["dropped"] == 0 and r["total"] >= LOOPS * frames
            each.append(dict(seq=r["seq"], path=r["path"], stall=stall, withoutDrops=clean, dropped=r["dropped"], total=r["total"],
                             loopsMs=r["loopsMs"], gaps=r["gaps"], **costs(r, r["total"] - r["dropped"])))
        ok = [e for e in each if "error" not in e]
        out[form] = dict(
            opens=len(rs), errors=len(rs) - len(ok), paths={p: sum(e["path"] == p for e in ok) for p in ("hardware", "software", "none named")},
            decoders=sorted({d for r in rs for d in r["decoders"]}), withoutDrops=sum(e["withoutDrops"] for e in ok),
            stalls=sum(e["stall"] for e in ok), loopsMs=spread([e["loopsMs"] for e in ok if e["loopsMs"] is not None]),
            budgetMs=round(budget_ms), dropped=sorted({f"{e['dropped']}/{e['total']}" for e in ok}),
            gaps=dict(opens=sum(e["gaps"]["count"] > 0 for e in ok), largest=max((e["gaps"]["largest"] for e in ok), default=0)),
            cpuMsPerFrame=by_kind(ok, "cpuMsPerFrame"), pssPeakMiB=spread([e["pssPeakMiB"] for e in ok if "pssPeakMiB" in e]),
            pssAfterMiB=spread([e["pssAfterMiB"] for e in ok if "pssAfterMiB" in e]), opensDetail=each)
        out[form]["verdict"] = dict(
            hardware=out[form]["paths"]["hardware"] > 0 and not out[form]["paths"]["software"],
            withoutDroppedFrames=len(rs) > 0 and out[form]["withoutDrops"] >= OPENS_WITHOUT_DROPS * len(rs))
    return out


def rounds_of(rows):
    out = {}
    for r in rows:
        out.setdefault(r["round"], []).append(r)
    return [sorted(v, key=lambda r: r["seq"]) for _, v in sorted(out.items())]


def cell_f(rows):
    """The median paired difference E − W a round (each arm's two opens averaged), its range and n, against the A/A spread: the
    largest |W − W| of a round. Inside the spread it is a tie; inside one display period it is said so."""
    diffs, aa, periods, firsts = [], [], [], {"E": [], "W": []}
    for rs in rounds_of(rows):
        ms = {a: [r["firstMs"] for r in rs if r["arm"] == a and not r.get("error")] for a in "EW"}
        for a in "EW":
            firsts[a] += ms[a]
        if len(ms["E"]) == 2 and len(ms["W"]) == 2:
            diffs.append(statistics.mean(ms["E"]) - statistics.mean(ms["W"]))
            aa.append(abs(ms["W"][1] - ms["W"][0]))
        periods += [r["periodMs"] for r in rs if r.get("periodMs")]
    d = spread(diffs)
    bound = round(max(aa), 1) if aa else None
    period = statistics.median(periods) if periods else None
    out = dict(rounds=len(diffs), errors=[[r["seq"], r["error"]] for r in rows if r.get("error")],
               paths={a: sorted({r["path"] for r in rows if r["arm"] == a}) for a in "EW"},
               decoders={a: sorted({n for r in rows if r["arm"] == a for n in r["decoders"]}) for a in "EW"},
               firstMs={a: spread(v) for a, v in firsts.items()}, eMinusW=d, aaSpreadMs=bound, periodMs=period,
               callbackMs=spread([r["callbackMs"] for r in rows if r["arm"] == "E" and "callbackMs" in r]),
               presentationMs=spread([r["presentationMs"] for r in rows if r["arm"] == "E" and r.get("presentationMs") is not None]))
    if diffs:
        m = d["median"]
        out["verdict"] = ("a tie, inside the A/A spread" if abs(m) <= bound else "E later" if m > 0 else "W later") + (
            ", and inside one display period" if period and abs(m) <= period else "")
    return out


def cell_m(rows, frames_of):
    """Per arm: CPU ms a frame shown, ms a second, PSS growth; then the arms paired within a round (E − W, S − W, S − E), on the
    renderer's CPU ms a frame shown and the total's, against the larger of the two arms' A/A spreads (each its two runs of a round)."""
    out = {}
    for arm in sorted({r["arm"] for r in rows}):
        for mutated in sorted({bool(r.get("mutate")) for r in rows if r["arm"] == arm}):
            rs = [r for r in rows if r["arm"] == arm and bool(r.get("mutate")) == mutated and not r.get("error")]
            each = [dict(seq=r["seq"], round=r["round"], shown=r["shown"], **costs(r, frames_of(r))) for r in rs]
            name = f"{arm} {rs[0]['mutate']}" if mutated and rs else arm
            out[name] = dict(
                runs=len(rs), errors=[[r["seq"], r["error"]] for r in rows if r["arm"] == arm and r.get("error")],
                paths=sorted({r["path"] for r in rs}), decoders=sorted({n for r in rs for n in r["decoders"]}),
                accelerations=sorted({str((r.get("config") or {}).get("hardwareAcceleration")) for r in rs if r["arm"] != "E"}),
                shown=spread([e["shown"] for e in each]), late=spread([r["late"] for r in rs if "late" in r]),
                dropped=spread([r["dropped"] for r in rs if "dropped" in r]),
                cpuMsPerFrame=by_kind(each, "cpuMsPerFrame"), cpuMsPerSecond=by_kind(each, "cpuMsPerSecond"),
                rendererCpuS=spread([e["renderer"] for e in each]),
                pssPeakMiB=spread([e["pssPeakMiB"] for e in each if "pssPeakMiB" in e]),
                pssAfterMiB=spread([e["pssAfterMiB"] for e in each if "pssAfterMiB" in e]),
                collected=all(e["collected"] for e in each), runsDetail=each)
    per_round = [{a: [costs(r, frames_of(r))["cpuMsPerFrame"] for r in rs if r["arm"] == a] for a in "EWS"}
                 for rs in rounds_of([r for r in rows if not r.get("mutate") and not r.get("error")])]
    paired = {f"{a} - {b}": {w: pair(per_round, a, b, COMPARED[w]) for w in ("renderer", "gpu", "codec", "total")}
              for a, b in (("E", "W"), ("S", "W"), ("S", "E"))}
    return out, {k: v for k, v in paired.items() if v["renderer"].get("n") != 0}


def summary(cell, out_dir):
    rows = load(out_dir)
    meta = json.loads((out_dir / "forms.json").read_text()) if (out_dir / "forms.json").exists() else {"frames": 21}
    s = dict(cell=cell, frames=meta["frames"], opens=len(rows), device=rows[0]["device"] if rows else None,
             userAgent=next((r["userAgent"] for r in rows if r.get("userAgent")), None),
             temperature=spread([r["temperature"] for r in rows if r.get("temperature") is not None]))
    if cell == "P":
        s["forms"] = cell_p(rows, meta["frames"])
    elif cell == "F":
        s["first"] = cell_f(rows)
    else:
        s["arms"], s["paired"] = cell_m(rows, lambda r: r["shown"])
    return s


def expect(cell, s, kind, clean=None):
    """The dry run's claims: what each run must read before the phone's run counts."""
    claims = {}
    if cell == "P":
        f = s["forms"]
        claims["every open ran, with no page error"] = all(x["opens"] and not x["errors"] for x in f.values())
        if kind == "software":
            claims["the counters run on across the loops: totalVideoFrames at least 3 clips' frames in every open"] = all(
                all(e.get("total", 0) >= LOOPS * s["frames"] for e in x["opensDetail"]) for x in f.values())
            claims["the drop counter read on every open (its count a measurement, not claimed here)"] = all(
                all(isinstance(e.get("dropped"), int) for e in x["opensDetail"]) for x in f.values())
            claims["CPU and PSS read on every open"] = all(
                all(e.get("cpuMsPerFrame") and "pssPeakMiB" in e and e["collected"] for e in x["opensDetail"]) for x in f.values())
        if kind == "drop":
            claims["a dropped frame counts: no open of E420-drop reads without dropped frames"] = f["E420-drop"]["withoutDrops"] == 0
    if cell == "F":
        x = s["first"]
        claims["every open ran, with no page error"] = not x["errors"] and x["rounds"] > 0
        if kind == "software":
            claims["both arms timed, E's frame callback kept beside"] = x["firstMs"]["E"]["n"] and x["firstMs"]["W"]["n"] and x["callbackMs"]["n"]
        if kind == "delay":
            c = clean["first"]
            moved = x["eMinusW"]["median"] - c["eMinusW"]["median"]
            claims[f"a {DELAY_MS} ms delay on E shows: E - W moved by {round(moved, 1)} ms, at least {DELAY_MS} less both A/A spreads"] = (
                moved >= DELAY_MS - x["aaSpreadMs"] - c["aaSpreadMs"])
    if cell == "M":
        a = s["arms"]
        claims["every run ran, with no page error"] = all(x["runs"] and not x["errors"] for x in a.values())
        if kind == "software":
            claims["every arm showed frames"] = all(a[k]["shown"]["n"] and a[k]["shown"]["low"] > 0 for k in "EWS")
            claims["CPU read for the renderer's threads, PSS at the peak and after a collection"] = all(
                any(k.startswith("renderer/") for k in a[arm]["cpuMsPerFrame"]) and a[arm]["pssPeakMiB"]["n"] == a[arm]["runs"] and a[arm]["collected"]
                for arm in "EWS")
            claims["the arms alike but for the decoder: S asked prefer-software, W the hardware arm's preference"] = (
                a["S"]["accelerations"] == ["prefer-software"] and a["W"]["accelerations"] not in ([], ["prefer-software"]))
            claims["E - W, S - W and S - E paired within a round"] = sorted(s["paired"] or {}) == ["E - W", "S - E", "S - W"]
        if kind == "idle":
            claims["an idle loop reads lower: the renderer's CPU over the run below the playing run's, every round"] = (
                a["E idle"]["rendererCpuS"]["high"] < a["E"]["rendererCpuS"]["low"])
    if kind == "phone":
        claims["the page reported every open"] = s["opens"] > 0
    return claims


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="step", required=True)
    r = sub.add_parser("run")
    r.add_argument("device", choices=("phone", "dry"))
    r.add_argument("cell", choices=("P", "F", "M"))
    r.add_argument("forms", type=Path)
    r.add_argument("out", type=Path)
    r.add_argument("--rounds", type=int, default=10)
    r.add_argument("--seconds", type=int, default=90)
    r.add_argument("--mutate", choices=("drop", "delay", "idle"))
    r.add_argument("--hardware", help="the dry run stands another acceleration in for W's prefer-hardware")
    d = sub.add_parser("read")
    d.add_argument("cell", choices=("P", "F", "M"))
    d.add_argument("out", type=Path)
    d.add_argument("--expect", choices=("software", "phone", "drop", "delay", "idle"))
    d.add_argument("--against", type=Path, help="the clean run a --expect delay is read against")
    a = p.parse_args()
    if a.step == "run":
        run(a.device, a.cell, a.forms, a.out, a.rounds, a.seconds, a.mutate, a.hardware)
        (a.out / "forms.json").write_bytes((a.forms / "forms.json").read_bytes())
        return
    s = summary(a.cell, a.out)
    if a.expect:
        clean = summary(a.cell, a.against) if a.against else None
        s["claims"] = expect(a.cell, s, a.expect, clean)
    (a.out / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    shown = {k: v for k, v in s.items() if k not in ("forms", "first", "arms", "claims")}
    print(json.dumps(shown))
    for k, v in (s.get("forms") or s.get("arms") or {"first": s.get("first")}).items():
        print(f"  {k}: " + json.dumps({x: y for x, y in v.items() if x not in ("opensDetail", "runsDetail")}) if isinstance(v, dict) else f"  {k}: {v}")
    for claim, ok in s.get("claims", {}).items():
        print(f"{'PASS' if ok else 'FAIL'} {claim}")
    if not all(s.get("claims", {}).values()):
        sys.exit(1)


if __name__ == "__main__":
    main()
