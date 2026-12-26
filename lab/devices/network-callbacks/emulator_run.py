#!/usr/bin/env python3
"""The logger's behaviour run on a booted emulator: Wi-Fi off and on in each of three app states, in a seeded order,
beside phone_net.py; then callback_times.py's rows, each with the state it ran in. Behaviour only: no time from it is a
phone's. docs/native/evidence/network-callback-times.md §The emulator run

  emulator_run.py APK OUT [--rounds 4] [--seed 20261224]
"""

import argparse
import json
import random
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent.parent / "session-survival")]
import callback_times  # noqa: E402
import emulator_networks  # noqa: E402
import phone_net  # noqa: E402

PKG = "net.wtpacs.networkcallbacks"
STATES = ("front", "service", "neither")
SETTLE_S = 3
DEFAULT_TIMEOUT_S = 30


def adb(*args):
    return subprocess.run(["adb", *args], check=True, capture_output=True, text=True).stdout.strip()


def into(state):
    """The app in front with its logger; sent home with it; or sent home with it stopped."""
    adb("shell", "am", "start", "-W", "-n", f"{PKG}/.MainActivity")
    if state == "neither":
        adb("shell", "am", "start", "-W", "-n", f"{PKG}/.MainActivity", "--ez", "stop", "true")
    if state != "front":
        adb("shell", "input", "keyevent", "KEYCODE_HOME")
    time.sleep(SETTLE_S)


def switch(command, want):
    adb("shell", "svc", "wifi", command)
    _, waited = emulator_networks.wait_for("adb", want, DEFAULT_TIMEOUT_S)
    time.sleep(SETTLE_S)
    return waited


def main():
    p = argparse.ArgumentParser()
    p.add_argument("apk")
    p.add_argument("out", type=Path)
    p.add_argument("--rounds", type=int, default=4)
    p.add_argument("--seed", type=int, default=20261224)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    adb("install", "-r", a.apk)
    adb("shell", "pm", "grant", PKG, "android.permission.POST_NOTIFICATIONS")
    switch("enable", "WIFI")
    end = phone_net.start(["adb"], a.out / "phone-net.jsonl", every_s=10)
    order = random.Random(a.seed)
    blocks = []
    with open(a.out / "blocks.jsonl", "w") as f:
        for r in range(a.rounds):
            states = list(STATES)
            order.shuffle(states)
            for state in states:
                into(state)
                block = {"round": r, "state": state, "from_ms": float(adb("shell", "date", "+%s%3N"))}
                block["off_waited_s"] = switch("disable", "CELLULAR")
                block["on_waited_s"] = switch("enable", "WIFI")
                block["to_ms"] = float(adb("shell", "date", "+%s%3N"))
                blocks.append(block)
                f.write(json.dumps(block) + "\n")
    end()
    rows = [json.loads(l) for l in open(a.out / "phone-net.jsonl")]
    switches = callback_times.switches(callback_times.events(rows))
    with open(a.out / "switches.jsonl", "w") as f:
        for s in switches:
            s["state"] = next((b["state"] for b in blocks if b["from_ms"] <= s["at_ms"] <= b["to_ms"]), None)
            f.write(json.dumps(s) + "\n")
    by_state = {st: [s for s in switches if s["state"] == st] for st in STATES}
    seen = {st: {"switches": len(v), "void": sorted({s["void"] for s in v if s["void"]}), "unheard": sum(not s["heard"] for s in v)}
            for st, v in by_state.items()}
    print(json.dumps({"summary": callback_times.summary(switches), "by_state": seen}, indent=1))


if __name__ == "__main__":
    main()
