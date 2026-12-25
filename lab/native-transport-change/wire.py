#!/usr/bin/env python3
"""A visit's packets on the runner's loopback, read apart from the client: per server port, the client ports that
carried QUIC packets and those that sent an Initial, and the ports of TCP SYNs. docs/transport/evidence/native-transport-arms.md
§12.4. Standard library only.

  wire.py PCAP [--udp 4433,4434] [--tcp 4433,8443]   one JSON line
"""
import argparse
import json
import struct

LINKTYPE_ETHERNET = 1
LINKTYPE_LINUX_SLL = 113


def packets(data):
    magic, = struct.unpack("<I", data[:4])
    order = "<" if magic in (0xA1B2C3D4, 0xA1B23C4D) else ">"
    link, = struct.unpack(order + "I", data[20:24])
    at = 24
    while at + 16 <= len(data):
        _, _, caplen, _ = struct.unpack(order + "IIII", data[at:at + 16])
        frame = data[at + 16:at + 16 + caplen]
        at += 16 + caplen
        head = {LINKTYPE_ETHERNET: 14, LINKTYPE_LINUX_SLL: 16}[link]
        if frame[head - 2:head] == b"\x08\x00":
            yield frame[head:]


def read(data, udp, tcp):
    out = {"udp": {str(p): {"ports": set(), "initial_ports": set()} for p in udp},
           "tcp": {str(p): {"syn_ports": set()} for p in tcp}}
    for ip in packets(data):
        proto, ihl = ip[9], (ip[0] & 0x0F) * 4
        l4 = ip[ihl:]
        sport, dport = struct.unpack(">HH", l4[:4])
        if proto == 17 and dport in udp and len(l4) > 8:
            cell = out["udp"][str(dport)]
            cell["ports"].add(sport)
            first = l4[8]
            if first & 0x80 and (first & 0x30) >> 4 == 0:
                cell["initial_ports"].add(sport)
        elif proto == 6 and dport in tcp:
            flags = l4[13]
            if flags & 0x02 and not flags & 0x10:
                out["tcp"][str(dport)]["syn_ports"].add(sport)
    return {kind: {port: {k: sorted(v) for k, v in cell.items()} for port, cell in cells.items()} for kind, cells in out.items()}


def quic_path(cell):
    """`moved`: one port handshook and more carried; `redialled`: two or more handshook; `one`, `none` else."""
    if len(cell["initial_ports"]) >= 2:
        return "redialled"
    if len(cell["initial_ports"]) == 1:
        return "moved" if len(cell["ports"]) > 1 else "one"
    return "none"


def ports(text):
    return [int(p) for p in text.split(",") if p]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("pcap")
    p.add_argument("--udp", type=ports, default=[4433, 4434])
    p.add_argument("--tcp", type=ports, default=[4433, 8443])
    a = p.parse_args()
    with open(a.pcap, "rb") as f:
        print(json.dumps(read(f.read(), a.udp, a.tcp)))


if __name__ == "__main__":
    main()
