#!/usr/bin/env python3
"""Reads each form of forms.json back through link_impair.py on this host: the idle round trip,
the downlink's and the uplink's delivered rate under an open-loop load at 1.5x, and the round trip
once the downlink's queue stands. Prints one line a form with the relay's own self-timing verdict.
Why the forms are what they are: docs/transport/link-profiles.md §5.

usage: check_forms.py [form ...]     TRACES=lab/.traces (the trace form is skipped without its file)
"""
import json
import os
import socket
import statistics
import struct
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RELAY = os.path.join(HERE, "..", "scripts", "link_impair.py")
TRACES = os.environ.get("TRACES", os.path.join(HERE, "..", ".traces"))
BIG, SMALL = 1200, 64  # bytes of a loaded and of an idle datagram
HEADER = struct.Struct("!dI")  # send time, then the size the echo returns


def echo(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8 << 20)
    s.bind(("127.0.0.1", port))
    while True:
        d, a = s.recvfrom(65535)
        size = HEADER.unpack_from(d)[1]
        s.sendto(d[:HEADER.size].ljust(size, b"\0"), a)


def blast(port, send, reply, pps, seconds):
    """Open loop at `pps`; returns (received times, round trips) of the replies."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8 << 20)
    s.connect(("127.0.0.1", port))
    got = []

    def receive():
        s.settimeout(0.5)
        while True:
            try:
                d = s.recv(65535)
            except socket.timeout:
                return
            now = time.monotonic()
            got.append((now, now - HEADER.unpack_from(d)[0]))

    t = threading.Thread(target=receive)
    t.start()
    start = time.monotonic()
    k = 0
    while time.monotonic() - start < seconds:
        due = start + k / pps
        time.sleep(max(0.0, due - time.monotonic()))
        s.send(HEADER.pack(time.monotonic(), reply).ljust(send, b"\0"))
        k += 1
    time.sleep(3.0)
    t.join()
    s.close()
    return got


def rate_kbit(got, size, seconds):
    """Delivered over the second half of the load, when the queue stands."""
    half = [g for g in got if g[0] >= got[0][0] + seconds / 2]
    return len(half) * size * 8 / 1000 / (half[-1][0] - half[0][0]) if len(half) > 1 else 0.0


def arg(args, name, default=0.0):
    return float(args[args.index(name) + 1]) if name in args else default


def check(name, form, ports):
    args = [a.replace("{traces}", TRACES) for a in form["args"]]
    if "--trace" in args and not os.path.exists(args[args.index("--trace") + 1]):
        return "%-10s skipped: no trace at %s" % (name, args[args.index("--trace") + 1])
    relay_in, echo_port = ports
    relay = subprocess.Popen([sys.executable, RELAY, "--udp", "%d:%d" % (relay_in, echo_port), "--self-timing", *args],
                             stdout=subprocess.PIPE, text=True)
    try:
        ready = relay.stdout.readline()
        assert ready.startswith("READY"), ready
        down = arg(args, "--rate-kbit") or float(ready.split("mean_kbit=")[1].split()[0])
        up = arg(args, "--rate-up-kbit", down)
        idle = statistics.median(rtt for _, rtt in blast(relay_in, SMALL, SMALL, 10, 2.0)) * 1000
        seconds = max(4.0, 6 * arg(args, "--queue-ms") / 1000)  # at 1.5x the queue stands by 2x its depth
        loaded = blast(relay_in, SMALL, BIG, 1.5 * down * 1000 / 8 / BIG, seconds)
        got_down = rate_kbit(loaded, BIG, seconds)
        standing = statistics.median(rtt for when, rtt in loaded if when >= loaded[0][0] + seconds / 2) * 1000
        got_up = rate_kbit(blast(relay_in, BIG, SMALL, 1.5 * up * 1000 / 8 / BIG, 4.0), BIG, 4.0)
    finally:
        relay.terminate()
        tally = relay.communicate(timeout=10)[0]
    timing = next((line for line in tally.splitlines() if line.startswith("self-timing")), "self-timing none")
    return ("%-10s idle %.1f ms (2 x delay %.0f) | down %.0f of %.0f kbit/s | up %.0f of %.0f | loaded %.0f ms "
            "(idle + queue %.0f) | %s" % (name, idle, 2 * arg(args, "--delay-ms"), got_down, down, got_up, up, standing,
                                          idle + arg(args, "--queue-ms"), timing))


def main():
    forms = json.load(open(os.path.join(HERE, "forms.json")))
    names = sys.argv[1:] or list(forms)
    echo_port = 47000 + os.getpid() % 1000
    sys.setswitchinterval(0.0002)
    threading.Thread(target=echo, args=(echo_port,), daemon=True).start()
    for k, name in enumerate(names):
        print(check(name, forms[name], (45000 + os.getpid() % 1000 + k, echo_port)), flush=True)


if __name__ == "__main__":
    main()
