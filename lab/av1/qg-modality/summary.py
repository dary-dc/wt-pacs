#!/usr/bin/env python3
"""The registered rule of docs/queue QG-MODALITY-SURVEY §5 applied to the rows, and every prediction held or not.

usage: summary.py ROWS_DIR      (coded-*.jsonl, and decode.jsonl, element.jsonl, network.jsonl where they exist)
"""
import gzip
import json
import math
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

LIMIT = 1.03
RATE = 32
LATE_MS = 22
DBT_BASE, US_BASE = (8, 1), (8, 8)


def rows(path):
    gz = path.with_name(path.name + ".gz")
    path = path if path.exists() else gz
    return [json.loads(x) for x in (gzip.open(path, "rt") if path.suffix == ".gz" else open(path))] if path.exists() else []


def psnr(mse, peak):
    return math.inf if mse == 0 else 10 * math.log10(peak * peak / mse)


def cell_summary(c, s, exact):
    peak = (1 << s["bits_stored"]) - 1
    f = c["frames"]
    ratio = [x["err_noise_band"] / sg for x, sg in zip(f, s["sigma"])]
    return dict(bytes=sum(c["units"]), of_exact=sum(c["units"]) / exact, psnr=st.median(psnr(x["mse"], peak) for x in f),
                psnr_tissue=st.median(psnr(x["mse_tissue"], peak) for x in f), ssim=st.median(x["ssim"] for x in f),
                ssim_tissue=st.median(x["ssim_tissue"] for x in f), nb_med=st.median(ratio), nb_max=max(ratio),
                display_max=max(x["display_max"] for x in f), display_ge1=st.median(x["display_ge1"] for x in f),
                e_n=st.median(x["err_noise_band"] for x in f), delta=c["delta"])


def coded(d):
    series, exact, cells = {}, {}, {}
    for p in sorted(p for p in d.glob("coded-*.jsonl.gz") if "-aa" not in p.name):
        for r in rows(p):
            if r["kind"] == "series":
                series[r["set"]] = r
            elif r["kind"] == "exact":
                exact[r["set"]] = r["bytes"]
            else:
                cells[(r["set"], r["q"], r["g"], r["layout"])] = r
    return series, exact, {k: cell_summary(c, series[k[0]], exact[k[0]]) for k, c in cells.items()}


def table(out, sets, cells, keys):
    out += ["| set | Q, G | layout | bytes | ÷ exact | PSNR dB (tissue) | SSIM (tissue) | e_N/σ median · worst | "
            "display levels: max · share moved |", "| --- | --- | --- | --: | --: | --- | --- | --- | --- |"]
    for s in sets:
        for k in keys:
            for layout in ("400", "420"):
                c = cells.get((s, *k, layout))
                if c:
                    out.append(f"| `{s}` | {k[0]}, {k[1]} | {layout} | {c['bytes']} | {c['of_exact']:.4f} | "
                               f"{c['psnr']:.2f} ({c['psnr_tissue']:.2f}) | {c['ssim']:.4f} ({c['ssim_tissue']:.4f}) | "
                               f"{c['nb_med']:.3f} · {c['nb_max']:.3f} | {c['display_max']} · {100 * c['display_ge1']:.1f} % |")


def rule1(out, series, cells):
    out += ["", "### Rule 1, the faithful view for DBT", ""]
    picks = {}
    for s in sorted(x for x in series if x.startswith("dbts")):
        ok = [(k[1], -cells[k]["bytes"], k) for k in cells if k[0] == s and cells[k]["nb_max"] <= LIMIT]
        pick = max(ok)[2] if ok else None
        picks[s] = pick
        b = cells[(s, *DBT_BASE, "400")]
        line = f"* `{s}` ({series[s]['bits_stored']}-bit stored): "
        if not pick:
            line += f"no cell passes e_N/σ ≤ {LIMIT} on its worst frame."
        else:
            c = cells[pick]
            line += (f"Q {pick[1]}, G {pick[2]} (worst e_N/σ {c['nb_max']:.3f}); {c['bytes']} B against Q 8 G 1's "
                     f"{b['bytes']} B (×{c['bytes'] / b['bytes']:.3f}).")
        out.append(line)
    return picks


def sigma_gate(out, series, cells):
    out += ["", "### Rule 2's gate: does σ measure noise on the ultrasound clips", ""]
    out += ["| set | finest band ρ, neighbours: median (all pairs) · median (pairs with ρ < 0.999) · identical pairs | "
            "Q 8 G 8: e_N median ÷ (Δ ÷ √12) | gate |", "| --- | --- | --- | --- |"]
    passed = {}
    for s in sorted(x for x in series if not x.startswith("dbts")):
        rho = [r for r in series[s]["rho_finest"] if r is not None]
        moving = [r for r in rho if r < 0.999]
        c = cells[(s, *US_BASE, "400")]
        track = c["e_n"] / (c["delta"] / math.sqrt(12))
        ok = (st.median(moving) < 0.5 if moving else False) or abs(track - 1) <= 0.10
        passed[s] = ok
        out.append(f"| `{s}` | {st.median(rho):.3f} · {st.median(moving):.3f} · {len(rho) - len(moving)} of {len(rho)} | "
                   f"{track:.3f} | {'passes' if ok else 'fails'} |")
    return passed


def rule2(out, series, cells, passed):
    out += ["", "### Rule 2, the faithful view for ultrasound", ""]
    for s in sorted(passed):
        keys = sorted(k for k in cells if k[0] == s and k[3] == "400")
        if passed[s]:
            ok = [(k[1], -cells[k]["bytes"], k) for k in keys if cells[k]["nb_max"] <= LIMIT]
            pick = max(ok)[2] if ok else None
            out.append(f"* `{s}`: σ passes; pick {pick and f'Q {pick[1]}, G {pick[2]}'}.")
        else:
            b = cells[(s, *US_BASE, "400")]
            ok = [k for k in keys if cells[k]["psnr"] >= b["psnr"] and cells[k]["ssim"] >= b["ssim"]]
            pick = max(ok, key=lambda k: (k[1], -cells[k]["bytes"]))
            out.append(f"* `{s}`: σ fails, no fidelity anchor. No worse than Q 8 G 8 on PSNR and SSIM, with the coded rows' "
                       f"A/A spread zero: Q {pick[1]}, G {pick[2]}.")


def ms_of(r):
    return st.median(r["ms"]) if r["ms"] else None


def decode(out, d):
    rs = [r for r in rows(d / "decode.jsonl") if not r["error"]]
    if not rs:
        return {}
    bad = [r for r in rows(d / "decode.jsonl") if r["error"] or r["matched"] != r["frames"] or not r["jump"]["matched"]]
    out += ["", "### Timed decode, headless Chromium, software", "",
            f"{len(rs)} streams decoded, {len(bad)} with an error or a frame unlike native dav1d's. Per cell: the median "
            "over rounds of each round's median ms a frame in order, then the jump to the middle group's middle frame; "
            "the A/A row is the base decoded a second time in the same round.", "",
            "| set | cell | decoder | in order, ms a frame: median [min–max of rounds] | jump, ms: median [min–max] | rounds |",
            "| --- | --- | --- | --- | --- | --: |"]
    by = defaultdict(list)
    for r in rs:
        by[(r["set"], r["cell"] + ("'" if r["aa"] else ""), r["dec"])].append(r)
    res = {}
    for (s, cell, dec), v in sorted(by.items()):
        per = [ms_of(r) for r in v]
        jump = [r["jump"]["ms"] for r in v]
        res[(s, cell, dec)] = (st.median(per), per, st.median(jump))
        out.append(f"| `{s}` | {cell} | {dec} | {st.median(per):.2f} [{min(per):.2f}–{max(per):.2f}] | "
                   f"{st.median(jump):.1f} [{min(jump):.1f}–{max(jump):.1f}] | {len(v)} |")
    return res


def element(out, d):
    rs = rows(d / "element.jsonl")
    if not rs:
        return {}
    out += ["", "### The element's step, headless Chromium (MSE, fragmented MP4, 32 frames/s)", "",
            "Moves: every frame forward, every frame back, 64 at random, under both rules (T0, TM). Late: the frame "
            f"callback more than {LATE_MS} ms after the seek was asked; wrong: the callback's frame not the one asked.", "",
            "| set | cell | moves | to the callback, median / p90 ms | to `seeked`, median ms | late | missed callbacks | wrong |",
            "| --- | --- | --: | --- | --- | --: | --: | --: |"]
    by = defaultdict(list)
    for r in rs:
        by[(r["set"], r["cell"] + ("'" if r["aa"] else ""))].append(r)
    res = {}
    for (s, cell), v in sorted(by.items()):
        m = [x for r in v for x in r["moves"] if x["kind"] != "start"]
        cb = [x["callbackMs"] for x in m if x["callbackMs"] is not None]
        wrong = sum(1 for x in m if x["mediaTime"] is None or round(x["mediaTime"] * RATE) != x["asked"])
        late = sum(c > LATE_MS for c in cb) / len(m)
        res[(s, cell)] = dict(median=st.median(cb), late=late)
        out.append(f"| `{s}` | {cell} | {len(m)} | {st.median(cb):.1f} / {sorted(cb)[int(0.9 * (len(cb) - 1))]:.1f} | "
                   f"{st.median(x['seekedMs'] for x in m):.1f} | {100 * late:.1f} % | {len(m) - len(cb)} | {wrong} |")
    return res


def network(out, d):
    rs = rows(d / "network.jsonl")
    if not rs:
        return
    kept = [r for r in rs if not r["void"] and "last_ms" in r]
    bad = [r for r in rs if r.get("identical") != r.get("frames")]
    out += ["", "### Network: a cold fill, dial to last frame (native WebTransport client, every frame byte-checked)", "",
            f"{len(rs)} visits, {len(rs) - len(kept)} dropped (relay VOID or no fill), {len(bad)} with a frame unlike the "
            "bundle. Median [min–max] over rounds; ratio: paired by round against the set's base (Q 8 G 1 DBT, Q 8 G 8 "
            "ultrasound).", "", "| form | set | cell | bytes | last frame, ms | ÷ base, paired | n |", "| --- | --- | --- | --: | --- | --- | --: |"]
    by = defaultdict(dict)
    for r in kept:
        by[(r["form"], r["set"], r["cell"] + ("'" if r["aa"] else ""))][r["round"]] = r
    for (form, s, cell), v in sorted(by.items()):
        base = by[(form, s, f"{s}-q8-g{1 if s.startswith('dbts') else 8}-400")]
        ms = [r["last_ms"] for r in v.values()]
        ratio = [v[k]["last_ms"] / base[k]["last_ms"] for k in v if k in base]
        out.append(f"| {form} | `{s}` | {cell} | {next(iter(v.values()))['bytes']} | {st.median(ms):.0f} [{min(ms):.0f}–{max(ms):.0f}] | "
                   f"{st.median(ratio):.3f} [{min(ratio):.3f}–{max(ratio):.3f}] | {len(v)} |")


def rule3(out, cells, el):
    out += ["", "### Rule 3, G 16 for ultrasound (at Q 12, against G 8)", ""]
    for s in sorted({k[0] for k in cells if not k[0].startswith("dbts")}):
        a, b = cells[(s, 12, 8, "420")], cells[(s, 12, 16, "420")]
        save = 1 - b["bytes"] / a["bytes"]
        e = el.get((s, f"{s}-q12-g16-420"))
        ok = save >= 0.15 and e and e["late"] <= 0.05 and e["median"] < 1000 / RATE
        out.append(f"* `{s}`: saves {100 * save:.1f} % (4:2:0; 4:0:0 "
                   f"{100 * (1 - cells[(s, 12, 16, '400')]['bytes'] / cells[(s, 12, 8, '400')]['bytes']):.1f} %)"
                   + (f"; late {100 * e['late']:.1f} %, step median {e['median']:.1f} ms" if e else "; element not run")
                   + f": {'propose G 16' if ok else 'G 8 stays'}.")


def main():
    d = Path(sys.argv[1])
    series, exact, cells = coded(d)
    out = ["# QG-MODALITY-MEASURE: the rows, the rule applied", "", "Generated by `summary.py` from the rows beside it.", "",
           "## Coded rows (bytes and quality; no timing)", ""]
    dbt = sorted(s for s in series if s.startswith("dbts"))
    us = sorted(s for s in series if not s.startswith("dbts"))
    out += [f"Exact (HTJ2K, the product's ingest) bytes: " + ", ".join(f"`{s}` {exact[s]}" for s in sorted(exact)), ""]
    table(out, dbt, cells, [(8, 1), (10, 1), (12, 1), (12, 8), (16, 8), (24, 16)])
    out.append("")
    table(out, us, cells, [(8, 8), (12, 8), (16, 8), (24, 8), (12, 16)])
    rule1(out, series, cells)
    passed = sigma_gate(out, series, cells)
    rule2(out, series, cells, passed)
    decode(out, d)
    el = element(out, d)
    network(out, d)
    rule3(out, cells, el)
    print("\n".join(out))


if __name__ == "__main__":
    main()
