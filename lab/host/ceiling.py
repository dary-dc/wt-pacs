#!/usr/bin/env python3
"""What the path between a client and the lab host carries before any transport claim: TCP and UDP each way, RTT and
loss at rest, and the host's CPU while it does. Standard library only, so the host needs nothing installed.
docs/design/lab-host.md §7."""
import argparse
import json
import os
import secrets
import socket
import struct
import sys
import threading
import time

MAX_SECS = 30
MAX_MBPS = 1000
PAYLOAD = 1200  # bytes of a UDP datagram, a QUIC packet's usual size
HEAD = struct.Struct("!8sIQ")  # token, sequence, sender's monotonic ns
UDP_SEGMENT = 103  # linux/udp.h: one send of many PAYLOAD-byte datagrams, as quinn sends (GSO)
BIN_S = 0.5


def cpu_ticks():
    with open("/proc/stat") as f:
        fields = [int(x) for x in f.readline().split()[1:]]
    return fields[3] + fields[4], sum(fields)  # idle + iowait, total


def busy_percent(before, after):
    idle, total = after[0] - before[0], after[1] - before[1]
    return round(100 * (1 - idle / total), 1) if total else None


def udp_errors():
    with open("/proc/net/snmp") as f:
        rows = [line.split() for line in f if line.startswith("Udp:")]
    return {k: int(v) for k, v in zip(rows[0][1:], rows[1][1:]) if k in ("InErrors", "RcvbufErrors", "SndbufErrors")}


def delta(before, after):
    return {k: after[k] - before[k] for k in before}


class Bins:
    """Bytes received per BIN_S from the first byte; the rate is read after the first `skip_s` (slow start)."""

    def __init__(self):
        self.first = self.last = None
        self.bins = []
        self.total = 0

    def add(self, n, t):
        if self.first is None:
            self.first = t
        self.last = t
        i = int((t - self.first) / BIN_S)
        self.bins.extend([0] * (i + 1 - len(self.bins)))
        self.bins[i] += n
        self.total += n

    def summary(self, skip_s=2.0):
        span = (self.last - self.first) if self.first is not None else 0
        steady = sorted(b * 8 / BIN_S / 1e6 for b in self.bins[int(skip_s / BIN_S):-1])
        return {"bytes": self.total, "span_s": round(span, 3),
                "mbps_mean": round(self.total * 8 / span / 1e6, 2) if span > 0 else None,
                "mbps_steady_median": round(steady[len(steady) // 2], 2) if steady else None,
                "mbps_steady_min": round(steady[0], 2) if steady else None,
                "mbps_steady_max": round(steady[-1], 2) if steady else None}


def paced_send(send, token, mbps, secs, gso=1):
    """Sends PAYLOAD-byte datagrams at `mbps` for `secs`, `gso` of them a send."""
    pad = bytes(PAYLOAD - HEAD.size)
    per_s = mbps * 1e6 / 8 / PAYLOAD
    start = time.monotonic()
    sent = failed = 0
    while (now := time.monotonic()) - start < secs:
        while sent < (now - start) * per_s:
            ns = time.monotonic_ns()
            try:
                send(b"".join(HEAD.pack(token, sent + i, ns) + pad for i in range(gso)))
            except OSError:
                failed += gso
            sent += gso
        time.sleep(0.0005)
    return {"sent": sent - failed, "send_failed": failed}


def udp_sender(sock, gso, addr=None):
    cmsg = [(socket.SOL_UDP, UDP_SEGMENT, struct.pack("=H", PAYLOAD))] if gso > 1 else []
    return lambda b: sock.sendmsg([b], cmsg, 0, *([addr] if addr else []))


def count_datagrams(sock, token, until, on_first=None):
    """Counts this test's datagrams until `until` (monotonic) or one second of silence after the first."""
    bins, seen, reordered, highest = Bins(), set(), 0, -1
    while True:
        now = time.monotonic()
        quiet = (now - bins.last > 1.0) if bins.last is not None else False
        if now > until or quiet:
            break
        sock.settimeout(0.2)
        try:
            data, _ = sock.recvfrom(65536)
        except socket.timeout:
            continue
        if len(data) < HEAD.size or data[:8] != token:
            continue
        _, seq, _ = HEAD.unpack_from(data)
        if bins.first is None and on_first:
            on_first()
        bins.add(len(data), time.monotonic())
        reordered += seq < highest
        highest = max(highest, seq)
        seen.add(seq)
    return bins, len(seen), highest + 1, reordered


def udp_socket(port=0):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4 << 20)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 4 << 20)
    s.bind(("", port))
    return s


def read_line(conn):
    buf = b""
    while not buf.endswith(b"\n"):
        chunk = conn.recv(1)
        if not chunk:
            break
        buf += chunk
    return buf.decode()


def send_json(conn, obj):
    conn.sendall((json.dumps(obj) + "\n").encode())


class Server:
    """One test at a time; it sends UDP only to the address its TCP control connection came from."""

    def __init__(self, port, log):
        self.port, self.log = port, log
        self.tcp = socket.create_server(("", port), reuse_port=False)
        self.udp = udp_socket(port)

    def serve(self, secs):
        end = time.monotonic() + secs
        while time.monotonic() < end:
            self.tcp.settimeout(1.0)
            try:
                conn, peer = self.tcp.accept()
            except socket.timeout:
                continue
            with conn:
                conn.settimeout(MAX_SECS + 15)
                try:
                    self.one(conn, peer[0])
                except (OSError, ValueError, KeyError) as e:
                    print(json.dumps({"error": type(e).__name__}), file=self.log, flush=True)

    def one(self, conn, peer_ip):
        line = read_line(conn)
        if not line:
            return
        ask = json.loads(line)
        test, secs, mbps = ask["test"], min(float(ask.get("secs", 10)), MAX_SECS), min(float(ask.get("mbps", 0)), MAX_MBPS)
        self.gso = max(1, min(int(ask.get("gso", 1)), 50))
        token = secrets.token_bytes(8)
        cpu0, err0, t0 = cpu_ticks(), udp_errors(), time.time()
        send_json(conn, {"ready": True, "token": token.hex()})
        result = getattr(self, test)(conn, peer_ip, token, secs, mbps)
        result |= {"test": test, "secs": secs, "mbps_offered": mbps or None, "gso": self.gso, "host_cpu_busy_pct": busy_percent(cpu0, cpu_ticks()),
                   "host_udp_errors": delta(err0, udp_errors()), "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0))}
        print(json.dumps(result), file=self.log, flush=True)
        send_json(conn, result)

    def data_connection(self, token, peer_ip):
        """The test's second connection: from the control's address, opening with its token; any other is closed."""
        end = time.monotonic() + 10
        while True:
            self.tcp.settimeout(max(0.1, end - time.monotonic()))
            data, peer = self.tcp.accept()
            data.settimeout(5)
            if peer[0] == peer_ip and data.recv(8, socket.MSG_WAITALL) == token:
                return data
            data.close()

    def tcp_up(self, conn, peer_ip, token, secs, mbps):
        bins = Bins()
        with self.data_connection(token, peer_ip) as data:
            data.settimeout(secs + 10)
            while chunk := data.recv(1 << 16):
                bins.add(len(chunk), time.monotonic())
        return {"host_received": bins.summary()}

    def tcp_down(self, conn, peer_ip, token, secs, mbps):
        block, sent = bytes(1 << 16), 0
        with self.data_connection(token, peer_ip) as data:
            start = time.monotonic()
            while time.monotonic() - start < secs:
                sent += data.send(block)
        return {"host_sent_bytes": sent}

    def udp_up(self, conn, peer_ip, token, secs, mbps):
        bins, unique, span, reordered = count_datagrams(self.udp, token, time.monotonic() + secs + 5)
        return {"host_received": bins.summary(), "datagrams_unique": unique, "highest_seq": span, "reordered": reordered}

    def punched(self, token, peer_ip):
        """The client's UDP address, from a datagram carrying the token sent from the control connection's address."""
        self.udp.settimeout(5)
        while True:
            data, addr = self.udp.recvfrom(65536)
            if addr[0] == peer_ip and data[:8] == token:
                return addr

    def udp_down(self, conn, peer_ip, token, secs, mbps):
        addr = self.punched(token, peer_ip)
        sent = paced_send(udp_sender(self.udp, self.gso, addr), token, mbps, secs, self.gso)
        return {"host_sent_datagrams": sent["sent"], "host_send_failed": sent["send_failed"]}

    def echo(self, conn, peer_ip, token, secs, mbps):
        end, echoed = time.monotonic() + secs + 3, 0
        self.udp.settimeout(0.5)
        while time.monotonic() < end:
            try:
                data, addr = self.udp.recvfrom(65536)
            except socket.timeout:
                continue
            if addr[0] == peer_ip and data[:8] == token:
                self.udp.sendto(data, addr)
                echoed += 1
        return {"host_echoed": echoed}


def ask(host, port, test, secs, mbps=0, gso=1):
    """Runs one test against the server; the client's own reading merged with the host's report."""
    with socket.create_connection((host, port), timeout=10) as conn:
        conn.settimeout(MAX_SECS + 20)
        send_json(conn, {"test": test, "secs": secs, "mbps": mbps, "gso": gso})
        token = bytes.fromhex(json.loads(read_line(conn))["token"])
        cpu0, err0 = cpu_ticks(), udp_errors()
        mine = CLIENT[test](host, port, token, secs, mbps, *([gso] if test == "udp_up" else []))
        mine |= {"client_cpu_busy_pct": busy_percent(cpu0, cpu_ticks()), "client_udp_errors": delta(err0, udp_errors())}
        return json.loads(read_line(conn)) | mine


def client_tcp_up(host, port, token, secs, mbps):
    block, sent = bytes(1 << 16), 0
    with socket.create_connection((host, port), timeout=10) as data:
        data.sendall(token)
        start = time.monotonic()
        while time.monotonic() - start < secs:
            sent += data.send(block)
        data.shutdown(socket.SHUT_WR)
        data.recv(1)
    return {"client_sent_bytes": sent}


def client_tcp_down(host, port, token, secs, mbps):
    bins = Bins()
    with socket.create_connection((host, port), timeout=10) as data:
        data.sendall(token)
        data.settimeout(secs + 10)
        while chunk := data.recv(1 << 16):
            bins.add(len(chunk), time.monotonic())
    return {"client_received": bins.summary()}


def client_udp_up(host, port, token, secs, mbps, gso=1):
    with udp_socket() as s:
        s.connect((host, port))
        sent = paced_send(udp_sender(s, gso), token, mbps, secs, gso)
    return {"client_sent_datagrams": sent["sent"], "client_send_failed": sent["send_failed"]}


def client_udp_down(host, port, token, secs, mbps):
    with udp_socket() as s:
        s.connect((host, port))
        arrived = threading.Event()

        def punch():
            for _ in range(50):
                if arrived.is_set():
                    return
                s.send(token)
                time.sleep(0.1)
        threading.Thread(target=punch, daemon=True).start()
        bins, unique, span, reordered = count_datagrams(s, token, time.monotonic() + secs + 8, arrived.set)
    return {"client_received": bins.summary(), "datagrams_unique": unique, "highest_seq": span, "reordered": reordered}


def client_echo(host, port, token, secs, mbps, every_s=0.1):
    """One probe every `every_s`; RTT from each echo, loss from the probes never echoed."""
    rtts = {}
    with udp_socket() as s:
        s.connect((host, port))
        s.settimeout(every_s)
        sent, start = 0, time.monotonic()
        while time.monotonic() - start < secs:
            s.send(HEAD.pack(token, sent, time.monotonic_ns()))
            sent += 1
            deadline = start + sent * every_s
            while (left := deadline - time.monotonic()) > 0:
                s.settimeout(left)
                try:
                    data = s.recv(65536)
                except socket.timeout:
                    break
                _, seq, t = HEAD.unpack_from(data)
                rtts.setdefault(seq, (time.monotonic_ns() - t) / 1e6)
        s.settimeout(2)
        try:
            while data := s.recv(65536):
                _, seq, t = HEAD.unpack_from(data)
                rtts.setdefault(seq, (time.monotonic_ns() - t) / 1e6)
        except socket.timeout:
            pass
    ms = sorted(rtts.values())
    return {"probes": sent, "echoed": len(ms), "rtt_ms_min": round(ms[0], 2) if ms else None,
            "rtt_ms_median": round(ms[len(ms) // 2], 2) if ms else None,
            "rtt_ms_p95": round(ms[int(len(ms) * 0.95)], 2) if ms else None}


CLIENT = {"tcp_up": client_tcp_up, "tcp_down": client_tcp_down, "udp_up": client_udp_up, "udp_down": client_udp_down,
          "echo": client_echo}


def plan(rounds, rates, secs):
    """Each round's tests, the order rotated a round so no test always follows the same one."""
    tests = [("echo", 10, 0), ("tcp_down", secs, 0), ("tcp_up", secs, 0)]
    tests += [(d, secs, r) for r in rates for d in ("udp_down", "udp_up")]
    return [tests[i % len(tests):] + tests[:i % len(tests)] for i in range(0, rounds * 3, 3)]


def wait_for(host, port, wait_s):
    end = time.monotonic() + wait_s
    while True:
        try:
            socket.create_connection((host, port), timeout=5).close()
            return True
        except OSError:
            if time.monotonic() > end:
                return False
            time.sleep(5)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="mode", required=True)
    s = sub.add_parser("serve")
    s.add_argument("--port", type=int, default=4434)
    s.add_argument("--for", dest="secs", type=float, required=True)
    c = sub.add_parser("client")
    c.add_argument("--host", required=True)
    c.add_argument("--port", type=int, default=4434)
    c.add_argument("--rounds", type=int, default=2)
    c.add_argument("--secs", type=float, default=8)
    c.add_argument("--rates", default="12.5,25,50,100,150", help="UDP offered rates, Mbit/s")
    c.add_argument("--wait", type=float, default=600, help="seconds to wait for the server")
    c.add_argument("--gso", type=int, default=1, help="UDP datagrams a send, up to 50")
    a = p.parse_args()
    if a.mode == "serve":
        Server(a.port, sys.stdout).serve(a.secs)
        return
    if not wait_for(a.host, a.port, a.wait):
        print(json.dumps({"error": "no server"}), flush=True)
        sys.exit(1)
    for i, tests in enumerate(plan(a.rounds, [float(r) for r in a.rates.split(",")], a.secs)):
        for test, secs, mbps in tests:
            try:
                row = ask(a.host, a.port, test, secs, mbps, a.gso)
            except (OSError, ValueError, KeyError) as e:
                row = {"test": test, "mbps_offered": mbps or None, "error": type(e).__name__}
            print(json.dumps({"round": i} | row), flush=True)
            time.sleep(1)


if __name__ == "__main__":
    os.environ.setdefault("PYTHONUNBUFFERED", "1")
    main()
