#!/usr/bin/env python3
"""The kernel link of docs/transport/evidence/sent-bytes.md §5, in place of `link_impair.py --tun`: a router's network
namespace between this one (the client's) and a server's, its two veth ports bridged, each port's egress a netem delay
with a tbf child that holds the rate and the tail-drop queue. Run inside `unshare -rn`, as the relay is.

usage: kernel_link.py [--rate-kbit 20000] [--queue-ms 100] [--delay-ms 75]

Prints `READY server_netns=PATH`; on SIGTERM, the relay's two tally lines (`tun …` and `tun bytes …`) from the router's
port counters and qdiscs, so `lab/htj2k-transports/checks.mjs`'s `tally` reads either link.
"""
import argparse
import json
import signal
import subprocess
import sys
import time

CLIENT, SERVER = "10.77.0.1", "10.77.0.2"
ETHERNET = 14  # bytes a veth counts per frame beyond the IP packet


def ns_of(proc):
    path = "/proc/%d/ns/net" % proc.pid
    own = subprocess.run(["readlink", "/proc/self/ns/net"], capture_output=True, text=True).stdout
    while subprocess.run(["readlink", path], capture_output=True, text=True).stdout == own:
        time.sleep(0.01)
    return path


def ip(ns, *cmd):
    pre = ["nsenter", "--net=" + ns] if ns else []
    subprocess.run(pre + list(cmd), check=True)


def counters(ns, dev):
    """(rx packets, rx bytes, tx packets, tx bytes, the tbf's drops) of one port."""
    link = json.loads(subprocess.run(["nsenter", "--net=" + ns, "ip", "-j", "-s", "link", "show", dev],
                                     capture_output=True, text=True, check=True).stdout)[0]["stats64"]
    qdiscs = json.loads(subprocess.run(["nsenter", "--net=" + ns, "tc", "-j", "-s", "qdisc", "show", "dev", dev],
                                       capture_output=True, text=True, check=True).stdout)
    drops = sum(q.get("drops", 0) for q in qdiscs if q["kind"] == "tbf")
    return link["rx"]["packets"], link["rx"]["bytes"], link["tx"]["packets"], link["tx"]["bytes"], drops


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rate-kbit", type=int, default=20000)
    ap.add_argument("--queue-ms", type=int, default=100)
    ap.add_argument("--delay-ms", type=int, default=75, help="one way, each direction")
    args = ap.parse_args()
    router, server = (subprocess.Popen(["unshare", "-n", "sleep", "infinity"]) for _ in range(2))
    try:
        serve(args, router, server)
    finally:
        for p in (router, server):
            p.kill()


def serve(args, router, server):
    rns, sns = ns_of(router), ns_of(server)
    ip(None, "ip", "link", "add", "wkc", "type", "veth", "peer", "name", "wkr0", "netns", str(router.pid))
    ip(sns, "ip", "link", "add", "wks", "type", "veth", "peer", "name", "wkr1", "netns", str(router.pid))
    ip(rns, "ip", "link", "add", "br0", "type", "bridge")
    limit = args.queue_ms * args.rate_kbit * 1000 // 8000
    for dev in ("wkr0", "wkr1"):
        ip(rns, "ip", "link", "set", dev, "master", "br0", "up")
        ip(rns, "tc", "qdisc", "add", "dev", dev, "root", "handle", "1:", "netem", "delay", "%dms" % args.delay_ms, "limit", "100000")
        ip(rns, "tc", "qdisc", "add", "dev", dev, "parent", "1:1", "handle", "10:", "tbf", "rate", "%dkbit" % args.rate_kbit,
           "burst", "3028", "limit", str(limit))
    ip(rns, "ip", "link", "set", "br0", "up")
    for ns, dev, addr in ((None, "wkc", CLIENT), (sns, "wks", SERVER)):
        # One packet per skb leaves each endpoint, so a port counts packets as they cross a wire.
        ip(ns, "ip", "link", "set", dev, "gso_max_segs", "1")
        ip(ns, "ip", "addr", "add", addr + "/24", "dev", dev)
        ip(ns, "ip", "link", "set", dev, "up")
    ip(sns, "ip", "link", "set", "lo", "up")
    print("READY kernel link rate %dkbit queue %d B delay %dms server_netns=%s" % (args.rate_kbit, limit, args.delay_ms, sns), flush=True)

    def finish(*_):
        c = counters(rns, "wkr0")  # receives from the client, sends to it
        s = counters(rns, "wkr1")
        ways = []
        for into, out in ((c, s), (s, c)):
            offered = into[1] - ETHERNET * into[0]
            sent = out[3] - ETHERNET * out[2]
            ways.append((out[2], out[4], sent, max(0, offered - sent)))
        (a, b) = ways
        print("tun client->server sent %d lost 0 overflowed %d codel 0 | server->client sent %d lost 0 overflowed %d codel 0"
              " promoted 0 not-ipv4 0 | unread 0 0" % (a[0], a[1], b[0], b[1]))
        print("tun bytes client->server sent %d lost 0 overflowed %d codel 0 | server->client sent %d lost 0 overflowed %d codel 0"
              % (a[2], a[3], b[2], b[3]), flush=True)
        sys.exit(0)

    signal.signal(signal.SIGTERM, finish)
    signal.signal(signal.SIGINT, finish)
    while True:
        signal.pause()


if __name__ == "__main__":
    main()
