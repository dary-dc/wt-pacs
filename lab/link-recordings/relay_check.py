#!/usr/bin/env python3
"""Whether `lab/scripts/link_impair.py --trace` delivers a recording's own rate: a window of the trace is replayed
through the relay to a local echo, sent open loop above the window's busiest 100 ms so its queue never empties, and
what comes back in each 100 ms bin is compared with the window's own opportunities in that bin. One JSON row a run.
The protocol and the pass rule: `docs/transport/evidence/links-from-recordings.md` §Protocol.

usage: relay_check.py TRACE START_S LEN_S [--label NAME] [--out rows.jsonl]
"""
import argparse
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RELAY = os.path.join(HERE, "..", "scripts", "link_impair.py")
MTU = 1500
HEADROOM = 1.2
QUEUE_PKTS = 20000


def window(path, start_s, len_s):
    lo, hi = int(start_s * 1000), int((start_s + len_s) * 1000)
    with open(path, "rb") as f:
        ms = [int(x) - lo for x in f.read().split() if lo < int(x) <= hi]
    if not ms:
        sys.exit("an empty window")
    return ms


def bins(ms, period, first, last):
    want = {b: 0 for b in range(first, last + 1)}
    for loop in range(last * 100 // period + 2):
        for t in ms:
            b = (loop * period + t) // 100
            if b in want:
                want[b] += 1
    return want


def echo(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 32 << 20)
    s.bind(("127.0.0.1", port))
    while True:
        d, a = s.recvfrom(65535)
        s.sendto(d, a)


def free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def send(sock, port, rate_pps, seconds):
    payload, start, sent, batch_s = b"x" * MTU, time.monotonic(), 0, 0.001
    end = start + seconds
    while True:
        now = time.monotonic()
        if now >= end:
            break
        due = int((now - start) * rate_pps)
        while sent < due:
            try:
                sock.sendto(payload, ("127.0.0.1", port))
                sent += 1
            except BlockingIOError:
                break
        time.sleep(batch_s)
    return sent, start, time.monotonic()


def run(args):
    ms = window(args.trace, args.start, args.len)
    period = ms[-1]
    peak = max(bins(ms, period, 0, period // 100 - 1).values())
    rate_pps = HEADROOM * peak * 10
    fd, cut = tempfile.mkstemp(suffix=".trace")
    with os.fdopen(fd, "w") as f:
        f.write("\n".join(map(str, ms)) + "\n")
    up, down = free_port(), free_port()
    echo_pid = os.fork()
    if echo_pid == 0:
        echo(down)
    relay = subprocess.Popen([sys.executable, "-I", RELAY, "--udp", f"{up}:{down}", "--trace", cut,
                              "--queue-pkts", str(QUEUE_PKTS), "--rate-up-kbit", "0", "--self-timing"],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    ready = relay.stdout.readline()
    epoch = float(re.search(r"epoch=([0-9.]+)", ready).group(1))
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 64 << 20)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 8 << 20)
    sock.bind(("127.0.0.1", 0))
    r, w = os.pipe()
    sender = os.fork()
    if sender == 0:
        sock.setblocking(False)
        sent, t0, t1 = send(sock, up, rate_pps, period / 1000.0)
        os.write(w, json.dumps([sent, t0, t1]).encode())
        os._exit(0)
    sock.settimeout(1.0)
    arrivals = []
    while True:
        try:
            sock.recvfrom(65535)
            arrivals.append(time.monotonic())
        except socket.timeout:
            if os.waitpid(sender, os.WNOHANG)[0]:
                break
    sent, t0, t1 = json.loads(os.read(r, 4096))
    relay.terminate()
    tally = relay.communicate(timeout=10)[0]
    os.kill(echo_pid, 9)
    os.waitpid(echo_pid, 0)
    os.unlink(cut)
    first, last = int((t0 - epoch) * 10) + 1, int((t1 - epoch) * 10) - 1
    want = bins(ms, period, first, last)
    got = {b: 0 for b in want}
    for t in arrivals:
        b = int((t - epoch) * 10)
        if b in got:
            got[b] += 1
    diffs = [got[b] - want[b] for b in want]
    timing = re.findall(r"self-timing[^\n]*", tally)
    row = {
        "label": args.label or os.path.basename(args.trace), "start_s": args.start, "len_s": args.len,
        "window_sha256": hashlib.sha256("\n".join(map(str, ms)).encode()).hexdigest()[:16],
        "trace_mbit": round(len(ms) * MTU * 8 / period / 1e3, 2), "peak_bin_pkts": peak,
        "send_mbit_wanted": round(rate_pps * MTU * 8 / 1e6, 1),
        "send_mbit_got": round(sent * MTU * 8 / (t1 - t0) / 1e6, 1),
        "bins": len(want), "trace_pkts": sum(want.values()), "delivered_pkts": sum(got.values()),
        "worst_bin_pkts": max(abs(d) for d in diffs), "bins_within_1": sum(1 for d in diffs if abs(d) <= 1),
        "void": any("VOID" in t for t in timing), "timing": timing[-1] if timing else "",
    }
    row["pass"] = (abs(row["delivered_pkts"] - row["trace_pkts"]) <= row["bins"] and not row["void"]
                   and row["send_mbit_got"] >= row["send_mbit_wanted"] * 0.95)
    return row


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("trace")
    ap.add_argument("start", type=float)
    ap.add_argument("len", type=float)
    ap.add_argument("--label")
    ap.add_argument("--out")
    args = ap.parse_args()
    line = json.dumps(run(args))
    print(line)
    if args.out:
        with open(args.out, "a") as f:
            f.write(line + "\n")


if __name__ == "__main__":
    main()
