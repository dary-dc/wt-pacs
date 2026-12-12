#!/usr/bin/env python3
"""§8.1.1's readings, setup checks and rule (docs/transport/delivery-prior-art.md), applied to one run or more: each check of
h3.mjs's `h3 {…}` lines placed in the block lab/host/h2.sh was serving by its switch log, every segment's checks SC1-SC6
first, then H ÷ S in cubic blocks and each arm's bbr ÷ cubic; a verdict holds only if every run gives it.

  h2_read.py JOB_DIR,ROWS [JOB_DIR,ROWS ...] [--margin-ms N]    JOB_DIR: the h2.sh job's results; ROWS: the run's h3 lines
"""
import json
import random
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from h3_read import FLOOR, RESAMPLES, interval  # noqa: E402
from h3_read import verdict as s_verdict  # noqa: E402

# reading: (cell, key, field)
READINGS = {"K0": ("K0", "K0", "ms"), "K1": ("K1", "K1", "ms"), "K2 last": ("K2", "K2", "ms"), "K2 stall": ("K2", "K2", "stallMs"),
            "K3": ("K3", "K3", "ms"), "K3 frame 0": ("K3", "K3", "frame0Ms")}
WINDOW_FLOOR = 2.6e6  # bytes: twice 40 Mbit/s × 0.26 s, §8.1.1 SC6
SSTHRESH_VOIDS = ("K0", "K1", "K2 last", "K2 stall")
WINDOW_VOIDS = ("K1", "K2 last", "K2 stall", "K3", "K3 frame 0")
DROP_SHARE = {"loss1-40": (0.005, 0.02), "burst1-40": (0.005, 0.02), "loss3-40": (0.02, 0.045)}
VOID_MS = 90_000  # §8.1.1: "A check past 90 s is void"
VOID_SHARE = 1 / 8  # §8.1: "an arm with more than 2 of 16 rounds void has no verdict"
NO_VERDICT = "no verdict (void share)"


def verdict(lo, hi, m, who):
    """h3_read's verdict on X ÷ base, X named `who` (lower is better)."""
    return s_verdict(lo, hi, m).replace("S ", f"{who} ")


def checks(lines):
    """Each check's row but the warm-up round's, and the run's settings line."""
    found, settings = [], {}
    for line in lines:
        text = line.strip()
        if text.startswith("h3 settings "):
            settings = json.loads(text[len("h3 settings "):])
        elif text.startswith("h3 {"):
            row = json.loads(text[3:])
            if row["round"] > 0:
                found.append(row)
    return found, settings


def placed(rows, blocks, margin_ms):
    """Each row inside one block, `margin_ms` clear of its ends, with that block's segment, profile and kind; the rest dropped."""
    kept = []
    for r in rows:
        b = next((b for b in blocks if b["start"] + margin_ms <= r["t0"] and r["t1"] <= b["end"] - margin_ms), None)
        if b:
            kept.append({**r, "segment": b["segment"], "profile": b["profile"], "kind": b["kind"], "block": b["block"]})
    return kept


def stall_ms(arrivals, gap_ms):
    """The summed time inside the transfer in which no byte arrived for longer than `gap_ms`."""
    return round(sum(b - a for a, b in zip(arrivals, arrivals[1:]) if b - a > gap_ms), 1)


def rtt_ms(samples, start, end):
    """The median minrtt of the runner's H sockets sampled between `start` and `end`, or None."""
    got = [s["minrtt_ms"] for row in samples if start <= row["utc_ms"] <= end
           for s in row["sockets"] if s["peer"] == "runner" and s["minrtt_ms"]]
    return statistics.median(got) if got else None


def controllers(samples, start, end):
    """The controllers the runner's H sockets showed between `start` and `end`."""
    return {s["cc"] for row in samples if start <= row["utc_ms"] <= end for s in row["sockets"] if s["peer"] == "runner"}


def drop_share(qdisc):
    """netem's dropped ÷ (sent + dropped) packets in the helper's `show`, or None."""
    m = re.search(r"qdisc netem .*?\n\s*Sent \d+ bytes (\d+) pkt \(dropped (\d+)", qdisc)
    return int(m[2]) / (int(m[1]) + int(m[2])) if m and int(m[1]) + int(m[2]) else None


def values(rows, cell, arm, key, field, kinds):
    """{round: reading, or None when void} of one arm in blocks of `kinds`; a round without the reading is left out."""
    got = {}
    for r in rows:
        if r["cell"] == cell and r["arm"] == arm and r["kind"] in kinds:
            reading = r.get(key) or {}
            if "void" in reading or "void" in r or reading.get("ms", 0) > VOID_MS:
                got[r["round"]] = None
            elif reading.get(field) is not None:
                got[r["round"]] = reading[field]
    return got


def too_void(rows, cell, arms, key, field, kinds):
    """Whether any of `arms` has more than VOID_SHARE of its rounds void in the blocks of any one of `kinds`."""
    for arm in arms:
        for kind in kinds:
            got = values(rows, cell, arm, key, field, (kind,))
            if sum(v is None for v in got.values()) > VOID_SHARE * len(got):
                return True
    return False


def across(x, base, seed=1):
    """The ratio of two sets' medians − 1 and its 95 % bootstrap interval, both sets resampled."""
    x, base = [v for v in x if v is not None], [v for v in base if v is not None]
    if not x or not base or 0 in base:
        return None
    rng = random.Random(seed)
    meds = sorted(statistics.median(rng.choices(x, k=len(x))) / statistics.median(rng.choices(base, k=len(base))) - 1
                  for _ in range(RESAMPLES))
    return statistics.median(x) / statistics.median(base) - 1, meds[int(0.025 * RESAMPLES)], meds[int(0.975 * RESAMPLES) - 1]


def paired(x, base):
    """X ÷ base of each round both read; a round whose base is 0 (a K2 stall of none) has no ratio and is left out."""
    return [x[r] / base[r] for r in sorted(x) if x[r] is not None and base.get(r)]


def paired_diff(x, base):
    """X − base of each round both read, or [0] when none (a gap SC2 then fails)."""
    return [x[r] - base[r] for r in sorted(x) if x[r] is not None and base.get(r) is not None] or [0]


def over_s(rows, cell, arm, key, field, kinds):
    """X ÷ S of each round in blocks of `kinds`."""
    return paired(values(rows, cell, arm, key, field, kinds), values(rows, cell, "S", key, field, kinds))


def setup(rows, seg, job, settings):
    """§8.1.1's SC1-SC6 for one segment: {check: why it fails}, and the parts of the segment each failure voids."""
    profile, failed, voids = seg["profile"], {}, set()
    rtt = seg["rtt_ms"]
    k0 = {arm: [r["K0"]["connectMs"] for r in rows if r["cell"] == "K0" and r["arm"] == arm and "void" not in r.get("K0", {"void": 1})]
          for arm in ("S", "H")}
    if not rtt or not k0["S"] or not k0["H"]:
        failed["SC2"] = "no RTT or no K0 connect span"
    else:
        s, h = statistics.median(k0["S"]) / rtt, statistics.median(k0["H"]) / rtt
        if not 0.5 <= s <= 1.5:
            failed["SC2"] = f"S's connect {s:.2f} RTT, outside 0.5-1.5"
        elif not 1.5 <= h <= 2.5:
            failed["SC2"] = f"H's connect {h:.2f} RTT, outside 1.5-2.5"
        else:
            gap = statistics.median(paired_diff(values(rows, "K0", "H", "K0", "ms", ("cubic", "bbr", "stock")),
                                                values(rows, "K0", "S", "K0", "ms", ("cubic", "bbr", "stock")))) / rtt
            if not 0.5 <= gap <= 1.5:
                failed["SC2"] = f"K0's H − S {gap:.2f} RTT, outside 0.5-1.5"
    for kind, want in (("cubic", job["default_cc"]), ("bbr", "bbr")):
        shown = set().union(*[controllers(job["ss"], b["start"], b["end"]) for b in seg["blocks"] if b["kind"] == kind] or [set()])
        if shown and shown != {want}:
            failed["SC3"] = f"{kind} blocks showed {sorted(shown)}"
        flags = [w for b in seg["blocks"] if b["kind"] == kind for w in b.get("w", [])]
        if any(f"--congestion {'bbr' if kind == 'bbr' else 'cubic-restart'}" not in w for w in flags):
            failed["SC3"] = f"W's flag in a {kind} block"
    share = drop_share(job["qdisc"].get(seg["segment"], ""))
    if profile in DROP_SHARE and (share is None or not DROP_SHARE[profile][0] <= share <= DROP_SHARE[profile][1]):
        failed["SC4"] = f"drop share {share}"
    if profile == "far-40" and job.get("clean_rtt") and (not rtt or rtt < job["clean_rtt"] + 90):
        failed["SC4"] = f"far-40's RTT {rtt} not 90 ms above clean-40's {job['clean_rtt']}"
    if profile == "clean-40":
        rates = [settings.get("bytes", {}).get(settings.get("series", {}).get("dbt"), 0) * 8 / 1000 / r["K3"]["ms"]
                 for r in rows if r["cell"] == "K3" and r["arm"] == "H" and r["kind"] == "cubic" and "ms" in r.get("K3", {})]
        if rates and not 30 <= statistics.median(rates) <= 40:
            failed["SC4"] = f"K3's H at {statistics.median(rates):.1f} Mbit/s in clean-40"
    if profile == "policer-10":
        rates = [settings.get("bytes", {}).get("mp4", 0) * 8 / 1000 / r["K1"]["ms"] for r in rows if r["cell"] == "K1" and "ms" in r.get("K1", {})]
        if rates and statistics.median(rates) > 10:
            failed["SC4"] = f"K1 at {statistics.median(rates):.1f} Mbit/s under policer-10"
    if profile == "loss3-40":
        ratio = across(over_s(rows, "K1", "H", "K1", "ms", ("bbr",)), over_s(rows, "K1", "H", "K1", "ms", ("cubic",)))
        if ratio is None or ratio[0] + 1 > 0.7:
            failed["SC5"] = f"H bbr ÷ cubic {None if ratio is None else round(ratio[0] + 1, 2)} in loss3-40, over 0.7"
            voids.add("bbr")
    if set(failed) & {"SC2", "SC3", "SC4"}:
        voids.add("segment")
    return failed, voids


def run_wide(settings, job):
    """SC1's TLS version and SC6's windows and ssthresh setting, for the whole run: {check: why it fails}, readings they void."""
    failed, voids = {}, set()
    lines = [line.split() for line in job["access"] if " runner " in line and "HTTP/2.0" in line]
    if not lines or any(parts[3] != "TLSv1.3" for parts in lines):
        failed["SC1"] = "an H request not on TLSv1.3, or none logged"
        voids |= set(READINGS)
    h2 = settings.get("h2Session") or {}
    rmem = int((settings.get("tcpRmem") or "0 0 0").split()[-1])
    short = [n for n, v in (("initial window", h2.get("initialWindow")), ("connection window", h2.get("recvWindow")),
                            ("runner tcp_rmem", rmem), ("host tcp_wmem", job["wmem"])) if not v or v < WINDOW_FLOOR]
    if short:
        failed["SC6"] = f"under {WINDOW_FLOOR:.0f} B: {', '.join(short)}"
        voids |= set(WINDOW_VOIDS)
    if job["ssthresh_save"] == 0:
        failed["SC6 ssthresh"] = "tcp_no_ssthresh_metrics_save 0"
        voids |= set(SSTHRESH_VOIDS)
    return failed, voids


def job_dir(path):
    """The h2.sh job's results: its switch log's blocks, H's socket samples, the qdisc of each segment, the access log and settings."""
    p = Path(path)
    out = (p / "out.txt").read_text() if (p / "out.txt").exists() else ""
    kernel = dict(re.findall(r"^kernel net\.ipv4\.(\S+) (.+)$", out, re.M))
    return {"blocks": [json.loads(line) for line in (p / "switch.jsonl").read_text().splitlines() if line.strip()],
            "ss": [json.loads(line) for line in (p / "ss.jsonl").read_text().splitlines() if line.strip()] if (p / "ss.jsonl").exists() else [],
            "qdisc": {int(q.name.split("-")[1]): q.read_text() for q in p.glob("seg-*-qdisc.txt")},
            "access": (p / "access.log").read_text().splitlines() if (p / "access.log").exists() else [],
            "default_cc": kernel.get("tcp_congestion_control", "cubic"),
            "wmem": int(kernel.get("tcp_wmem", "0 0 0").split()[-1]),
            "ssthresh_save": int(kernel.get("tcp_no_ssthresh_metrics_save", "1"))}


def read_run(job, lines, margin_ms):
    rows, settings = checks(lines)
    rows = placed(rows, job["blocks"], margin_ms)
    run_failed, run_voids = run_wide(settings, job)
    segments = {}
    for b in job["blocks"]:
        segments.setdefault(b["segment"], {"segment": b["segment"], "profile": b["profile"], "blocks": []})["blocks"].append(b)
    for seg in segments.values():
        seg["rtt_ms"] = rtt_ms(job["ss"], min(b["start"] for b in seg["blocks"]), max(b["end"] for b in seg["blocks"]))
        if seg["profile"] == "clean-40":
            job["clean_rtt"] = seg["rtt_ms"]
    out, checked = {"run": run_failed, "segments": {}}, []
    for seg in sorted(segments.values(), key=lambda s: s["profile"] != "clean-40"):
        mine = [r for r in rows if r["segment"] == seg["segment"]]
        for r in mine:
            if r["cell"] == "K2" and "arrivals" in r.get("K2", {}) and seg["rtt_ms"]:
                r["K2"]["stallMs"] = stall_ms(r["K2"]["arrivals"], seg["rtt_ms"] / 2)
        checked.append((seg, mine, *setup(mine, seg, job, settings)))
    bbr_void = {"bbr"} if any("SC5" in failed for _, _, failed, _ in checked) else set()
    for seg, mine, failed, voids in checked:
        result = {"profile": seg["profile"], "rtt_ms": seg["rtt_ms"], "checks": len(mine), "setup": failed}
        if "segment" not in voids:
            result["readings"] = readings(mine, voids | run_voids | bbr_void)
        out["segments"][seg["profile"]] = result
    return out


def own_across(rows, cell, arm, key, field, kind):
    """The anchor arm's own `kind` ÷ cubic across blocks: the A/A of every reading across those block types."""
    return across(list(values(rows, cell, arm, key, field, (kind,)).values()), list(values(rows, cell, arm, key, field, ("cubic",)).values()))


def judged(r, aa, who):
    """An across-block reading judged against its anchor's A/A: floor max(2 %, the A/A interval's larger end in absolute value)."""
    if not aa:
        return {"median": r[0], "lo": r[1], "hi": r[2], "verdict": "not decided (no A/A)"}
    floor = max(FLOOR, abs(aa[1]), abs(aa[2]))
    return {"median": r[0], "lo": r[1], "hi": r[2], "floor": floor, "verdict": verdict(r[1], r[2], floor, who)}


def readings(rows, voids):
    """H ÷ S in cubic blocks, its floor from K1's HH ÷ H; each arm's bbr ÷ cubic (each ÷ S of its round), floored by S's own
    bbr ÷ cubic; S-stock ÷ S (each ÷ W of its round), floored by W's own stock ÷ cubic (§8.1.1, its 12-11 correction)."""
    aa = paired(values(rows, "K1", "HH", "K1", "ms", ("cubic",)), values(rows, "K1", "H", "K1", "ms", ("cubic",)))
    m = max([FLOOR] + ([abs(e) for e in interval(aa)[1:]] if aa else []))
    out = {"floor": m}
    for name, (cell, key, field) in READINGS.items():
        ratios = [] if name in voids else over_s(rows, cell, "H", key, field, ("cubic",))
        if name in voids:
            out[f"{name} H÷S"] = {"verdict": "void (SC1 or SC6)"}
        elif ratios:
            med, lo, hi = interval(ratios)
            said = NO_VERDICT if too_void(rows, cell, ("H", "S"), key, field, ("cubic",)) else verdict(lo, hi, m, "H")
            out[f"{name} H÷S"] = {"n": len(ratios), "median": med, "lo": lo, "hi": hi, "verdict": said}
        s_aa = own_across(rows, cell, "S", key, field, "bbr")
        if s_aa:
            out[f"{name} S bbr÷cubic (A/A)"] = {"median": s_aa[0], "lo": s_aa[1], "hi": s_aa[2]}
        for arm in ("H", "W"):
            if "bbr" in voids or (arm == "H" and name in voids):
                continue
            r = across(over_s(rows, cell, arm, key, field, ("bbr",)), over_s(rows, cell, arm, key, field, ("cubic",)))
            if r:
                out[f"{name} {arm} bbr÷cubic"] = judged(r, s_aa, f"{arm} bbr")
                if too_void(rows, cell, (arm, "S"), key, field, ("bbr", "cubic")):
                    out[f"{name} {arm} bbr÷cubic"]["verdict"] = NO_VERDICT
        w_aa = own_across(rows, cell, "W", key, field, "stock")
        stock = across(paired(values(rows, cell, "S", key, field, ("stock",)), values(rows, cell, "W", key, field, ("stock",))),
                       paired(values(rows, cell, "S", key, field, ("cubic",)), values(rows, cell, "W", key, field, ("cubic",))))
        if stock:
            out[f"{name} S-stock÷S"] = judged(stock, w_aa, "S-stock")
            if too_void(rows, cell, ("S", "W"), key, field, ("stock", "cubic")):
                out[f"{name} S-stock÷S"]["verdict"] = NO_VERDICT
    return out


def held(runs):
    """Each verdict every run gives, by segment and reading; "not decided" where they differ or one lacks it."""
    out = {}
    for profile in set().union(*[r["segments"] for r in runs]):
        names = set().union(*[r["segments"].get(profile, {}).get("readings", {}) for r in runs]) - {"floor"}
        for name in sorted(names):
            said = {r["segments"].get(profile, {}).get("readings", {}).get(name, {}).get("verdict") for r in runs}
            out[f"{profile} {name}"] = said.pop() if len(said) == 1 and None not in said else "not decided"
    return out


def main(argv):
    margin_ms = int(argv[argv.index("--margin-ms") + 1]) if "--margin-ms" in argv else 1000
    pairs = [a for a in argv if "," in a]
    runs = []
    for pair in pairs:
        job, rows = pair.split(",", 1)
        with open(rows) as f:
            runs.append(read_run(job_dir(job), f.read().splitlines(), margin_ms))
    print(json.dumps({"runs": runs, "held": held(runs)}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
