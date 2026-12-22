#!/usr/bin/env python3
"""An Android emulator's networks over adb: which exist, which is the default, and the default following Wi-Fi off and
on. docs/transport/evidence/emulator-network-switch.md. Standard library only.

  emulator_networks.py [--adb PATH] networks         one JSON line: the networks and the default
  emulator_networks.py [--adb PATH] switch [--cycles 3] [--timeout 30]
                                                     a JSON line a step: Wi-Fi off, then on, and the default after each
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
    a = ap.parse_args(argv)
    if a.cmd == "networks":
        print(json.dumps(read(a.adb)))
    else:
        switch(a)


if __name__ == "__main__":
    main()
