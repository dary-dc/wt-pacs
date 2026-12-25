#!/usr/bin/env python3
import struct
import unittest

import wire


def pcap(*ips):
    out = struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, wire.LINKTYPE_ETHERNET)
    for ip in ips:
        frame = b"\0" * 12 + b"\x08\x00" + ip
        out += struct.pack("<IIII", 0, 0, len(frame), len(frame)) + frame
    return out


def udp(sport, dport, first):
    l4 = struct.pack(">HHHH", sport, dport, 9, 0) + bytes([first])
    return bytes([0x45]) + b"\0" * 8 + bytes([17]) + b"\0" * 10 + l4


def tcp(sport, dport, flags):
    l4 = struct.pack(">HHIIBB", sport, dport, 0, 0, 0x50, flags) + b"\0" * 6
    return bytes([0x45]) + b"\0" * 8 + bytes([6]) + b"\0" * 10 + l4


class Wire(unittest.TestCase):
    def test_a_connection_that_changed_port_after_one_initial_reads_moved(self):
        got = wire.read(pcap(udp(5000, 4434, 0xC0), udp(5000, 4434, 0x40), udp(6000, 4434, 0x40)), [4434], [])
        self.assertEqual(got["udp"]["4434"], {"ports": [5000, 6000], "initial_ports": [5000]})
        self.assertEqual(wire.quic_path(got["udp"]["4434"]), "moved")

    def test_initials_from_two_ports_read_redialled_and_short_headers_are_not_initials(self):
        got = wire.read(pcap(udp(5000, 4434, 0xC0), udp(6000, 4434, 0xC0), udp(7000, 4434, 0x40)), [4434], [])
        self.assertEqual(got["udp"]["4434"]["initial_ports"], [5000, 6000])
        self.assertEqual(wire.quic_path(got["udp"]["4434"]), "redialled")

    def test_a_handshake_packet_is_not_an_initial(self):
        got = wire.read(pcap(udp(5000, 4434, 0xC0), udp(6000, 4434, 0xE0)), [4434], [])
        self.assertEqual(wire.quic_path(got["udp"]["4434"]), "moved")

    def test_a_connection_that_kept_its_port_reads_one(self):
        got = wire.read(pcap(udp(5000, 4434, 0xC0), udp(5000, 4434, 0x40)), [4434], [])
        self.assertEqual(wire.quic_path(got["udp"]["4434"]), "one")

    def test_only_a_bare_syn_counts_a_tcp_connection(self):
        got = wire.read(pcap(tcp(5000, 8443, 0x02), tcp(5000, 8443, 0x10), tcp(6000, 8443, 0x12), tcp(7000, 8443, 0x02)), [], [8443])
        self.assertEqual(got["tcp"]["8443"]["syn_ports"], [5000, 7000])


if __name__ == "__main__":
    unittest.main()
