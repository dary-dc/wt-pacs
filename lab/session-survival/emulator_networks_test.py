#!/usr/bin/env python3
import unittest

import emulator_networks as en

WIFI = ("  NetworkAgentInfo{network{101}  handle{433808132109}  ni{WIFI CONNECTED extra: } lp{{InterfaceName: wlan0 "
        "LinkAddresses: [ fe80::15:b2ff:fe00:0/64,10.0.2.16/24 ] DnsAddresses: [ /10.0.2.3 ]}} "
        "nc{[ Transports: WIFI Capabilities: NOT_METERED&INTERNET]}}")
CELL = ("  NetworkAgentInfo{network{100}  handle{429513165213}  ni{MOBILE[LTE] CONNECTED extra: } lp{{InterfaceName: "
        "eth0 LinkAddresses: [ 10.0.2.15/24,fec0::1/64 ] DnsAddresses: [ /10.0.2.3 ]}} "
        "nc{[ Transports: CELLULAR Capabilities: INTERNET]}}")


class Parse(unittest.TestCase):
    def test_two_networks_their_transports_and_the_default(self):
        """Each network once (a later section repeating it is skipped), its IPv4 masked, the default by its id, and the
        distinct addresses counted before masking hides them."""
        state = en.parse("Active default network: 101\nCurrent Networks:\n" + WIFI + "\n" + CELL + "\n" + WIFI + "\n")
        self.assertEqual(state["default"], 101)
        self.assertEqual(state["distinct_ipv4"], 2)
        self.assertEqual([(n["net"], n["transports"], n["interface"], n["ipv4"]) for n in state["networks"]],
                         [(101, ["WIFI"], "wlan0", ["10.0.2.x"]), (100, ["CELLULAR"], "eth0", ["10.0.2.x"])])
        self.assertEqual(en.default_transport(state), "WIFI")

    def test_no_default(self):
        """With no default line the default is none, not the first network."""
        self.assertIsNone(en.default_transport(en.parse(CELL)))


if __name__ == "__main__":
    unittest.main()
