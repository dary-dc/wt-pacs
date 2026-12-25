#!/usr/bin/env python3
"""An Android emulator's networks over adb: which exist, which is the default, and the default following Wi-Fi off and
on. docs/transport/evidence/emulator-network-switch.md. Standard library only.

  emulator_networks.py [--adb PATH] networks         one JSON line: the networks and the default
  emulator_networks.py [--adb PATH] switch [--cycles 3] [--timeout 30]
                                                     a JSON line a step: Wi-Fi off, then on, and the default after each
  emulator_networks.py [--adb PATH] watch [--every 2]  a JSON line a reading, until killed: the default, each network's
                                                     id, and mobile_data_always_on
  emulator_networks.py rounds HANDOVER WATCH [CLOCKS]
                                                     a JSON line a round of handover.py's rows: the reading before it,
                                                     the first after it, the cellular ids seen inside it; with CLOCKS,
                                                     the last before its Wi-Fi drop and whether that drop is void
  emulator_networks.py [--adb PATH] holders          the packages holding, or logged holding, a REQUEST for CELLULAR
  emulator_networks.py order HANDOVER SOCKETS CLOCKS  a JSON line a switch: the page's events after it in the order they
                                                     came, and the networks of the sockets before and after the first
                                                     dial it brought
  emulator_networks.py dials HANDOVER SOCKETS CLOCKS  a JSON line a dial after a switch: the link type of the `change`
                                                     before it, and its sockets' networks as `order` reads them
  emulator_networks.py [--adb PATH] sockets [--port 4433] [--every 1]
                                                     a JSON line a reading, until killed: each UDP socket to that port,
                                                     the network its local address is on (adbd as root)
"""
import argparse
import json
import re
import subprocess
import time


def mask(address):
    return address.rsplit(".", 1)[0] + ".x"


def agents(dump):
    """Each network once, its IPv4 addresses unmasked."""
    networks = []
    for line in dump.splitlines():
        if "NetworkAgentInfo{" not in line or "network{" not in line:
            continue
        net = int(re.search(r"network\{(\d+)\}", line).group(1))
        if any(n["net"] == net for n in networks):
            continue
        transports = re.search(r"Transports: ([A-Z_|]+)", line)
        iface = re.search(r"InterfaceName: (\S+)", line)
        addresses = re.search(r"LinkAddresses: \[([^\]]*)\]", line)
        networks.append({
            "net": net,
            "transports": transports.group(1).split("|") if transports else [],
            "interface": iface.group(1) if iface else None,
            "ipv4": re.findall(r"(\d+\.\d+\.\d+\.\d+)/\d+", addresses.group(1)) if addresses else [],
        })
    return networks


def parse(dump):
    networks = agents(dump)
    seen = {a for n in networks for a in n["ipv4"]}
    for n in networks:
        n["ipv4"] = [mask(a) for a in n["ipv4"]]
    default = re.search(r"Active default network: (\d+)", dump)
    return {"default": int(default.group(1)) if default else None, "distinct_ipv4": len(seen), "networks": networks}


def dumpsys(adb):
    return subprocess.run([adb, "shell", "dumpsys", "connectivity"], check=True, capture_output=True, text=True).stdout


def read(adb):
    return parse(dumpsys(adb))


def cellular_holders(dump):
    """Not a LISTEN, nor the system's BACKGROUND_REQUEST: a REQUEST keeps the cellular network up while Wi-Fi is default."""
    return sorted(set(re.findall(r"\[ REQUEST id=\d+, \[ Transports: CELLULAR .*?RequestorPkg: (\S+)", dump)))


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


def udp_sockets(proc_net_udp, port):
    """(local IPv4, local port) of each socket whose remote port is `port`; /proc/net/udp's little-endian hex, and
    udp6's IPv4-mapped form, read alike."""
    out = []
    for line in proc_net_udp.splitlines():
        cols = line.split()
        if len(cols) < 3 or ":" not in cols[2] or int(cols[2].rsplit(":", 1)[1], 16) != port:
            continue
        address, local_port = cols[1].rsplit(":", 1)
        out.append((".".join(str(b) for b in bytes.fromhex(address[-8:])[::-1]), int(local_port, 16)))
    return out


def socket_reading(networks, sockets, unix_ms):
    def owner(ip):
        return next(("|".join(n["transports"]) for n in networks if ip in n["ipv4"]), "unbound" if ip == "0.0.0.0" else "other")
    return {"unix_ms": unix_ms, "sockets": [{"port": p, "network": owner(ip), "net": next(
        (n["net"] for n in networks if ip in n["ipv4"]), None)} for ip, p in sockets]}


def watch_sockets(a):
    while True:
        dump = subprocess.run([a.adb, "shell", "dumpsys", "connectivity"], check=True, capture_output=True, text=True).stdout
        udp = subprocess.run([a.adb, "shell", "cat", "/proc/net/udp", "/proc/net/udp6"], check=True, capture_output=True,
                             text=True).stdout
        print(json.dumps(socket_reading(agents(dump), udp_sockets(udp, a.port), round(time.time() * 1000))), flush=True)
        time.sleep(a.every)


def offset_ms(clocks):
    """The emulator's clock (the page's) less the host's (the readings'), from `clocks: emulator <ms> host <ms>`."""
    emulator, host = re.search(r"emulator (\d+) host (\d+)", clocks).groups()
    return int(emulator) - int(host)


def switch_order(row, readings, offset):
    """Per switch, from the page's events after it (in the order the worker posted them, not by time): the first
    `change`, `online` and `closed` of the session open at it, by index; the first dial it brought, whether that dial was
    ready before the open session's `closed`, and the sockets' networks in the last reading before that dial and the
    first after its ready that holds a port the earlier did not. Page times less `offset` are the readings' clock."""
    events = row["result"]["events"] if row.get("result") else []
    ats = [s["at"] for s in row["switches"]] + [float("inf")]
    out = []
    for k, sw in enumerate(row["switches"]):
        after = [(i, e) for i, e in enumerate(events) if sw["at"] <= e["at"] < ats[k + 1]]
        dialled = {e["dial"] for e in events if e["kind"] == "dial" and e["at"] < sw["at"]}
        ended = {e["dial"] for e in events if e["kind"] == "closed" and e["at"] < sw["at"]}
        open_dial = max(dialled - ended, default=None)
        first = lambda pred: next((i for i, e in after if pred(e)), None)
        closed = first(lambda e: e["kind"] == "closed" and e["dial"] == open_dial)
        dial_i = first(lambda e: e["kind"] == "dial")
        new = events[dial_i]["dial"] if dial_i is not None else None
        ready_i = first(lambda e: e["kind"] == "dial-ready" and e["dial"] == new)
        line = {"round": row["round"], "arm": row["arm"], "to": sw["to"], "open_dial": open_dial,
                "change": first(lambda e: e["kind"] == "change"), "online": first(lambda e: e["kind"] == "online"),
                "closed": closed, "closed_by": None if closed is None else
                ("error" if "error" in events[closed] else "code"),
                "dial": dial_i, "ready": ready_i, "ready_before_closed": None if ready_i is None else
                (closed is None or ready_i < closed), "before": None, "after": None}
        if ready_i is not None:
            line["before"], line["after"] = socket_networks(
                readings, events[dial_i]["at"] - offset, events[ready_i]["at"] - offset)
        out.append(line)
    return out


def socket_networks(readings, dial_at, ready_at):
    """The sockets' networks in the last reading before the dial, and the new sockets' in the first reading after its
    ready that holds a port the earlier did not; None for a reading missing."""
    earlier = [r for r in readings if r["unix_ms"] < dial_at]
    if not earlier:
        return None, None
    old = {s["port"] for s in earlier[-1]["sockets"]}
    later = next((r for r in readings if r["unix_ms"] > ready_at and {s["port"] for s in r["sockets"]} - old), None)
    return (sorted(s["network"] for s in earlier[-1]["sockets"]),
            later and sorted(s["network"] for s in later["sockets"] if s["port"] not in old))


def switch_dials(row, readings, offset):
    """Per switch, every dial it brought, in the worker's order: the link type the latest `change` since the switch
    named (None before any), how many `change`s since the switch came before it, its time after the switch on the
    readings' clock (to order dials across rounds, not a phone's time), and its sockets as `switch_order` reads them."""
    events = row["result"]["events"] if row.get("result") else []
    ats = [s["at"] for s in row["switches"]] + [float("inf")]
    out = []
    for k, sw in enumerate(row["switches"]):
        named, changes = None, 0
        for e in (e for e in events if sw["at"] <= e["at"] < ats[k + 1]):
            if e["kind"] == "change":
                named, changes = e["link"]["type"], changes + 1
            elif e["kind"] == "dial":
                ready = next((r for r in events if r["kind"] == "dial-ready" and r["dial"] == e["dial"]), None)
                before, after = socket_networks(readings, e["at"] - offset, ready["at"] - offset) if ready else (None, None)
                out.append({"round": row["round"], "arm": row["arm"], "to": sw["to"], "dial": e["dial"],
                            "on_change_naming": named, "changes_before": changes,
                            "after_switch_ms": round(e["at"] - offset - sw["at"]), "ready": ready is not None,
                            "before": before, "after": after})
    return out


def per_round(rounds, readings, offset=None):
    """`began` and `ended` are handover.py's host-clock milliseconds, as is each reading's `unix_ms`; a switch's `at` is
    the page's, less `offset` on the host's. With `offset`, a drop is void unless the last reading before it has Wi-Fi
    the default and no cellular network."""
    out = []
    for r in rounds:
        before = [x for x in readings if x["unix_ms"] < r["began"]]
        after = [x for x in readings if x["unix_ms"] > r["ended"]]
        inside = [x["cellular"] for x in readings if r["began"] <= x["unix_ms"] <= r["ended"]]
        line = {"round": r["round"], "before": before[-1] if before else None, "after": after[0] if after else None,
                "cellular_inside": sorted(set(inside), key=lambda c: (c is None, c))}
        if offset is not None:
            drop = r["switches"][0]["at"] - offset if r.get("switches") else float("-inf")
            last = [x for x in readings if x["unix_ms"] < drop]
            line["at_drop"] = last[-1] if last else None
            line["drop_void"] = not last or last[-1]["default"] != "WIFI" or last[-1]["cellular"] is not None
        out.append(line)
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
    sub.add_parser("holders")
    s = sub.add_parser("switch")
    s.add_argument("--cycles", type=int, default=3)
    s.add_argument("--timeout", type=float, default=30)
    sub.add_parser("watch").add_argument("--every", type=float, default=2)
    for cmd in ("order", "dials"):
        o = sub.add_parser(cmd)
        for name in ("handover", "sockets", "clocks"):
            o.add_argument(name)
    k = sub.add_parser("sockets")
    k.add_argument("--port", type=int, default=4433)
    k.add_argument("--every", type=float, default=1)
    r = sub.add_parser("rounds")
    r.add_argument("handover")
    r.add_argument("watch")
    r.add_argument("clocks", nargs="?")
    a = ap.parse_args(argv)
    if a.cmd == "networks":
        print(json.dumps(read(a.adb)))
    elif a.cmd == "holders":
        print("\n".join(cellular_holders(dumpsys(a.adb))))
    elif a.cmd == "switch":
        switch(a)
    elif a.cmd == "watch":
        watch(a)
    elif a.cmd == "sockets":
        watch_sockets(a)
    else:
        rows = lambda path: [json.loads(l) for l in open(path) if l.strip()]
        if a.cmd in ("order", "dials"):
            readings, offset = rows(a.sockets), offset_ms(open(a.clocks).read())
            per_row = switch_order if a.cmd == "order" else switch_dials
            lines = [line for row in rows(a.handover) for line in per_row(row, readings, offset)]
        else:
            offset = offset_ms(open(a.clocks).read()) if a.clocks else None
            lines = per_round(rows(a.handover), rows(a.watch), offset)
        for line in lines:
            print(json.dumps(line))


if __name__ == "__main__":
    main()
