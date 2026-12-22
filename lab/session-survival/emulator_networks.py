#!/usr/bin/env python3
"""An Android emulator's networks over adb: which exist, which is the default, and the default following Wi-Fi off and
on. docs/transport/evidence/emulator-network-switch.md. Standard library only.

  emulator_networks.py [--adb PATH] networks         one JSON line: the networks and the default
  emulator_networks.py [--adb PATH] switch [--cycles 3] [--timeout 30]
                                                     a JSON line a step: Wi-Fi off, then on, and the default after each
  emulator_networks.py [--adb PATH] watch [--every 2]  a JSON line a reading, until killed: the default, each network's
                                                     id, and mobile_data_always_on
  emulator_networks.py rounds HANDOVER WATCH         a JSON line a round of handover.py's rows: the reading before it,
                                                     the first after it, the cellular ids seen inside it
"""
import argparse
import json
import re
import subprocess
import time


def mask(address):
    return address.rsplit(".", 1)[0] + ".x"


def parse(dump):
    networks, seen = [], set()
    for line in dump.splitlines():
        if "NetworkAgentInfo{" not in line or "network{" not in line:
            continue
        net = int(re.search(r"network\{(\d+)\}", line).group(1))
        if any(n["net"] == net for n in networks):
            continue
        transports = re.search(r"Transports: ([A-Z_|]+)", line)
        iface = re.search(r"InterfaceName: (\S+)", line)
        addresses = re.search(r"LinkAddresses: \[([^\]]*)\]", line)
        ipv4 = re.findall(r"(\d+\.\d+\.\d+\.\d+)/\d+", addresses.group(1)) if addresses else []
        networks.append({
            "net": net,
            "transports": transports.group(1).split("|") if transports else [],
            "interface": iface.group(1) if iface else None,
            "ipv4": [mask(a) for a in ipv4],
        })
        seen.update(ipv4)
    default = re.search(r"Active default network: (\d+)", dump)
    return {"default": int(default.group(1)) if default else None, "distinct_ipv4": len(seen), "networks": networks}


def read(adb):
    out = subprocess.run([adb, "shell", "dumpsys", "connectivity"], check=True, capture_output=True, text=True).stdout
    return parse(out)


def default_transport(state):
    for n in state["networks"]:
        if n["net"] == state["default"]:
            return "|".join(n["transports"])
    return None


def wait_for(adb, want, timeout):
    start = time.monotonic()
    while True:
        state = read(adb)
        if default_transport(state) == want or time.monotonic() - start > timeout:
            return state, round(time.monotonic() - start, 1)
        time.sleep(0.5)


def net_of(state, transport):
    return next((n["net"] for n in state["networks"] if transport in n["transports"]), None)


def reading(state, always_on, unix_ms):
    return {"unix_ms": unix_ms, "default": default_transport(state), "cellular": net_of(state, "CELLULAR"),
            "wifi": net_of(state, "WIFI"), "mobile_data_always_on": always_on}


def watch(a):
    while True:
        state = read(a.adb)
        always_on = subprocess.run([a.adb, "shell", "settings", "get", "global", "mobile_data_always_on"],
                                   check=True, capture_output=True, text=True).stdout.strip()
        print(json.dumps(reading(state, always_on, round(time.time() * 1000))), flush=True)
        time.sleep(a.every)


def per_round(rounds, readings):
    """`began` and `ended` are handover.py's host-clock milliseconds, as is each reading's `unix_ms`."""
    out = []
    for r in rounds:
        before = [x for x in readings if x["unix_ms"] < r["began"]]
        after = [x for x in readings if x["unix_ms"] > r["ended"]]
        inside = [x["cellular"] for x in readings if r["began"] <= x["unix_ms"] <= r["ended"]]
        out.append({"round": r["round"], "before": before[-1] if before else None, "after": after[0] if after else None,
                    "cellular_inside": sorted(set(inside), key=lambda c: (c is None, c))})
    return out


def switch(a):
    for cycle in range(a.cycles):
        for action, want in (("disable", "CELLULAR"), ("enable", "WIFI")):
            subprocess.run([a.adb, "shell", "svc", "wifi", action], check=True)
            state, waited = wait_for(a.adb, want, a.timeout)
            got = default_transport(state)
            print(json.dumps({"cycle": cycle, "wifi": action, "want": want, "default": got, "ok": got == want,
                              "waited_s": waited, "networks": state["networks"]}), flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--adb", default="adb")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("networks")
    s = sub.add_parser("switch")
    s.add_argument("--cycles", type=int, default=3)
    s.add_argument("--timeout", type=float, default=30)
    sub.add_parser("watch").add_argument("--every", type=float, default=2)
    r = sub.add_parser("rounds")
    r.add_argument("handover")
    r.add_argument("watch")
    a = ap.parse_args(argv)
    if a.cmd == "networks":
        print(json.dumps(read(a.adb)))
    elif a.cmd == "switch":
        switch(a)
    elif a.cmd == "watch":
        watch(a)
    else:
        rows = lambda path: [json.loads(l) for l in open(path) if l.strip()]
        for line in per_round(rows(a.handover), rows(a.watch)):
            print(json.dumps(line))


if __name__ == "__main__":
    main()
