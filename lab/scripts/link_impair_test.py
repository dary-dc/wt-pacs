#!/usr/bin/env python3
"""lab/scripts/link_impair.py's held jitter and `delay` datagram, each on a pipe or a relay of its own."""
import argparse
import random
import select
import socket
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import link_impair  # noqa: E402


def pipe(jitter_ms=2.0, hold_ms=0.0, mode="reorder", delay_ms=13.0):
    args = argparse.Namespace(delay_ms=delay_ms, jitter_ms=jitter_ms, jitter_hold_ms=hold_ms,
                              jitter_mode=mode, queue_pkts=0, queue_bytes=0, queue_ms=0.0, loss=0.0,
                              loss_model="iid")
    return link_impair.Pipe(args, random.Random(20261227), link_impair.Link())


def offsets(p, departures):
    for d in departures:
        p.schedule(d, b"x", None)
    return [due - d for (due, _, _, _), d in zip(sorted(p.pending, key=lambda e: e[1]), departures)]


def test_a_held_offset_is_one_per_span():
    """Under --jitter-hold-ms every packet leaving in one span gets the same offset, and the next span draws anew."""
    departures = [k * 0.004 for k in range(26)]
    got = offsets(pipe(hold_ms=52.0), departures)
    first, second = set(round(o, 9) for o in got[:13]), set(round(o, 9) for o in got[13:])
    assert len(first) == 1 and len(second) == 1, (first, second)
    assert first != second, "the second span kept the first's offset"


def test_without_hold_each_packet_draws():
    """With no hold, the offset is drawn per packet, as before the flag."""
    got = offsets(pipe(), [k * 0.004 for k in range(13)])
    assert len(set(round(o, 9) for o in got)) == 13, got


def test_a_held_offset_is_ordered():
    """A held span that falls behind the last never overtakes it: --jitter-hold-ms delivers in sequence."""
    p = pipe(jitter_ms=5.0, hold_ms=10.0)
    departures = [k * 0.001 for k in range(200)]
    for d in departures:
        p.schedule(d, b"x", None)
    dues = [due for due, seq, _, _ in sorted(p.pending, key=lambda e: e[1])]
    assert dues == sorted(dues)
    spans = set(round(o, 9) for o in offsets(pipe(jitter_ms=5.0, hold_ms=10.0), departures))
    assert len(spans) > 2, "the test's own spans did not vary"


def test_delay_moves_from_the_next_packet():
    """Setting the one-way delay moves every packet scheduled after it and none before."""
    p = pipe(jitter_ms=0.0)
    p.schedule(1.0, b"before", None)
    p.args.delay_ms = 39.0
    p.schedule(1.0, b"after", None)
    dues = {payload: round(due - 1.0, 9) for due, _, payload, _ in p.pending}
    assert dues == {b"before": 0.013, b"after": 0.039}, dues


def free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def test_the_delay_datagram_reaches_the_relay():
    """A `delay 39` control datagram is answered DELAY 39 and leaves the relay running."""
    ctrl, udp_in, udp_out = free_port(), free_port(), free_port()
    relay = subprocess.Popen([sys.executable, "-I", str(HERE / "link_impair.py"), "--udp", f"{udp_in}:{udp_out}",
                              "--delay-ms", "13", "--control-port", str(ctrl)],
                             stdout=subprocess.PIPE, text=True)
    try:
        assert relay.stdout.readline().startswith("READY")
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.sendto(b"delay 39", ("127.0.0.1", ctrl))
        line = relay.stdout.readline() if select.select([relay.stdout], [], [], 5)[0] else "(nothing in 5 s)"
        assert line.strip() == "DELAY 39 ms one way", line
        assert relay.poll() is None
        s.sendto(b"quit", ("127.0.0.1", ctrl))
        relay.wait(timeout=5)
    finally:
        relay.kill()


def test_a_window_leaves_the_exit_tally_whole():
    """`window` reports and clears the packets since the last one; the tally at exit still counts the whole run."""
    ctrl, udp_in = free_port(), free_port()
    echo = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    echo.bind(("127.0.0.1", 0))
    echo.settimeout(5)
    relay = subprocess.Popen([sys.executable, "-I", str(HERE / "link_impair.py"), "--udp",
                              f"{udp_in}:{echo.getsockname()[1]}", "--control-port", str(ctrl)],
                             stdout=subprocess.PIPE, text=True)
    try:
        assert relay.stdout.readline().startswith("READY")
        client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        client.settimeout(5)

        def through(n):
            for _ in range(n):
                client.sendto(b"x" * 100, ("127.0.0.1", udp_in))
                data, back = echo.recvfrom(2048)
                echo.sendto(data, back)
                client.recvfrom(2048)

        through(3)
        client.sendto(b"window", ("127.0.0.1", ctrl))
        through(2)
        client.sendto(b"window", ("127.0.0.1", ctrl))
        client.sendto(b"quit", ("127.0.0.1", ctrl))
        out, _ = relay.communicate(timeout=10)
    finally:
        relay.kill()
    counts = [(line.startswith("WINDOW"), int(line.split(" packets ")[1].split()[0]))
              for line in out.splitlines() if "flow client " in line]
    assert counts == [(True, 3), (True, 2), (False, 5)], counts


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("ok", t.__name__)
