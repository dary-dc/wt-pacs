#!/usr/bin/env python3
"""The pilot's flood of docs/server/evidence/load-by-transport.md §5 (amendment A2): what the empty link carries at
sessions × 20 Mbit/s, TCP and UDP, from the server's namespace to the clients'. Standard library only.

  flood.py sink --proto tcp|udp --sessions N --secs S              in the clients' namespace: prints one JSON line
  flood.py send --proto tcp|udp --sessions N --secs S --to HOST    in the server's: N connections or N paced flows
"""
import argparse
import json
import socket
import threading
import time

PORT = 5201
DATAGRAM = 1200
SEGMENTS = 10  # datagrams a UDP_SEGMENT send
UDP_SEGMENT = 103  # linux/udp.h
SESSION_MBPS = 20


def sink(proto, sessions, secs):
    per_second = [0] * (int(secs) + 4)
    lock = threading.Lock()
    t0 = time.monotonic()

    def count(n):
        k = int(time.monotonic() - t0)
        if k < len(per_second):
            with lock:
                per_second[k] += n

    if proto == "udp":
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8 << 20)
        s.bind(("0.0.0.0", PORT))
        s.settimeout(1)
        while time.monotonic() - t0 < secs + 3:
            try:
                count(len(s.recv(65536)))
            except socket.timeout:
                pass
    else:
        listener = socket.create_server(("0.0.0.0", PORT), backlog=sessions)
        listener.settimeout(secs + 3)

        def drain(conn):
            with conn:
                while (b := conn.recv(1 << 20)):
                    count(len(b))

        threads = []
        for _ in range(sessions):
            conn, _ = listener.accept()
            threads.append(threading.Thread(target=drain, args=(conn,), daemon=True))
            threads[-1].start()
        for t in threads:
            t.join(secs + 3)
    steady = sorted(per_second[3:int(secs)])  # the first seconds hold slow start and the queue's fill
    print(json.dumps({"proto": proto, "sessions": sessions, "offered_mbps": sessions * SESSION_MBPS,
                      "carried_mbps": round(steady[len(steady) // 2] * 8 / 1e6, 1) if steady else 0,
                      "per_second_mbps": [round(b * 8 / 1e6, 1) for b in per_second]}), flush=True)


def send(proto, sessions, secs, host):
    end = time.monotonic() + secs
    if proto == "udp":
        socks = []
        for _ in range(sessions):
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_UDP, UDP_SEGMENT, DATAGRAM)
            s.connect((host, PORT))
            socks.append(s)
        burst = b"\0" * (DATAGRAM * SEGMENTS)
        every = len(burst) * 8 / (sessions * SESSION_MBPS * 1e6)  # seconds between bursts, all flows together
        due = time.monotonic()
        k = 0
        while due < end:
            try:
                socks[k % sessions].send(burst)
            except OSError:
                pass
            k += 1
            due += every
            if (wait := due - time.monotonic()) > 0:
                time.sleep(wait)
        return
    block = b"\0" * (1 << 16)

    def pour():
        with socket.create_connection((host, PORT)) as c:
            while time.monotonic() < end:
                c.sendall(block)

    threads = [threading.Thread(target=pour) for _ in range(sessions)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("role", choices=["sink", "send"])
    ap.add_argument("--proto", choices=["tcp", "udp"], required=True)
    ap.add_argument("--sessions", type=int, required=True)
    ap.add_argument("--secs", type=float, default=30)
    ap.add_argument("--to")
    a = ap.parse_args()
    if a.role == "sink":
        sink(a.proto, a.sessions, a.secs)
    else:
        send(a.proto, a.sessions, a.secs, a.to)


if __name__ == "__main__":
    main()
