#!/usr/bin/env python3
"""lab/host/ceiling.py: each test's two sides agree on loopback, and the server sends to no address but its client's."""
import io
import json
import socket
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ceiling  # noqa: E402


def server(port, secs=60):
    log = io.StringIO()
    s = ceiling.Server(port, log)
    threading.Thread(target=s.serve, args=(secs,), daemon=True).start()
    return log


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_both_sides_agree():
    """Every test runs and the host's count matches the client's, on loopback where nothing is lost."""
    port = free_port()
    server(port)
    rows = {t: ceiling.ask("127.0.0.1", port, t, 1, 20) for t in ("tcp_up", "tcp_down", "udp_up", "udp_down")}
    assert rows["tcp_up"]["host_received"]["bytes"] == rows["tcp_up"]["client_sent_bytes"] > 0, rows["tcp_up"]
    assert rows["tcp_down"]["client_received"]["bytes"] == rows["tcp_down"]["host_sent_bytes"] > 0, rows["tcp_down"]
    assert rows["udp_up"]["datagrams_unique"] == rows["udp_up"]["client_sent_datagrams"] > 2000, rows["udp_up"]
    assert rows["udp_down"]["datagrams_unique"] == rows["udp_down"]["host_sent_datagrams"] > 2000, rows["udp_down"]
    assert abs(rows["udp_down"]["client_received"]["mbps_mean"] - 20) < 2, rows["udp_down"]
    echo = ceiling.ask("127.0.0.1", port, "echo", 1)
    assert echo["probes"] == echo["echoed"] == echo["host_echoed"] == 10, echo
    assert echo["rtt_ms_min"] is not None and echo["host_cpu_busy_pct"] is not None, echo


def test_gso_sends_whole_datagrams():
    """With many datagrams a send, each arrives on its own at PAYLOAD bytes, numbered, and both sides count the same."""
    port = free_port()
    server(port)
    rows = {t: ceiling.ask("127.0.0.1", port, t, 1, 20, gso=10) for t in ("udp_up", "udp_down")}
    up, down = rows["udp_up"], rows["udp_down"]
    assert up["datagrams_unique"] == up["highest_seq"] == up["client_sent_datagrams"] > 2000, up
    assert down["datagrams_unique"] == down["highest_seq"] == down["host_sent_datagrams"] > 2000, down
    assert down["gso"] == 10 and down["client_received"]["bytes"] == ceiling.PAYLOAD * down["datagrams_unique"], down


def test_udp_only_to_the_control_address():
    """A datagram carrying the token from another address than the control connection's gets nothing sent to it."""
    port = free_port()
    log = server(port)
    with socket.create_connection(("127.0.0.1", port)) as conn:
        ceiling.send_json(conn, {"test": "udp_down", "secs": 1, "mbps": 20})
        token = bytes.fromhex(json.loads(ceiling.read_line(conn))["token"])
        other = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        other.bind(("127.0.0.2", 0))
        other.settimeout(0.3)
        got = 0
        for _ in range(20):
            other.sendto(token, ("127.0.0.1", port))
            try:
                got += len(other.recv(65536))
            except socket.timeout:
                pass
        assert got == 0, got
    time.sleep(6)
    assert '"error"' in log.getvalue(), log.getvalue()


def test_data_connection_needs_the_token():
    """A connection without the test's token is closed and the test still runs on the one that has it."""
    port = free_port()
    server(port)
    with socket.create_connection(("127.0.0.1", port)) as conn:
        ceiling.send_json(conn, {"test": "tcp_down", "secs": 1})
        token = bytes.fromhex(json.loads(ceiling.read_line(conn))["token"])
        with socket.create_connection(("127.0.0.1", port)) as stranger:
            stranger.sendall(b"x" * 8)
            stranger.settimeout(3)
            assert stranger.recv(1 << 16) == b""
        got = len(token) and ceiling.client_tcp_down("127.0.0.1", port, token, 1, 0)
        assert got["client_received"]["bytes"] > 0, got


def test_plan_rotates():
    """Each round runs every test once, starting from a different one."""
    rounds = ceiling.plan(3, [25, 50], 8)
    assert all(sorted(r) == sorted(rounds[0]) for r in rounds) and len(rounds[0]) == 7
    assert len({r[0] for r in rounds}) == 3


def test_steady_window_leaves_out_slow_start_and_the_last_bin():
    """The steady rate reads only the bins after the first 2 s and before the partial last one."""
    bins = ceiling.Bins()
    per_bin = [1_000] * 4 + [500_000] * 6 + [10]
    for i, n in enumerate(per_bin):
        bins.add(n, i * ceiling.BIN_S)
    s = bins.summary(2.0)
    assert s["mbps_steady_min"] == s["mbps_steady_max"] == s["mbps_steady_median"] == 8.0, s


def test_delta_counts_what_rose():
    """A counter that rose over the test reads as the positive increase."""
    assert ceiling.delta({"SndbufErrors": 3, "RcvbufErrors": 0}, {"SndbufErrors": 10, "RcvbufErrors": 0}) == \
        {"SndbufErrors": 7, "RcvbufErrors": 0}


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
