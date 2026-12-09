#!/usr/bin/env python3
"""Server arms switched on the host's clock inside one job, every server recreated for each slot, a switch log of when
each arm served; the deploy is put back as deployed at the end, whatever happened. docs/design/lab-host.md §5.

  arms.sh slot_s=<s> blocks=<n> [stats] <arm>...    an arm: LABEL, or LABEL:<flag>[=<value>], one token a flag
"""
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FLAGS = {
    "congestion": re.compile(r"[a-z-]+"),
    "initial-window-bytes": re.compile(r"[0-9]{1,9}"),
    "send-window-follows-cwnd": None,
    "stream-mode": re.compile(r"[a-z-]+"),
}
LABEL = re.compile(r"[A-Z]{1,3}")
SERVERS = ("server", "exact")


def parsed(args):
    """(slot_s, blocks, stats, {label: [server flags]}) in the arms' given order, or a ValueError naming the bad word."""
    slot_s = blocks = None
    stats, arms = False, {}
    for word in args:
        key, _, value = word.partition("=")
        if key in ("slot_s", "blocks") and value.isdigit() and int(value) > 0:
            slot_s, blocks = (int(value), blocks) if key == "slot_s" else (slot_s, int(value))
        elif word == "stats":
            stats = True
        else:
            label, _, flag = word.partition(":")
            if not LABEL.fullmatch(label):
                raise ValueError(f"{word}: an arm is LABEL[:flag[=value]], LABEL one to three capitals")
            arms.setdefault(label, [])
            if flag:
                arms[label] += server_flag(word, flag)
    if not (slot_s and blocks) or not 2 <= len(arms) <= 3:
        raise ValueError("slot_s=<s> blocks=<n> and two or three arms")
    return slot_s, blocks, stats, arms


def server_flag(word, flag):
    name, has_value, value = flag.partition("=")
    if name not in FLAGS:
        raise ValueError(f"{word}: only {', '.join(FLAGS)}")
    form = FLAGS[name]
    if (form is None) == bool(has_value) or (form and not form.fullmatch(value)):
        raise ValueError(f"{word}: {name} {'takes no value' if form is None else 'needs a value of ' + form.pattern}")
    return [f"--{name}"] + ([value] if has_value else [])


def williams(n):
    """lab/order.mjs's Williams rows: every arm at every position, and after every other, equally often."""
    first, k = [0], 1
    while len(first) < n:
        first.append(k)
        if len(first) < n:
            first.append(n - k)
        k += 1
    rows = [[(u + r) % n for u in first] for r in range(n)]
    return [x for row in rows for x in (row, row[::-1])] if n % 2 else rows


def schedule(labels, blocks):
    """(block, label) for every slot: two arms run A B B A A B ..., three a Williams square and its mirrors."""
    rows = williams(len(labels))
    return [(b, labels[i]) for b in range(blocks) for i in rows[b % len(rows)]]


def now_ms():
    return int(time.time() * 1000)


class Deploy:
    """The running deploy's compose project, as lab/host/deploy.sh started it."""

    def __init__(self, src, stats):
        files = ["deploy/compose.yml", "deploy/compose.host.yml"] + (["lab/host/compose.stats.yml"] if stats else [])
        self.compose = ["docker", "compose", "-p", "wt-pacs"] + [a for f in files for a in ("-f", str(Path(src, f)))]
        running = self.run("ps", "--services", "--status", "running").split()
        self.servers = [s for s in SERVERS if s in running]
        if "server" not in self.servers:
            raise RuntimeError("no running server: deploy first (lab/host/deploy.sh <commit> [stats])")
        config = json.loads(self.run("config", "--format", "json"))
        self.commands = {s: config["services"][s]["command"] for s in self.servers}

    def run(self, *args, extra=()):
        return subprocess.run([*self.compose, *extra, *args], check=True, capture_output=True, text=True).stdout

    def serve(self, flags, scratch):
        """Every server recreated with its deployed command plus `flags`; returns once each is healthy."""
        override = Path(scratch, "arm.json")
        override.write_text(json.dumps({"services": {s: {"command": self.commands[s] + flags} for s in self.servers}}))
        self.run("up", "-d", "--wait", "--no-build", "--no-deps", "--force-recreate", *self.servers, extra=("-f", str(override)))


def collect(results, slot, label):
    """The slot's path rows, before its servers are recreated: lab/host/path-stats.sh into $RESULTS/slot-<n>-<label>/."""
    out = Path(results, f"slot-{slot:03d}-{label}")
    out.mkdir()
    subprocess.run(["bash", str(HERE / "path-stats.sh")], env={**os.environ, "RESULTS": str(out)}, check=True)


def main(args):
    try:
        slot_s, blocks, stats, arms = parsed(args)
    except ValueError as e:
        print(f"arms.sh: {e}")
        return 2
    results = os.environ["RESULTS"]
    deploy = Deploy(os.environ["LAB_SRC"], stats)
    log = Path(results, "switch.jsonl")
    print(f"servers {' '.join(deploy.servers)}; arms {json.dumps(arms)}; {blocks} blocks of {slot_s} s a slot", flush=True)
    # The runner's timeout sends SIGTERM: leaving through `finally` puts the deploy back.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    with tempfile.TemporaryDirectory() as scratch, open(log, "a") as switches:
        try:
            for slot, (block, label) in enumerate(schedule(list(arms), blocks)):
                deploy.serve(arms[label], scratch)
                start = now_ms()
                time.sleep(slot_s)
                end = now_ms()
                row = {"slot": slot, "block": block, "arm": label, "flags": arms[label], "start": start, "end": end}
                switches.write(json.dumps(row) + "\n")
                switches.flush()
                print(f"slot {slot} block {block} {label} {end - start} ms", flush=True)
                if stats:
                    collect(results, slot, label)
        finally:
            deploy.serve([], scratch)
            switches.write(json.dumps({"restored": now_ms()}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
