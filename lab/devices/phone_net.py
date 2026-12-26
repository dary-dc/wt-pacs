#!/usr/bin/env python3
"""The phone's own network events over adb, one JSON row a line: logcat's lines from the default network's owner, `ip
monitor`, and clock checks of the phone's wall clock against this host's. lab/devices/README.md §The phone's network log

  phone_net.py --out phone-net.jsonl [--adb "adb -s SERIAL"] [--tag ConnectivityService ...] [--every 60]
"""

import argparse
import json
import shlex
import subprocess
import sys
import threading
import time

TAGS = ("ConnectivityService", "NetworkCallbacks")
ADB_TIMEOUT_S = 10


def host_ms() -> float:
    return time.time() * 1000


def logcat_row(line: str) -> dict:
    """`logcat -v epoch`'s line: seconds on the phone's wall clock first; a line without them is kept unparsed."""
    head = line.split(maxsplit=1)
    try:
        return {"source": "logcat", "phone_ms": float(head[0]) * 1000, "line": line}
    except (IndexError, ValueError):
        return {"source": "logcat", "line": line}


def clock_row(adb: list) -> dict:
    """The phone's wall clock read between two of this host's: the offset is good to half the spread."""
    before = host_ms()
    try:
        out = subprocess.run(adb + ["shell", "date", "+%s.%N"], capture_output=True, text=True, timeout=ADB_TIMEOUT_S).stdout.strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        out = f"{type(e).__name__}: {e}"
    after = host_ms()
    try:
        return {"source": "clock", "phone_ms": float(out) * 1000, "host_before_ms": before, "host_after_ms": after}
    except ValueError:
        return {"source": "clock", "refused": out, "host_before_ms": before, "host_after_ms": after}


class Log:
    def __init__(self, path):
        self.file = open(path, "a", buffering=1)
        self.lock = threading.Lock()

    def write(self, row: dict):
        with self.lock:
            self.file.write(json.dumps({**row, "host_ms": host_ms()}) + "\n")


def follow(cmd: list, source: str, parse, log: Log, procs: list):
    """Every line `cmd` prints, as it prints it; a command that ends says how, so a refused `ip monitor` is a row."""
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except OSError as e:
        return log.write({"source": source, "exit": None, "stderr": f"{type(e).__name__}: {e}"})
    procs.append(p)
    for line in p.stdout:
        log.write(parse(line.rstrip("\n")))
    log.write({"source": source, "exit": p.wait(), "stderr": p.stderr.read().strip()[-500:]})


def start(adb: list, out, tags=TAGS, every_s=60.0):
    """Starts the followers and the clock checks; the returned call stops them with a last clock check."""
    log = Log(out)
    procs = []
    stop = threading.Event()
    log.write(clock_row(adb))
    commands = {
        "logcat": (adb + ["logcat", "-v", "epoch", "-T", "1", "-s", *tags], logcat_row),
        "ip": (adb + ["shell", "TZ=UTC", "ip", "-timestamp", "monitor", "link", "address", "route", "rule"], lambda l: {"source": "ip", "line": l}),
    }
    for source, (cmd, parse) in commands.items():
        threading.Thread(target=follow, args=(cmd, source, parse, log, procs), daemon=True).start()

    def checks():
        while not stop.wait(every_s):
            log.write(clock_row(adb))

    threading.Thread(target=checks, daemon=True).start()

    def end():
        stop.set()
        for p in procs:
            p.terminate()
        log.write(clock_row(adb))

    return end


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, help="JSON rows, appended")
    p.add_argument("--adb", default="adb", help='the adb command, e.g. "adb -s SERIAL"')
    p.add_argument("--tag", action="append", help=f"a logcat tag to keep (default {', '.join(TAGS)})")
    p.add_argument("--every", type=float, default=60.0, help="s between clock checks")
    args = p.parse_args()
    end = start(shlex.split(args.adb), args.out, tuple(args.tag or TAGS), args.every)
    print(f"logging to {args.out}; ctrl-C ends", file=sys.stderr)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        end()


if __name__ == "__main__":
    main()
