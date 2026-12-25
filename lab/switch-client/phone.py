#!/usr/bin/env python3
"""Runs the switch client's phone protocol over adb: the four conditions in seeded blocks, one arm per Wi-Fi off/on
cycle, `mobile_data_always_on` set and settled, the networks' numbers read before each cycle, and the phone's settings
restored on every exit. docs/native/evidence/native-migration.md §5.3; lab/switch-client/README.md §The phone

  phone.py --out DIR --url https://HOST:PORT/ --cert-sha256 HEX --pace-frames A-B --fill-frames A-B --seed N
           [--adb "adb -s SERIAL"] [--client /data/local/tmp/switch-client] [--rounds 12] [--conditions pace-1,...] [--arms D1,...]
           [--fill-arms D1,E-os,C0]
"""

import argparse
import json
import random
import re
import shlex
import signal
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "devices"))
import phone_net  # noqa: E402

CONDITIONS = (("pace", 1), ("pace", 0), ("fill", 1), ("fill", 0))
ARMS = {
    "C0": ["--mode", "none"],
    "D1": ["--mode", "reconnect", "--trigger", "os"],
    "E-os": ["--mode", "migrate", "--trigger", "os"],
    "E-err": ["--mode", "migrate", "--trigger", "stall"],
}
KEEP_ALIVE_MS = 1500  # docs/native/evidence/native-migration.md §5.3: above the pace and a round trip, under 30 s idle
ARMS["E-os-ka"] = ARMS["E-os"] + ["--keep-alive-ms", str(KEEP_ALIVE_MS)]
BOUND = ("D1", "E-os", "E-err", "E-os-ka")
PACE_MS = 937
WIFI_OFF_MS, WIFI_ON_MS = 8000, 20000
SETTLE_MAX_S, SETTLE_EXTRA_S = 60.0, 10.0
WIFI_BACK_MAX_S = 60.0
POLL_S = 1.0
ADB_TIMEOUT_S = 30
CLIENT_TIMEOUT_S = 120


def schedule(seed: int, rounds: int, conditions=CONDITIONS, arms=tuple(ARMS), fill_arms=None) -> list:
    """`rounds` blocks, each holding every condition once in a seeded order; each round's arms in a seeded order, a fill
    round's `fill_arms` when given."""
    rng = random.Random(seed)
    plan = []
    for block in range(rounds):
        for condition in rng.sample(conditions, len(conditions)):
            these = fill_arms if fill_arms and condition[0] == "fill" else arms
            plan.append({"block": block, "ask": condition[0], "always_on": condition[1], "arms": rng.sample(list(these), len(these))})
    return plan


def networks(dumpsys: str) -> dict:
    """`dumpsys connectivity`'s default network and each network's transports, by netId (AOSP `NetworkAgentInfo.toString`)."""
    default = re.search(r"^Active default network: (\d+|none)", dumpsys, re.M)
    found = {int(n): t.split("|") for n, t in re.findall(r"NetworkAgentInfo\{network\{(\d+)\}.*?nc\{\[ Transports: ([A-Z_|]+)", dumpsys)}
    default = int(default.group(1)) if default and default.group(1) != "none" else None
    cellular = [n for n, t in found.items() if "CELLULAR" in t]
    return {
        "default": default,
        "wifi_default": default is not None and "WIFI" in found.get(default, []),
        "cellular": cellular[0] if cellular else None,
        "transports": found,
    }


def conditions(s: str) -> tuple:
    """`pace-1,fill-1`: conditions of CONDITIONS by their ask and setting."""
    picked = tuple((ask, int(on)) for ask, _, on in (c.partition("-") for c in s.split(",")))
    if not picked or not set(picked) <= set(CONDITIONS):
        raise argparse.ArgumentTypeError(f"{s}: each of {', '.join(f'{a}-{o}' for a, o in CONDITIONS)}")
    return picked


def arms(s: str) -> tuple:
    picked = tuple(s.split(","))
    if not set(picked) <= set(ARMS):
        raise argparse.ArgumentTypeError(f"{s}: each of {', '.join(ARMS)}")
    return picked


def frames(s: str) -> tuple:
    a, b = (int(x) for x in s.split("-"))
    return a, b


class Phone:
    def __init__(self, adb: list):
        self.adb = adb

    def sh(self, *cmd) -> str:
        out = subprocess.run(self.adb + ["shell", shlex.join(cmd)], capture_output=True, text=True, timeout=ADB_TIMEOUT_S)
        return out.stdout.strip()

    def networks(self) -> dict:
        return networks(self.sh("dumpsys", "connectivity"))

    def wait(self, ok, limit_s: float) -> tuple:
        """Polls the networks until `ok` holds or `limit_s` passes: (held, seconds waited, the last networks read)."""
        start = time.monotonic()
        while True:
            seen = self.networks()
            waited = time.monotonic() - start
            if ok(seen) or waited >= limit_s:
                return ok(seen), round(waited, 3), seen
            time.sleep(POLL_S)


class Run:
    def __init__(self, args, phone: Phone, out: Path):
        self.args, self.phone, self.out = args, phone, out
        self.log = (out / "rounds.jsonl").open("a", buffering=1)
        (out / "rows").mkdir(exist_ok=True)
        self.cycles = 0

    def row(self, **fields):
        self.log.write(json.dumps({**fields, "host_ms": phone_net.host_ms()}) + "\n")

    def set_always_on(self, value: int):
        """The setting, then wait for the cellular network to show (1) or go (0) while Wi-Fi is the default."""
        self.phone.sh("settings", "put", "global", "mobile_data_always_on", str(value))
        held, waited, seen = self.phone.wait(lambda n: n["wifi_default"] and (n["cellular"] is not None) == bool(value), SETTLE_MAX_S)
        self.row(event="settle", always_on=value, held=held, settle_s=waited, extra_s=SETTLE_EXTRA_S, networks=seen)
        time.sleep(SETTLE_EXTRA_S)

    def cycle(self, entry: dict, arm: str, attempt: int) -> dict:
        back, waited, seen = self.phone.wait(lambda n: n["wifi_default"], WIFI_BACK_MAX_S)
        about = {"block": entry["block"], "ask": entry["ask"], "always_on": entry["always_on"], "arm": arm, "attempt": attempt}
        if not back:
            self.phone.sh("svc", "wifi", "enable")
            self.row(event="skipped", **about, why="Wi-Fi not the default", wifi_wait_s=waited, networks=seen)
            return {"straddles": None}
        a, b = self.args.pace_frames if entry["ask"] == "pace" else self.args.fill_frames
        flags = ["--url", self.args.url, "--cert-sha256", self.args.cert_sha256, "--frames", f"{a}-{b}", "--timeout-s", str(CLIENT_TIMEOUT_S)]
        flags += ARMS[arm]
        if arm in BOUND:
            flags += ["--network", str(seen["default"])] if seen["default"] is not None else []
            flags += ["--standby", str(seen["cellular"])] if seen["cellular"] is not None else []
        if entry["ask"] == "pace":
            flags += ["--ask", "pace", "--pace-ms", str(PACE_MS)]
            flags += ["--switch", f"{WIFI_OFF_MS}=svc wifi disable", "--switch", f"{WIFI_ON_MS}=svc wifi enable"]
        else:
            flags += ["--ask", "fill", "--switch", f"first_byte:{(a + b) // 2}=svc wifi disable"]
        self.cycles += 1
        rows = self.out / "rows" / f"{self.cycles:03d}-{entry['ask']}-{entry['always_on']}-{arm}.tsv"
        try:
            ran = subprocess.run(self.phone.adb + ["shell", shlex.join([self.args.client, *flags])], capture_output=True, text=True, timeout=CLIENT_TIMEOUT_S + 30)
            exit, stdout, stderr = ran.returncode, ran.stdout, ran.stderr
        except subprocess.TimeoutExpired as e:
            exit, stdout, stderr = "timeout", e.stdout or "", e.stderr or ""
            stdout, stderr = (s.decode() if isinstance(s, bytes) else s for s in (stdout, stderr))
        rows.write_text(stdout)
        self.phone.sh("svc", "wifi", "enable")
        straddles = straddled(stdout) if entry["ask"] == "fill" else None
        result = {
            "event": "cycle", "cycle": self.cycles, **about, "order": entry["arms"], "wifi_default_before": back, "wifi_wait_s": waited,
            "default": seen["default"], "cellular": seen["cellular"], "cellular_present": seen["cellular"] is not None,
            "flags": flags, "exit": exit, "stderr": stderr.strip()[-500:], "rows": str(rows.relative_to(self.out)),
            "switches": switch_rows(stdout), "straddles": straddles,
        }
        self.row(**result)
        return result

    def round(self, entry: dict):
        for arm in entry["arms"]:
            if self.cycle(entry, arm, 1)["straddles"] is False:
                self.cycle(entry, arm, 2)

    def run(self, plan: list):
        current = None
        for entry in plan:
            if entry["always_on"] != current:
                self.set_always_on(entry["always_on"])
                current = entry["always_on"]
            self.round(entry)


def switch_rows(rows: str) -> list:
    return [line.split("\t")[4] for line in rows.splitlines() if line.split("\t")[1:2] == ["switch"]]


def straddled(rows: str) -> bool:
    """A frame whose first byte came before the first switch and whose last byte came after it."""
    cells = [line.split("\t") for line in rows.splitlines()[1:] if line.count("\t") >= 4]
    switch = next((int(c[0]) for c in cells if c[1] == "switch"), None)
    if switch is None:
        return False
    first = {c[2]: int(c[0]) for c in reversed(cells) if c[1] == "first_byte"}
    last = {c[2]: int(c[0]) for c in cells if c[1] == "last_byte"}
    return any(first[f] < switch < t for f, t in last.items() if f in first)


def restore(phone: Phone, always_on: str, wifi_on: str) -> dict:
    """The setting as it was (`null` means unset) and Wi-Fi on if it was; each step tried whatever the others did."""
    done = {}
    for name, cmd in (
        ("always_on", ("settings", "delete", "global", "mobile_data_always_on") if always_on == "null" else ("settings", "put", "global", "mobile_data_always_on", always_on)),
        ("wifi", ("svc", "wifi", "enable" if wifi_on != "0" else "disable")),
    ):
        try:
            phone.sh(*cmd)
            done[name] = " ".join(cmd)
        except (OSError, subprocess.SubprocessError) as e:
            done[name] = f"{type(e).__name__}: {e}"
    return done


def raise_exit(signum, _frame):
    raise SystemExit(128 + signum)


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--url", required=True)
    p.add_argument("--cert-sha256", required=True)
    p.add_argument("--pace-frames", required=True, type=frames, help="A-B, long enough to outlast the 20 s switch")
    p.add_argument("--fill-frames", required=True, type=frames)
    p.add_argument("--seed", required=True, type=int)
    p.add_argument("--rounds", type=int, default=12, help="blocks of the conditions")
    p.add_argument("--conditions", type=conditions, default=CONDITIONS, help="a subset, e.g. pace-1,fill-1,pace-0")
    p.add_argument("--arms", type=arms, default=tuple(ARMS), help="a subset, e.g. D1,E-os")
    p.add_argument("--fill-arms", type=arms, help="the fill rounds' arms instead, e.g. D1,E-os,C0 (c0-fill-moves.md)")
    p.add_argument("--adb", default="adb", help='the adb command, e.g. "adb -s SERIAL"')
    p.add_argument("--client", default="/data/local/tmp/switch-client")
    args = p.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    phone = Phone(shlex.split(args.adb))
    for s in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, raise_exit)
    always_on = phone.sh("settings", "get", "global", "mobile_data_always_on")
    wifi_on = phone.sh("settings", "get", "global", "wifi_on")
    run = Run(args, phone, args.out)
    plan = schedule(args.seed, args.rounds, args.conditions, args.arms, args.fill_arms)
    run.row(event="start", seed=args.seed, rounds=args.rounds, conditions=args.conditions, arms=args.arms, fill_arms=args.fill_arms, always_on_was=always_on, wifi_on_was=wifi_on, plan=plan)
    end = phone_net.start(phone.adb, args.out / "phone-net.jsonl")
    try:
        run.run(plan)
        return 0
    finally:
        end()
        run.row(event="restored", **restore(phone, always_on, wifi_on))


if __name__ == "__main__":
    sys.exit(main())
