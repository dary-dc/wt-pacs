#!/usr/bin/env python3
"""A browser's UDP 443 datagram, sent through deploy/host-setup.sh's saved nat rule, reaches a socket bound on 4433, and
the answer leaves from 443. Run as root in a fresh network namespace (`unshare -n python3 redirect.py RULES ADDR`):
RULES is an iptables-restore file, ADDR the address the tun device takes and the server binds (0.0.0.0 binds every one).
"""
import fcntl
import os
import select
import socket
import struct
import subprocess
import sys

TUNSETIFF, IFF_TUN, IFF_NO_PI = 0x400454CA, 0x0001, 0x1000
SIOCSIFADDR, SIOCSIFNETMASK, SIOCSIFFLAGS, IFF_UP = 0x8916, 0x891C, 0x8914, 0x1
DEVICE, LOCAL, PEER = b"tun0", "10.9.0.2", "10.9.0.1"


def checksum(data):
    data += b"\0" * (len(data) % 2)
    total = sum(struct.unpack(f"!{len(data) // 2}H", data))
    total = (total >> 16) + (total & 0xFFFF)
    return ~(total + (total >> 16)) & 0xFFFF


def udp_packet(src, dst, sport, dport, payload):
    length = 8 + len(payload)
    pseudo = socket.inet_aton(src) + socket.inet_aton(dst) + struct.pack("!BBH", 0, 17, length)
    udp = struct.pack("!HHHH", sport, dport, length, 0) + payload
    udp = udp[:6] + struct.pack("!H", checksum(pseudo + udp)) + udp[8:]
    ip = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + length, 1, 0, 64, 17, 0, socket.inet_aton(src), socket.inet_aton(dst))
    ip = ip[:10] + struct.pack("!H", checksum(ip)) + ip[12:]
    return ip + udp


def address_ioctl(sock, request, address):
    sockaddr = struct.pack("=H", socket.AF_INET) + struct.pack("!H4s8x", 0, socket.inet_aton(address))
    fcntl.ioctl(sock, request, struct.pack("16s", DEVICE) + sockaddr)


def main(rules, bind):
    tun = os.open("/dev/net/tun", os.O_RDWR)
    fcntl.ioctl(tun, TUNSETIFF, struct.pack("16sH", DEVICE, IFF_TUN | IFF_NO_PI))
    control = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    address_ioctl(control, SIOCSIFADDR, LOCAL)
    address_ioctl(control, SIOCSIFNETMASK, "255.255.255.0")
    fcntl.ioctl(control, SIOCSIFFLAGS, struct.pack("16sH", DEVICE, IFF_UP))
    subprocess.run(["iptables-restore", rules], check=True)
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind((bind, 4433))
    os.write(tun, udp_packet(PEER, LOCAL, 50000, 443, b"initial"))
    readable, _, _ = select.select([server], [], [], 2)
    if not readable:
        print("no datagram reached 4433")
        return 1
    payload, sender = server.recvfrom(2048)
    server.sendto(b"answer", sender)
    while True:
        readable, _, _ = select.select([tun], [], [], 2)
        if not readable:
            print("no answer left the device")
            return 1
        packet = os.read(tun, 2048)
        if packet[9] == 17:
            break
    sport, dport = struct.unpack("!HH", packet[20:24])
    print(f"reached {bind}:4433 with {payload!r} from {sender[0]}:{sender[1]}; "
          f"answer from {socket.inet_ntoa(packet[12:16])}:{sport} to port {dport}")
    return 0 if (payload, sport, dport) == (b"initial", 443, 50000) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
