#!/usr/bin/env python3
"""The server's quinn trace around each try's return from an outage: docs/native/evidence/move-after-an-outage.md §3.
For each try, from the first packet received after a silence of SILENCE_S: the RTT samples recomputed as quinn takes
them, the pacer's and the window's blocks, the probes, the validation, and the bytes sent. Standard library only.

  trace_read.py emulator TRACE TRIES.jsonl   the emulator job: one server log, the tries' windows from tries.jsonl
  trace_read.py namespaces DIR               the namespaces job: DIR/<try>/server-trace.log[.gz] is the cell's log
  trace_read.py waits DIR                    the namespaces job's added waits, as reconnect-after-a-loss.md §8's metric
  trace_read.py moves DIR                    Wi-Fi's return: each try's server from its migration, and the trace kept
                                             within -0.5 to +1.5 s of each return (move-after-an-outage.md §4)
"""
import gzip
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SILENCE_S = 2.0
MAX_ACK_DELAY_S = 0.025
ACK_DELAY_EXPONENT = 3
WINDOWS_S = (0.1, 0.25, 0.5)
LINE = re.compile(r"^(?:\x1b\[[0-9;]*m)*(\d{4}-\d\d-\d\dT[\d:.]+)Z")
ANSI = re.compile(r"\x1b\[[0-9;]*m")
SEND = re.compile(r"send\{space=Data pn=(\d+)\}")
ACK = re.compile(r"recv\{space=Data pn=\d+\}: quinn_proto::connection: got frame Ack\(Ack \{ largest: (\d+), delay: (\d+)")
RECV = re.compile(r"got (?:Data|Initial|Handshake) packet \((\d+) bytes\) from (\S+)")
MIGRATED = re.compile(r"migration initiated remote=(\S+)")
SENT = re.compile(r"sending (\d+) bytes in (\d+) datagrams")
EVENTS = {"pacing": "blocked by pacing", "window": "blocked by congestion control",
          "amplification": "blocked by anti-amplification", "pto": "PTO fired", "lost": "packets lost",
          "validated": "new path validated", "migration": "migration initiated"}


def seconds(stamp):
    return datetime.fromisoformat(stamp).replace(tzinfo=timezone.utc).timestamp()


def lines(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", errors="replace") as f:
        for raw in f:
            m = LINE.match(raw)
            if m:
                yield seconds(m.group(1)), ANSI.sub("", raw)


class Rtt:
    """quinn-proto 0.11.19's RttEstimator::update (paths.rs 335), the ACK delay capped at the peer's max_ack_delay."""

    def __init__(self):
        self.smoothed = self.var = self.min = None

    def update(self, ack_delay, rtt):
        self.min = rtt if self.min is None else min(self.min, rtt)
        if self.smoothed is None:
            self.smoothed, self.var, self.min = rtt, rtt / 2, rtt
            return
        adjusted = rtt - ack_delay if self.min + ack_delay <= rtt else rtt
        self.var = (3 * self.var + abs(self.smoothed - adjusted)) / 4
        self.smoothed = (7 * self.smoothed + adjusted) / 8


def connection_events(stream):
    """(t, kind, value) for one connection's lines in time order; an Initial packet received starts a new one, and a
    migration to another address a new estimator, as `PathData::new` does."""
    sent_at, largest, rtt, remote_ip = {}, -1, Rtt(), None
    for t, text in stream:
        r = RECV.search(text)
        if r and "Initial" in text:
            sent_at, largest, rtt, remote_ip = {}, -1, Rtt(), r.group(2).rsplit(":", 1)[0].removeprefix("[::ffff:").rstrip("]")
            yield t, "connection", r.group(2)
        if r:
            yield t, "recv", r.group(2)
        s = SEND.search(text)
        if s:
            sent_at.setdefault(int(s.group(1)), t)
        a = ACK.search(text)
        if a:
            pn, delay = int(a.group(1)), int(a.group(2)) * 2 ** ACK_DELAY_EXPONENT / 1e6
            if pn > largest and pn in sent_at:
                largest = pn
                sample = t - sent_at[pn]
                rtt.update(min(delay, MAX_ACK_DELAY_S), sample)
                yield t, "sample", (sample, rtt.smoothed)
        b = SENT.search(text)
        if b:
            yield t, "sent", int(b.group(1))
        m = MIGRATED.search(text)
        if m:
            ip = m.group(1).rsplit(":", 1)[0].removeprefix("[::ffff:").rstrip("]")
            if remote_ip is not None and ip != remote_ip:
                rtt = Rtt()
            remote_ip = ip
        for kind, words in EVENTS.items():
            if words in text:
                yield t, kind, text.split(words, 1)[1].strip()[:80]


def returns(events):
    """Each return from a silence: the events from the first packet received after SILENCE_S without one."""
    out, last_recv, current = [], None, None
    for t, kind, value in events:
        if kind == "recv":
            if last_recv is not None and t - last_recv >= SILENCE_S:
                current = {"at": t, "silence_s": round(t - last_recv, 3), "events": []}
                out.append(current)
            last_recv = t
        if current is not None and t - current["at"] <= max(WINDOWS_S) * 4:
            current["events"].append((t - current["at"], kind, value))
    return out


def summary(back, smoothed_before):
    ev = back["events"]
    row = {"silence_s": back["silence_s"], "smoothed_before_ms": smoothed_before and round(smoothed_before * 1000, 1)}
    samples = [(dt, v) for dt, k, v in ev if k == "sample"]
    if samples:
        row["first_sample_ms"] = round(samples[0][1][0] * 1000, 1)
        row["smoothed_after_first_ms"] = round(samples[0][1][1] * 1000, 1)
        near = [dt for dt, (_, s) in samples if smoothed_before and s <= 2 * smoothed_before]
        row["smoothed_back_within_2x_ms"] = round(near[0] * 1000, 1) if near else None
        row["samples_in_0.5s"] = sum(1 for dt, _ in samples if dt <= 0.5)
    for kind in ("migration", "validated", "lost", "pto"):
        first = [dt for dt, k, _ in ev if k == kind]
        row[f"{kind}_ms"] = round(first[0] * 1000, 2) if first else None
    for kind in ("pacing", "window", "amplification", "pto"):
        row[f"{kind}_in_0.5s"] = sum(1 for dt, k, _ in ev if k == kind and dt <= 0.5)
    for w in WINDOWS_S:
        row[f"bytes_in_{w}s"] = sum(v for dt, k, v in ev if k == "sent" and dt <= w)
    return row


def smoothed_at(events, t):
    s = None
    for et, kind, value in events:
        if et >= t:
            break
        if kind == "sample":
            s = value[1]
    return s


def read_window(stream, label):
    events = list(connection_events(stream))
    for back in returns(events):
        row = {"try": label, "at": round(back["at"], 3), **summary(back, smoothed_at(events, back["at"]))}
        print(json.dumps(row))


def emulator(trace, tries):
    rows = [json.loads(x) for x in open(tries) if '"try"' in x]
    every = list(lines(trace))
    for r in rows:
        lo, hi = r["began"] / 1000, r["ended"] / 1000
        read_window(((t, x) for t, x in every if lo <= t <= hi), f"{r['try']} {r['arm']}")


def namespaces(directory):
    for log in sorted(Path(directory).glob("*/server-trace.log*")):
        order = [x.split("\t") for x in open(log.parent / "order.tsv") if x[0].isdigit()]
        every = list(lines(log))
        for n, arm, _, _ in order:
            switch = log.parent / f"{int(n):02d}-{arm}" / "switch.tsv"
            stamps = [int(x.split("\t")[1]) / 1e9 for x in open(switch)]
            lo, hi = stamps[0], stamps[-1]
            read_window(((t, x) for t, x in every if lo <= t <= hi), f"{n} {arm}")


def added_wait(arrivals, change):
    """The longest gap between frames from the change on, less the longest gap before it (seconds)."""
    before = [b - a for a, b in zip(arrivals, arrivals[1:]) if b <= change]
    after = [b - a for a, b in zip([change] + [x for x in arrivals if x > change], [x for x in arrivals if x > change])]
    return max(after, default=float("inf")) - max(before, default=0.0)


def after_move(events, change):
    """From the first migration after `change` (else from `change`): validation, blocks and bytes sent in each window."""
    t0 = next((t for t, k, _ in events if k == "migration" and t >= change), change)
    later = [(t - t0, k, v) for t, k, v in events if t >= t0]
    row = {"migration_ms": round((t0 - change) * 1000, 1) if t0 != change else None,
           "remote": next((v for _, k, v in later if k == "migration"), None)}
    row["validated_ms"] = next((round(dt * 1000, 1) for dt, k, _ in later if k == "validated"), None)
    for kind in ("pacing", "window", "amplification", "pto"):
        row[f"{kind}_in_0.3s"] = sum(1 for dt, k, _ in later if k == kind and dt <= 0.3)
    for w in (0.1, 0.2, 0.3):
        row[f"bytes_in_{w}s"] = sum(v for dt, k, v in later if k == "sent" and dt <= w)
    return row


def moves(directory):
    for cell in sorted(Path(directory).glob("*/order.tsv")):
        every = list(lines(cell.parent / "server-trace.log.gz"))
        with gzip.open(cell.parent / "server-trace-windows.log.gz", "wt") as kept:
            for n, arm, _, _ in (x.split("\t") for x in open(cell) if x[0].isdigit()):
                switch = [x.split("\t") for x in open(cell.parent / f"{int(n):02d}-{arm}" / "switch.tsv")]
                at = next(int(x[1]) / 1e9 for x in switch if x[2].strip() == "wifi_appears")
                window = [(t, x) for t, x in every if at - 0.5 <= t <= at + 1.5]
                kept.writelines(x if x.endswith("\n") else x + "\n" for _, x in window)
                print(json.dumps({"try": f"{n} {arm}", **after_move(list(connection_events(window)), at)}))


def change_at(switch_lines):
    """The monotonic second of the switch's first step: both networks down, or Wi-Fi appearing."""
    return next(int(x.split("\t")[0]) / 1e9 for x in switch_lines if x.rstrip().endswith(("both_down", "wifi_appears")))


def waits(directory):
    for order in sorted(Path(directory).glob("*/order.tsv")):
        for n, arm, _, code in (x.split("\t") for x in open(order) if x[0].isdigit()):
            d = order.parent / f"{int(n):02d}-{arm}"
            rows = [x.rstrip("\n").split("\t") for x in open(d / "rows.tsv")][1:]
            zero = int(rows[0][4].split("=")[1]) / 1e9
            arrivals = [zero + int(r[0]) / 1e6 for r in rows if r[1] == "last_byte"]
            change = change_at(open(d / "switch.tsv"))
            print(json.dumps({"try": f"{n} {arm}", "exit": int(code), "frames": len(arrivals),
                              "wait_ms": round(added_wait(arrivals, change) * 1000, 1)}))


if __name__ == "__main__":
    {"emulator": lambda: emulator(sys.argv[2], sys.argv[3]), "namespaces": lambda: namespaces(sys.argv[2]),
     "waits": lambda: waits(sys.argv[2]), "moves": lambda: moves(sys.argv[2])}[sys.argv[1]]()
