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


class Rounds(unittest.TestCase):
    def test_a_reading_of_each_network_and_the_setting(self):
        """A reading names the default's transport and each network's id by its transport, the setting as read."""
        state = en.parse("Active default network: 100\n" + WIFI + "\n" + CELL + "\n")
        self.assertEqual(en.reading(state, "null", 5),
                         {"unix_ms": 5, "default": "CELLULAR", "cellular": 100, "wifi": 101,
                          "mobile_data_always_on": "null"})
        self.assertIsNone(en.reading(en.parse(WIFI), "1", 5)["cellular"])

    def test_each_round_its_last_reading_before_first_after_and_cellular_inside(self):
        """A round takes the last reading before it began, the first after it ended, and every cellular id seen between,
        a vanished network as none, listed last."""
        readings = [{"unix_ms": t, "cellular": c} for t, c in
                    ((5, 100), (9, 100), (15, 100), (20, None), (25, 102), (35, 102), (40, 102))]
        got = en.per_round([{"round": 0, "began": 10, "ended": 30}], readings)
        self.assertEqual(got[0]["before"]["unix_ms"], 9)
        self.assertEqual(got[0]["after"]["unix_ms"], 35)
        self.assertEqual(got[0]["cellular_inside"], [100, 102, None])

    def test_a_round_with_no_reading_after_it(self):
        """The last round, read by no later reading, says none rather than borrowing one from before."""
        got = en.per_round([{"round": 9, "began": 10, "ended": 30}], [{"unix_ms": 5, "cellular": 100}])
        self.assertIsNone(got[0]["after"])


if __name__ == "__main__":
    unittest.main()
