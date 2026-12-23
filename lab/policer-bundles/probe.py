"""The link's setup check: whole GSO sends and single datagrams through it, counted where they land. rule.md §Setup check.

  probe.py send HOST PORT TRIALS    (server side, from UDP 4433, which the profile shapes)
  probe.py recv PORT SECONDS        (client side; prints the arrivals by kind as JSON)
"""
import json, socket, struct, sys, time

UDP_SEGMENT = 103  # linux/udp.h
SIZE = 1200
KINDS = {"G2": 2, "G3": 3, "G7": 7, "G24": 24, "S24": 24, "G32": 32}  # G: one sendmsg of n datagrams; S: n sendmsg of one


def send(host, port, trials):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("0.0.0.0", 4433))
    for t in range(trials):
        for kind, n in (KINDS.items() if t % 2 == 0 else reversed(KINDS.items())):
            body = [kind.encode().ljust(SIZE, b".") for _ in range(n)]
            if kind[0] == "G":
                s.sendmsg([b"".join(body)], [(socket.SOL_UDP, UDP_SEGMENT, struct.pack("H", SIZE))], 0, (host, port))
            else:
                for b in body:
                    s.sendto(b, (host, port))
            time.sleep(0.2)  # the 32 kB bucket refills in 26 ms at 10 Mbit/s


def recv(port, seconds):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("0.0.0.0", port))
    s.settimeout(0.2)
    got, end = {k: 0 for k in KINDS}, time.monotonic() + seconds
    while time.monotonic() < end:
        try:
            d = s.recv(65536)
        except socket.timeout:
            continue
        kind = d[:4].rstrip(b".").decode()
        got[kind] = got.get(kind, 0) + 1
    print(json.dumps({"got": got, "sent": KINDS}))


if __name__ == "__main__":
    if sys.argv[1] == "send":
        send(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    else:
        recv(int(sys.argv[2]), float(sys.argv[3]))
