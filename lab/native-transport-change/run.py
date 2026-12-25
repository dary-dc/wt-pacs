#!/usr/bin/env python3
"""The visits of docs/transport/evidence/native-transport-arms.md §12 on a booted emulator, the servers already up on
the runner: each arm's `plain` and `switch` fill once a round, in a seeded order, Wi-Fi off at frame 8's first byte,
the wire read by tcpdump. One JSON line a visit, written as it lands. Behaviour only: no time here is a phone's.

  run.py --out FILE --end BYTES --cert-sha256 HEX [--rounds 10] [--seed 20261225] [--arms HE3,NQM] [--kinds switch]
         [--mutate migration-off] [--pcaps DIR]
"""
import argparse
import json
import queue
import random
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "session-survival")]
import emulator_networks  # noqa: E402
import wire  # noqa: E402

PKG = "net.wtpacs.transportchange"
CLIENT = "/data/local/tmp/switch-client"
HOST = "10.0.2.2"
ARMS = ("HE3", "HE3-off", "HE2", "OK2", "OKWS", "NQR", "NQM")
KINDS = ("plain", "switch")
SWITCH_FRAME = 8
LIMIT_MS = 120_000
SETTLE_S = 5
FILTER = "udp dst port 4433 or udp dst port 4434 or ((tcp dst port 4433 or tcp dst port 8443) and tcp[tcpflags] & tcp-syn != 0)"


def adb(*args, timeout=60):
    return subprocess.run(["adb", *args], capture_output=True, text=True, timeout=timeout)


def lines(proc):
    out = queue.Queue()

    def pump():
        for line in proc.stdout:
            out.put(line.rstrip("\r\n"))
        out.put(None)
    threading.Thread(target=pump, daemon=True).start()
    return out


def row_of(line):
    cols = line.split("\t")
    if len(cols) != 5 or not cols[0].isdigit():
        return None
    t, event, frame, size, note = cols
    number = (lambda v: int(v) if v not in ("", "-") else None)
    return [int(t), event, number(frame), number(size), "" if note == "-" else note]


def networks():
    state = emulator_networks.read("adb")
    return {"default": emulator_networks.default_transport(state), "wifi": emulator_networks.net_of(state, "WIFI"),
            "cellular": emulator_networks.net_of(state, "CELLULAR")}


def wait_until(test, timeout_s):
    start = time.monotonic()
    while time.monotonic() - start < timeout_s:
        state = networks()
        if test(state):
            return state, round(time.monotonic() - start, 1)
        time.sleep(0.5)
    return networks(), None


def ready():
    """Wi-Fi the default and a cellular network up, then the settle; None when not within 60 s."""
    state, waited = wait_until(lambda s: s["default"] == "WIFI" and s["cellular"] is not None, 60)
    if waited is not None:
        time.sleep(SETTLE_S)
    return state, waited


def start_client(arm, a, state):
    if arm in ("NQR", "NQM"):
        mode = "reconnect" if arm == "NQR" else "migrate"
        cmd = ["adb", "shell", CLIENT, "--url", f"https://{HOST}:4433/", "--cert-sha256", a.cert_sha256, "--mode", mode,
               "--trigger", "os", "--ask", "fill", "--frames", "0-15", "--timeout-s", str(LIMIT_MS // 1000),
               "--network", str(state["wifi"]), "--standby", str(state["cellular"])]
        return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), None
    adb("logcat", "-c")
    log = subprocess.Popen(["adb", "logcat", "-v", "raw", "-s", "ntc:I"], stdout=subprocess.PIPE, text=True)
    extras = ["--es", "arm", arm, "--es", "host", HOST, "--es", "end", str(a.end), "--ei", "last", "15",
              "--ei", "limit_ms", str(LIMIT_MS)] + (["--es", "mutate", a.mutate] if a.mutate else [])
    adb("shell", "am", "start", "-W", "-n", f"{PKG}/.Visit", *extras)
    return log, log


def visit(arm, kind, a, pcap):
    adb("shell", "am", "force-stop", PKG)
    state, waited = ready()
    out = {"arm": arm, "kind": kind, "mutate": a.mutate or None, "before": state, "ready_s": waited, "void": None}
    if waited is None:
        out["void"] = "Wi-Fi not the default or no cellular network within 60 s"
        return out
    dump = subprocess.Popen(["sudo", "tcpdump", "-i", "lo", "-U", "-s", "64", "-w", str(pcap), FILTER],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    begun = time.monotonic()
    proc, log = start_client(arm, a, state)
    rows, text, feed = [], [], lines(proc)
    while time.monotonic() - begun < LIMIT_MS / 1000 + 15:
        try:
            line = feed.get(timeout=1)
        except queue.Empty:
            continue
        if line is None:
            break
        row = row_of(line)
        if row is None:
            if line.strip() and len(text) < 20:
                text.append(line)
            continue
        rows.append(row)
        if kind == "switch" and "switch_s" not in out and row[1] == "first_byte" and row[2] == SWITCH_FRAME:
            out["switch_s"] = round(time.monotonic() - begun, 3)
            out["switch_exit"] = adb("shell", "svc", "wifi", "disable").returncode
        if row[1] == "end":
            break
    try:
        proc.wait(timeout=0 if log else 30)
    except subprocess.TimeoutExpired:
        proc.kill()
    adb("shell", "am", "force-stop", PKG)
    subprocess.run(["sudo", "kill", "-INT", str(dump.pid)])
    dump.wait(timeout=10)
    out["rows"], out["text"] = rows, text
    out["wire"] = wire.read(pcap.read_bytes(), [4433, 4434], [4433, 8443])
    if kind == "switch":
        adb("shell", "svc", "wifi", "enable")
        out["after"] = networks()
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--end", type=int, required=True, help="the fill's bytes: frames 0..15's envelopes")
    p.add_argument("--cert-sha256", required=True, type=lambda h: h if len(h) == 64 else sys.exit(f"--cert-sha256 {h!r}"))
    p.add_argument("--rounds", type=int, default=10)
    p.add_argument("--seed", type=int, default=20261225)
    p.add_argument("--arms", default=",".join(ARMS))
    p.add_argument("--kinds", default=",".join(KINDS))
    p.add_argument("--mutate", default="")
    p.add_argument("--label", default="counted")
    p.add_argument("--pcaps", type=Path)
    a = p.parse_args()
    pcaps = a.pcaps or a.out.parent / "pcaps"
    pcaps.mkdir(parents=True, exist_ok=True)
    arms, kinds = a.arms.split(","), a.kinds.split(",")
    with open(a.out, "a") as f:
        for r in range(a.rounds):
            order = [(arm, kind) for arm in arms for kind in kinds]
            random.Random(a.seed * 1000 + r).shuffle(order)
            for n, (arm, kind) in enumerate(order):
                row = visit(arm, kind, a, pcaps / f"{a.label}-{r:02d}-{n:02d}-{arm}-{kind}.pcap")
                row.update({"label": a.label, "round": r, "slot": n, "seed": a.seed})
                f.write(json.dumps(row) + "\n")
                f.flush()
                print(json.dumps({k: row.get(k) for k in ("label", "round", "slot", "arm", "kind", "void", "switch_s")}), flush=True)


if __name__ == "__main__":
    main()
