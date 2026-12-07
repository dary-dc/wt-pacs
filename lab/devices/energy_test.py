#!/usr/bin/env python3
"""energy.py's claims on a modelled battery whose arms' powers are known: the order balances the arms, both readings recover a
planted difference and call equal arms a tie, a current reported in mA reads as in µA, a charging block and a block with
missing samples are voided, the counter's slope holds against a counter that steps by 1 mAh every 10 s, each pair gets the one
verdict §24.4 registers, and a slow adb read keeps the sampler on its 1 s grid.
Run: python3 lab/devices/energy_test.py"""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import energy as reader  # noqa: E402
from energy import williams  # noqa: E402

HW, SW = "prefer-hardware", "prefer-software"
failed = 0


def check(ok, what):
    global failed
    print(("ok: " if ok else "FAIL: ") + what)
    failed += not ok


def energy(*args):
    out = subprocess.run([sys.executable, str(HERE / "energy.py"), *map(str, args)], capture_output=True, text=True)
    if out.returncode:
        print(out.stdout + out.stderr)
    return out


def synthetic(d, name, powers, rounds=6, *extra):
    out = Path(d, name)
    arms = Path(d, "arms.json")
    arms.write_text(json.dumps({a: f"http://localhost:8765/{a}?seconds={{seconds}}" for a in powers}))
    energy("synthetic", out, "--arms", arms, "--rounds", rounds, "--power-mw", ",".join(f"{k}={v}" for k, v in powers.items()), *extra)
    energy("read", out)
    return json.loads(Path(out, "report.json").read_text())


def pair(report, measure, a=HW, b=SW):
    return report["pairs"][f"{measure} {a} - {b}"]


# The order: every arm once a round; over a full set of rows each arm follows each other equally often.
for n, rounds in ((2, 2), (3, 6), (4, 4)):
    rows = williams([f"a{i}" for i in range(n)], rounds)
    follows = Counter((x, y) for row in rows for x, y in zip(row, row[1:]))
    check(all(sorted(r) == sorted(rows[0]) for r in rows) and len(follows) == n * (n - 1) and len(set(follows.values())) == 1,
          f"williams: {n} arms over {rounds} rounds, each once a round, each ordered pair adjacent {set(follows.values())} times")

with tempfile.TemporaryDirectory() as d:
    quiet = ("--load-sd", 0.005)
    # 150 mW planted between the arms, little load noise: both readings find it, and say which arm costs more.
    r = synthetic(d, "planted", {"idle": 900, HW: 1000, SW: 1150}, 6, *quiet)
    for m in ("counterMw", "currentMw"):
        p = pair(r, m)
        check(abs(p["median"] + 150) < 15 and p["verdict"] == "second costs more",
              f"planted: {m} reads software minus hardware {-p['median']:.1f} mW (150 planted), {p['verdict']}")

    # Equal arms: a tie on both readings, not a difference.
    r = synthetic(d, "equal", {"idle": 900, HW: 1000, SW: 1000}, 6, *quiet)
    for m in ("counterMw", "currentMw"):
        p = pair(r, m)
        check(p["verdict"] == "tie", f"equal: {m} reads {p['min']:.1f} to {p['max']:.1f} mW over rounds, {p['verdict']}")

    # Large load noise and a small planted difference: undecided, never a difference called on noise.
    r = synthetic(d, "noisy", {HW: 1000, SW: 1030}, 6, "--load-sd", 0.08, "--seed", 3)
    check(all(pair(r, m)["verdict"] in ("undecided", "tie") for m in ("counterMw", "currentMw")),
          f"noisy: 30 mW under 8 % load noise reads {[pair(r, m)['verdict'] for m in ('counterMw', 'currentMw')]}")

    # A difference past the threshold in its median but not in every round: undecided, whichever arm costs more.
    for name, powers in (("hw-more", {HW: 1080, SW: 1000}), ("sw-more", {HW: 1000, SW: 1080})):
        r = synthetic(d, name, powers, 6, "--load-sd", 0.06, "--seed", 1)
        p = pair(r, "currentMw")
        check(abs(p["median"]) > 50 and p["min"] < 0 < p["max"] and p["verdict"] == "undecided",
              f"{name}: median {p['median']:.1f} mW, rounds {p['min']:.1f} to {p['max']:.1f}, {p['verdict']}")

    # current_now in mA (some kernels): detected, and the same power as in µA.
    ua = synthetic(d, "ua", {HW: 1000, SW: 1150}, 2, *quiet)
    ma = synthetic(d, "ma", {HW: 1000, SW: 1150}, 2, *quiet, "--ma")
    check(ma["currentUnit"] == "mA" and ua["currentUnit"] == "µA" and abs(pair(ma, "currentMw")["median"] - pair(ua, "currentMw")["median"]) < 5,
          f"units: mA read as mA ({pair(ma, 'currentMw')['median']:.1f} mW) and µA as µA ({pair(ua, 'currentMw')['median']:.1f} mW)")

    # The phone on a charger during block 2: that block is void, and its round drops out of every pair.
    r = synthetic(d, "charging", {HW: 1000, SW: 1150}, 2, *quiet, "--charging", 2)
    void = [b for b in r["blocks"] if "void" in b]
    check(len(void) == 1 and void[0]["void"] == "charging" and pair(r, "counterMw")["n"] == 1,
          f"charging: {len(void)} block void ({void[0].get('void') if void else None}), the pair read over {pair(r, 'counterMw')['n']} round")

    # A counter in 1 000 µAh steps refreshed every 10 s: the slope over the block within 3 % of each block's power.
    out = Path(d, "coarse")
    energy("synthetic", out, "--arms", Path(d, "arms.json"), "--rounds", 2, "--power-mw", f"{HW}=1000,{SW}=1000", "--load-sd", 0,
           "--step-uah", 1000, "--update-s", 10)
    energy("read", out)
    worst = max(abs(b["counterMw"] - 1000) for b in json.loads(Path(out, "report.json").read_text())["blocks"])
    check(worst < 30, f"coarse counter: every block's slope within {worst:.1f} mW of 1 000 mW")

    # A gap in the samples (adb lost for a minute): the block is void, not read on what is left.
    lines = Path(out, "samples.jsonl").read_text().splitlines()
    b0 = json.loads(Path(out, "blocks.jsonl").read_text().splitlines()[0])
    kept = [l for l in lines if not (b0["start"] + 20 <= json.loads(l)["t"] < b0["start"] + 80)]
    Path(out, "samples.jsonl").write_text("\n".join(kept) + "\n")
    energy("read", out)
    first = json.loads(Path(out, "report.json").read_text())["blocks"][0]
    check("void" in first and "samples" in first["void"], f"gap: the first block reads void ({first.get('void')})")

    # One verdict a pair (§24.4): both readings agree, so the pair reads their verdict, and `read` prints it once.
    r = synthetic(d, "planted", {"idle": 900, HW: 1000, SW: 1150}, 6, *quiet)
    v = r.get("verdicts", {}).get(f"{HW} - {SW}", {})
    printed = [l for l in energy("read", Path(d, "planted")).stdout.splitlines() if l.startswith(f"verdict {HW} - {SW}")]
    check(v.get("verdict") == "second costs more" and len(printed) == 1,
          f"one verdict: counter {v.get('counter')}, current {v.get('current')}, the pair {v.get('verdict')}, printed {len(printed)} time(s)")

    # The readings disagree (the current made to read the arms equal): the pair is undecided, whatever either says alone.
    out = Path(d, "planted")
    sw = [json.loads(l) for l in Path(out, "blocks.jsonl").read_text().splitlines()]
    sw = [(b["start"], b["end"]) for b in sw if b["arm"] == SW]
    rows = [json.loads(l) for l in Path(out, "samples.jsonl").read_text().splitlines()]
    for row in rows:
        if any(a <= row["t"] < b for a, b in sw):
            row["current"] = round(row["current"] * 1000 / 1150)
    Path(out, "samples.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    energy("read", out)
    v = json.loads(Path(out, "report.json").read_text()).get("verdicts", {}).get(f"{HW} - {SW}", {})
    check(v.get("counter") == "second costs more" and v.get("current") == "tie" and v.get("verdict") == "undecided: the readings disagree",
          f"disagree: counter {v.get('counter')}, current {v.get('current')}, the pair {v.get('verdict')}")

    # A counter changing every 30 s, and made to read the arms alike, is not read (§24.4's 20 s rule): the current alone
    # gives the verdict, and it says so.
    out = Path(d, "slow-counter")
    synthetic(d, "slow-counter", {"idle": 900, HW: 1000, SW: 1150}, 2, *quiet, "--update-s", 30)
    rows = [json.loads(l) for l in Path(out, "samples.jsonl").read_text().splitlines()]
    for row in rows:
        row["counterUah"] = 3_000_000 - 1000 * int(row["t"] // 30)
    Path(out, "samples.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    energy("read", out)
    r = json.loads(Path(out, "report.json").read_text())
    v = r.get("verdicts", {}).get(f"{HW} - {SW}", {})
    check(v.get("counterDropped") and r.get("counterUpdateS", 0) >= 20 and v.get("verdict") == v.get("current") == "second costs more",
          f"slow counter: changes every {r.get('counterUpdateS')} s, dropped {v.get('counterDropped')}, counter {v.get('counter')}, the pair {v.get('verdict')}")

    # A counter that steps up while the phone reads Discharging (a gauge's recalibration) voids the block (§24.4).
    out = Path(d, "coarse")
    energy("synthetic", out, "--arms", Path(d, "arms.json"), "--rounds", 2, "--power-mw", f"{HW}=1000,{SW}=1000", "--load-sd", 0)
    rows = [json.loads(l) for l in Path(out, "samples.jsonl").read_text().splitlines()]
    b0 = json.loads(Path(out, "blocks.jsonl").read_text().splitlines()[0])
    for row in rows:
        if row["t"] >= b0["start"] + 90:
            row["counterUah"] += 5000
    Path(out, "samples.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    energy("read", out)
    first = json.loads(Path(out, "report.json").read_text())["blocks"][0]
    check("void" in first, f"counter up: the first block reads void ({first.get('void')})")


class SlowAdb(reader.Phone):
    """A phone whose every adb call takes LATENCY s and returns a fixed sysfs reading, the counter falling 50 µAh a call."""
    LATENCY = 0.5

    def shell(self, cmd):
        time.sleep(self.LATENCY)
        self.calls = getattr(self, "calls", 0) + 1
        return f"{3_000_000 - self.calls * 50} -250000 3900000 300 Discharging"


# adb at 0.5 s a read: the sampler stays on the block's 1 s grid, so an 8 s block keeps its 80 % floor; and `probe` reports adb's latency.
with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
    reader.run(SlowAdb(), Path(d, "run"), {"a": "x", "b": "y"}, 1, 8, 1, 1)
    blocks = reader.read(Path(d, "run"), 50)["blocks"]
    found = reader.probe(SlowAdb(), Path(d, "probe"), 6)
check(all("void" not in b and b["n"] >= 0.8 * 8 for b in blocks), f"slow adb: samples a 8 s block {[b.get('n', b.get('void')) for b in blocks]}")
lat = found.get("readLatencyS", {})
check(found["samples"] >= 5 and 0.45 <= lat.get("median", 0) < 1 and lat.get("max", 0) >= lat.get("median", 1),
      f"slow adb: probe took {found['samples']} samples in 6 s, adb latency {lat}")

sys.exit(1 if failed else 0)
