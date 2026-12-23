#!/usr/bin/env python3
"""The kernel link of docs/transport/evidence/sent-bytes.md §5 (lab/sent-bytes/kernel_link.py there), with the four forms
of docs/server/evidence/load-by-transport.md §5: a router's namespace between this one (the clients') and a server's,
each port's egress a netem delay with a tbf child. Run inside `unshare -rn`.

usage: link.py --form clean|r1|bursts|police --sessions N [--delay-ms 40] [--queue-ms 100]

Prints `READY server_netns=PATH router_netns=PATH`, then holds the namespaces until SIGTERM.
"""
import argparse
import signal
import subprocess
import time

CLIENT, SERVER = "10.77.0.1", "10.77.0.2"
RATE_KBIT = 20000  # a session's share: the link is sessions × this
POLICE_BURST = 25000  # bytes a session, c40-police's queue (amendment A2)
# netem's loss toward the client, per form; `bursts` is b1-40's Gilbert-Elliott chain, 1 % on average.
LOSS = {"clean": [], "r1": ["loss", "1%"], "bursts": ["loss", "gemodel", "0.2525%", "25%"], "police": []}


def ns_of(proc):
    path = "/proc/%d/ns/net" % proc.pid
    own = subprocess.run(["readlink", "/proc/self/ns/net"], capture_output=True, text=True).stdout
    while subprocess.run(["readlink", path], capture_output=True, text=True).stdout == own:
        time.sleep(0.01)
    return path


def ip(ns, *cmd):
    subprocess.run((["nsenter", "--net=" + ns] if ns else []) + list(cmd), check=True)


def commands(form, sessions, delay_ms, queue_ms):
    """The router's qdisc commands: (port, argv) in order. wkr0 sends to the clients, wkr1 to the server."""
    rate = RATE_KBIT * sessions
    limit = queue_ms * rate * 1000 // 8000
    out = []
    for dev in ("wkr0", "wkr1"):
        loss = LOSS[form] if dev == "wkr0" else []
        out.append((dev, ["tc", "qdisc", "add", "dev", dev, "root", "handle", "1:", "netem", "delay", "%dms" % delay_ms, "limit", "100000", *loss]))
        out.append((dev, ["tc", "qdisc", "add", "dev", dev, "parent", "1:1", "handle", "10:", "tbf", "rate", "%dkbit" % rate,
                          "burst", "3028", "limit", str(limit)]))
    if form == "police":
        # The server's packets are policed as they enter the router, before the shaper toward the clients.
        out.append(("wkr1", ["tc", "qdisc", "add", "dev", "wkr1", "clsact"]))
        out.append(("wkr1", ["tc", "filter", "add", "dev", "wkr1", "ingress", "matchall", "action", "police", "rate", "%dkbit" % rate,
                             "burst", str(POLICE_BURST * sessions), "conform-exceed", "drop"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--form", choices=sorted(LOSS), required=True)
    ap.add_argument("--sessions", type=int, required=True)
    ap.add_argument("--delay-ms", type=int, default=40, help="one way, each direction")
    ap.add_argument("--queue-ms", type=int, default=100)
    args = ap.parse_args()
    # The last visit's pair goes with its router's namespace, which the kernel tears down after the process has gone.
    subprocess.run(["ip", "link", "del", "wkc"], stderr=subprocess.DEVNULL)
    router, server = (subprocess.Popen(["unshare", "-n", "sleep", "infinity"]) for _ in range(2))
    try:
        rns, sns = ns_of(router), ns_of(server)
        ip(None, "ip", "link", "add", "wkc", "type", "veth", "peer", "name", "wkr0", "netns", str(router.pid))
        ip(sns, "ip", "link", "add", "wks", "type", "veth", "peer", "name", "wkr1", "netns", str(router.pid))
        ip(rns, "ip", "link", "add", "br0", "type", "bridge")
        for dev in ("wkr0", "wkr1"):
            ip(rns, "ip", "link", "set", dev, "master", "br0", "up")
        for _, cmd in commands(args.form, args.sessions, args.delay_ms, args.queue_ms):
            ip(rns, *cmd)
        ip(rns, "ip", "link", "set", "br0", "up")
        for ns, dev, addr in ((None, "wkc", CLIENT), (sns, "wks", SERVER)):
            # One packet per skb leaves each endpoint, so netem drops packets, not GSO batches, and a port counts wire packets.
            ip(ns, "ip", "link", "set", dev, "gso_max_segs", "1")
            ip(ns, "ip", "addr", "add", addr + "/24", "dev", dev)
            ip(ns, "ip", "link", "set", dev, "up")
        ip(sns, "ip", "link", "set", "lo", "up")
        print("READY form %s sessions %d server_netns=%s router_netns=%s" % (args.form, args.sessions, sns, rns), flush=True)
        signal.signal(signal.SIGTERM, lambda *_: exit(0))
        while True:
            signal.pause()
    finally:
        subprocess.run(["ip", "link", "del", "wkc"], stderr=subprocess.DEVNULL)
        for p in (router, server):
            p.kill()


if __name__ == "__main__":
    main()
