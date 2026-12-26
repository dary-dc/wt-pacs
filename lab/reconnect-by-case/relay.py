#!/usr/bin/env python3
"""A NAT's port change, stood in for: datagrams from each client relayed to the server from a socket of the relay's
own, and every such socket replaced by one on a new port when a datagram reaches the control port. Each rebind is a
JSON line with its host time. docs/native/evidence/reconnect-after-a-loss.md §8. Standard library only.

  relay.py --listen PORT --server PORT [--control 4499]
"""
import argparse
import json
import selectors
import socket
import sys
import time


def upstream(server):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("127.0.0.1", server))
    s.setblocking(False)
    return s


def serve(listen, server, control, out=sys.stdout):
    sel = selectors.DefaultSelector()
    front = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    front.bind(("127.0.0.1", listen))
    ctl = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    ctl.bind(("127.0.0.1", control))
    sel.register(front, selectors.EVENT_READ, "front")
    sel.register(ctl, selectors.EVENT_READ, "control")
    ups = {}
    while True:
        for key, _ in sel.select():
            if key.data == "front":
                data, client = front.recvfrom(65535)
                if client not in ups:
                    ups[client] = upstream(server)
                    sel.register(ups[client], selectors.EVENT_READ, client)
                try:
                    ups[client].send(data)
                except OSError:
                    pass
            elif key.data == "control":
                ctl.recvfrom(64)
                ports = []
                for client, old in list(ups.items()):
                    sel.unregister(old)
                    old.close()
                    ups[client] = upstream(server)
                    sel.register(ups[client], selectors.EVENT_READ, client)
                    ports.append(ups[client].getsockname()[1])
                out.write(json.dumps({"rebind_unix_ms": time.time() * 1000, "clients": len(ups), "ports": ports}) + "\n")
                out.flush()
            else:
                try:
                    front.sendto(key.fileobj.recv(65535), key.data)
                except OSError:
                    pass


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--listen", type=int, required=True)
    ap.add_argument("--server", type=int, required=True)
    ap.add_argument("--control", type=int, default=4499)
    a = ap.parse_args(argv)
    serve(a.listen, a.server, a.control)


if __name__ == "__main__":
    main()
