#!/usr/bin/env python3
"""The phone's battery read while each arm runs, in interleaved blocks: the power each arm costs. docs/decode/hardware.md §24

  energy.py probe OUT [--seconds 600]               the phone unplugged, adb over Wi-Fi: its source, the counter's step and
                                                    update interval, the current's unit, two idle halves' spread
  energy.py run OUT --arms ARMS.json --rounds N [--seconds 180 --settle 30 --rest 30]
  energy.py read OUT [--threshold-mw 50]
  energy.py synthetic OUT --arms ARMS.json --rounds N --power-mw ARM=MW,... [--step-uah 1000 --update-s 10 --ma]

ARMS.json maps each arm to the URL Chrome opens for a block, `{seconds}` replaced by the block's length plus its settle.
`synthetic` runs the same `run` against a modelled battery, so `read` can be checked on known powers.
"""
import argparse
import json
import math
import random
import re
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

SYSFS = "/sys/class/power_supply/battery"
CHROME = "com.android.chrome"
COUNTER_DROPPED_S = 20


def williams(arms, rounds):
    """Each round's order: every arm once, each preceding each other equally often over a full set of rows."""
    n = len(arms)
    first = [0] + [(k + 1) // 2 if k % 2 else n - k // 2 for k in range(1, n)]
    rows = [[(x + r) % n for x in first] for r in range(n)]
    if n % 2:
        rows += [row[::-1] for row in rows]
    return [[arms[i] for i in rows[r % len(rows)]] for r in range(rounds)]


def parse_sysfs(text):
    counter, current, voltage, temp, status = text.split()[:5]
    return dict(counterUah=int(counter), current=int(current), voltage=int(voltage), tempDc=int(temp), status=status)


def parse_health(text):
    """`dumpsys android.hardware.health.IHealth/default`, AOSP healthd's BatteryMonitor::dumpState."""
    num = lambda k: int(re.search(rf"{k}: (-?\d+)", text).group(1))
    return dict(counterUah=num("charge counter"), current=num("current now"), voltage=num("voltage"), tempDc=num("temp"),
                status={2: "Charging", 3: "Discharging", 4: "Not charging", 5: "Full"}.get(num("status"), str(num("status"))))


class Phone:
    SOURCES = {"sysfs": (f"cd {SYSFS} && cat charge_counter current_now voltage_now temp status", parse_sysfs),
               "ihealth": ("dumpsys android.hardware.health.IHealth/default", parse_health)}

    def __init__(self):
        self.source = next((s for s in self.SOURCES if self.try_read(s)), None)
        if not self.source:
            sys.exit("no battery source answers: neither the battery's sysfs nor the health HAL's dump")

    def shell(self, cmd):
        return subprocess.run(["adb", "shell", cmd], capture_output=True, text=True, timeout=20).stdout

    def try_read(self, source):
        try:
            cmd, parse = self.SOURCES[source]
            return parse(self.shell(cmd))
        except (ValueError, AttributeError, subprocess.TimeoutExpired):
            return None

    def read(self):
        return self.try_read(self.source)

    def raw(self):
        return self.shell(self.SOURCES[self.source][0])

    def open(self, arm, url):
        self.shell(f"am force-stop {CHROME}; am start -a android.intent.action.VIEW -d '{url}' {CHROME}")

    def close(self):
        self.shell(f"am force-stop {CHROME}")

    now, wait = staticmethod(time.time), staticmethod(time.sleep)


class Battery:
    """A modelled phone: each arm's power, a gauge's noise, a counter in steps refreshed on a timer, a virtual clock."""

    def __init__(self, power_mw, step_uah, update_s, ma, seed=1, load_sd=0.02, noise_ma=1.5, charging=()):
        self.power, self.step, self.update, self.ma, self.charging = power_mw, step_uah, update_s, ma, set(charging)
        self.rng, self.load_sd, self.noise_ma = random.Random(seed), load_sd, noise_ma
        self.t, self.charge_uah, self.shown, self.shown_at = 0.0, 3_000_000.0, 3_000_000, -1e9
        self.arm, self.opened, self.factor, self.source = "idle", 0, 1.0, "synthetic"
        self.sampler = lambda device: None

    def volts(self):
        return 3.9 - self.t / 3600 * 0.05

    def amps(self):
        return self.power[self.arm] * self.factor / 1000 / self.volts()

    def tick(self, dt):
        sign = 1 if self.opened in self.charging else -1
        self.charge_uah += sign * self.amps() * 1e6 * dt / 3600
        self.t += dt
        if self.t - self.shown_at >= self.update:
            self.shown, self.shown_at = int(self.charge_uah // self.step * self.step), self.t

    def read(self):
        ua = self.amps() * 1e6 + self.rng.gauss(0, self.noise_ma * 1000)
        charging = self.opened in self.charging
        current = ua if charging else -ua
        return dict(counterUah=self.shown, current=round(current / 1000) if self.ma else round(current), voltage=round(self.volts() * 1e6),
                    tempDc=300, status="Charging" if charging else "Discharging")

    def open(self, arm, url):
        self.arm = arm
        self.opened += 1
        self.factor = 1 + self.rng.gauss(0, self.load_sd)

    def close(self):
        self.arm = "idle"

    def now(self):
        return self.t

    def raw(self):
        return "synthetic"

    def wait(self, seconds):
        for _ in range(round(seconds)):
            self.tick(1.0)
            self.sampler(self)


def sample(device, out):
    """One reading, stamped with the host's clock (the same clock the blocks are marked by)."""
    r = device.read()
    if r:
        out.write(json.dumps({"t": device.now(), **r}) + "\n")
        out.flush()


def on_grid(device, done, each):
    """each() on every whole second from now until done(); a call slower than a second skips ticks, never shifts the grid."""
    t0 = device.now()
    while not done():
        each()
        device.wait(t0 + math.floor(device.now() - t0) + 1 - device.now())


def run(device, out, arms, rounds, seconds, settle, rest):
    out.mkdir(parents=True, exist_ok=True)
    samples, blocks = open(out / "samples.jsonl", "w"), open(out / "blocks.jsonl", "w")
    if isinstance(device, Battery):
        device.sampler = lambda d: sample(d, samples)
    else:
        stop = threading.Event()
        threading.Thread(target=on_grid, args=(device, stop.is_set, lambda: sample(device, samples)), daemon=True).start()
    first = device.read()
    if first["status"] != "Discharging":
        sys.exit(f"the battery reads {first['status']}: unplug the phone (adb over Wi-Fi) before a run")
    order = williams(sorted(arms), rounds)
    seq = 0
    for r, row in enumerate(order):
        for arm in row:
            device.open(arm, arms[arm].replace("{seconds}", str(settle + seconds + rest)))
            device.wait(settle)
            start = device.now()
            device.wait(seconds)
            blocks.write(json.dumps({"round": r, "seq": seq, "arm": arm, "start": start, "end": device.now()}) + "\n")
            blocks.flush()
            device.close()
            device.wait(rest)
            seq += 1
    if not isinstance(device, Battery):
        stop.set()
    print(f"{seq} blocks, {rounds} rounds: {out}")


def unit_scale(currents):
    """µA per unit of current_now: the kernel ABI says µA; a value under 20 000 at a screen-on load can only be mA."""
    return 1000 if statistics.median(abs(c) for c in currents) < 20_000 else 1


def block_power(samples, scale):
    """The block's mean power two ways, in mW: the counter's least-squares slope over the block, and the current times the voltage."""
    volts = statistics.fmean(s["voltage"] for s in samples) / (1e6 if samples[0]["voltage"] > 100_000 else 1e3)
    out = {"n": len(samples), "tempStartDc": samples[0]["tempDc"], "tempEndDc": samples[-1]["tempDc"],
           "currentMw": statistics.fmean(abs(s["current"]) * scale for s in samples) / 1e6 * volts * 1000}
    steps = sum(a["counterUah"] != b["counterUah"] for a, b in zip(samples, samples[1:]))
    if steps >= 2:
        slope = statistics.linear_regression([s["t"] for s in samples], [s["counterUah"] for s in samples]).slope
        out.update(steps=steps, counterMw=-slope / 1e6 * 3600 * volts * 1000)
    if any(s["status"] != "Discharging" for s in samples):
        out["void"] = "charging"
    elif any(b["counterUah"] > a["counterUah"] for a, b in zip(samples, samples[1:])):
        out["void"] = "the counter rose"
    elif "counterMw" not in out:
        out["counterVoid"] = "fewer than two counter changes"
    return out


def verdict(diffs, threshold):
    lo, hi, med = min(diffs), max(diffs), statistics.median(diffs)
    if lo > 0 and med >= threshold:
        return "first costs more"
    if hi < 0 and med <= -threshold:
        return "second costs more"
    if lo >= -threshold and hi <= threshold:
        return "tie"
    return "undecided"


def update_interval(rows):
    """Median seconds between the counter's changes; None under three changes."""
    times = [b["t"] for a, b in zip(rows, rows[1:]) if a["counterUah"] != b["counterUah"]]
    return statistics.median(b - a for a, b in zip(times, times[1:])) if len(times) > 2 else None


def registered(counter, current, dropped):
    """The pair's one verdict (§24.4): both readings agree, else undecided; the current alone when the counter is dropped."""
    if dropped:
        return current
    if counter is None:
        return "undecided: the counter gave no reading"
    return current if counter == current else "undecided: the readings disagree"


def read(out, threshold):
    samples = [json.loads(l) for l in open(out / "samples.jsonl")]
    blocks = [json.loads(l) for l in open(out / "blocks.jsonl")]
    scale = unit_scale([s["current"] for s in samples])
    for b in blocks:
        inside = [s for s in samples if b["start"] <= s["t"] < b["end"]]
        b.update(block_power(inside, scale) if len(inside) >= 0.8 * (b["end"] - b["start"]) else {"void": f"{len(inside)} samples"})
    arms = sorted({b["arm"] for b in blocks})
    every = update_interval(samples)
    dropped = every is not None and every >= COUNTER_DROPPED_S
    report = {"currentUnit": "mA" if scale == 1000 else "µA", "thresholdMw": threshold, "counterUpdateS": every,
              "blocks": blocks, "pairs": {}, "verdicts": {}}
    for measure in ("counterMw", "currentMw"):
        for i, a in enumerate(arms):
            for b in arms[i + 1:]:
                diffs = []
                for r in sorted({x["round"] for x in blocks}):
                    got = {x["arm"]: x.get(measure) for x in blocks if x["round"] == r and "void" not in x}
                    if got.get(a) is not None and got.get(b) is not None:
                        diffs.append(got[a] - got[b])
                if diffs:
                    report["pairs"][f"{measure} {a} - {b}"] = {"n": len(diffs), "median": statistics.median(diffs),
                                                               "min": min(diffs), "max": max(diffs), "verdict": verdict(diffs, threshold)}
    for i, a in enumerate(arms):
        for b in arms[i + 1:]:
            counter, current = (report["pairs"].get(f"{m} {a} - {b}", {}).get("verdict") for m in ("counterMw", "currentMw"))
            if current:
                report["verdicts"][f"{a} - {b}"] = {"verdict": registered(counter, current, dropped), "counter": counter,
                                                    "current": current, "counterDropped": dropped}
    (out / "report.json").write_text(json.dumps(report, indent=1))
    for b in blocks:
        print(f"r{b['round']} {b['arm']}: counter {b.get('counterMw', float('nan')):.0f} mW ({b.get('steps', 0)} steps), "
              f"current {b.get('currentMw', float('nan')):.0f} mW, {b.get('tempStartDc', 0) / 10:.1f}-{b.get('tempEndDc', 0) / 10:.1f} °C"
              + (f", void: {b['void']}" if "void" in b else ""))
    for k, p in report["pairs"].items():
        print(f"{k}: median {p['median']:.1f} mW, rounds {p['min']:.1f} to {p['max']:.1f}, n {p['n']}: {p['verdict']}")
    for k, v in report["verdicts"].items():
        print(f"verdict {k}: {v['verdict']}" + (f" (the counter dropped: it changes every {every:.0f} s)" if dropped else ""))
    return report


def probe(device, out, seconds):
    """Unplugged and idle: the counter's step and how often it changes, the current's unit, and the two halves' power."""
    out.mkdir(parents=True, exist_ok=True)
    (out / "raw.txt").write_text(device.raw())
    rows, latency = [], []

    def take():
        began = time.perf_counter()
        r = device.read()
        latency.append(time.perf_counter() - began)
        if r:
            rows.append({"t": device.now(), **r})

    t0 = device.now()
    on_grid(device, lambda: device.now() - t0 >= seconds, take)
    (out / "probe.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    changes = [(b["t"], a["counterUah"] - b["counterUah"]) for a, b in zip(rows, rows[1:]) if a["counterUah"] != b["counterUah"]]
    scale, half = unit_scale([r["current"] for r in rows]), len(rows) // 2
    halves = [block_power(rows[:half], scale), block_power(rows[half:], scale)]
    found = {"source": device.source, "samples": len(rows), "statuses": sorted({r["status"] for r in rows}),
             "currentUnit": "mA" if scale == 1000 else "µA", "counterChanges": len(changes),
             "stepUah": statistics.median(abs(d) for _, d in changes) if changes else None,
             "updateS": update_interval(rows), "readLatencyS": {"median": statistics.median(latency), "max": max(latency)},
             "halves": halves}
    print(json.dumps(found, indent=1))
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["probe", "run", "read", "synthetic"])
    ap.add_argument("out", type=Path)
    ap.add_argument("--arms", type=Path)
    ap.add_argument("--rounds", type=int, default=6)
    ap.add_argument("--seconds", type=float, default=180)
    ap.add_argument("--settle", type=float, default=30)
    ap.add_argument("--rest", type=float, default=30)
    ap.add_argument("--threshold-mw", type=float, default=50)
    ap.add_argument("--power-mw", default="")
    ap.add_argument("--step-uah", type=float, default=1000)
    ap.add_argument("--update-s", type=float, default=10)
    ap.add_argument("--load-sd", type=float, default=0.02)
    ap.add_argument("--charging", default="", help="synthetic: the block numbers (1-based) during which the phone charges")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--ma", action="store_true", help="synthetic: current_now in mA, as some kernels report it")
    a = ap.parse_args()
    if a.mode == "read":
        read(a.out, a.threshold_mw)
    elif a.mode == "probe":
        probe(Phone(), a.out, a.seconds)
    else:
        arms = json.loads(a.arms.read_text())
        if a.mode == "run":
            device = Phone()
        else:
            power = {k: float(v) for k, v in (p.split("=") for p in a.power_mw.split(","))}
            device = Battery({"idle": power.get("idle", 1000), **power}, a.step_uah, a.update_s, a.ma, a.seed, a.load_sd,
                             charging=[int(x) for x in a.charging.split(",") if x])
        run(device, a.out, arms, a.rounds, a.seconds, a.settle, a.rest)


if __name__ == "__main__":
    main()
