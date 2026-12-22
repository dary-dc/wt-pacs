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

    def test_a_drop_is_void_unless_the_last_reading_before_it_has_wifi_default_and_no_cellular(self):
        """The drop's page time less the offset is the readings' clock; only the last reading before it counts, and a
        round with no reading before its drop is void."""
        def at(drop_at, readings):
            r = {"round": 0, "began": 0, "ended": 100, "switches": [{"to": "mobile", "at": drop_at}, {"to": "wifi", "at": 90}]}
            return en.per_round([r], readings, offset=5)[0]
        down = {"unix_ms": 10, "default": "WIFI", "cellular": None}
        up = {"unix_ms": 20, "default": "WIFI", "cellular": 102}
        self.assertFalse(at(20, [down, up])["drop_void"])
        self.assertTrue(at(26, [down, up])["drop_void"])
        self.assertEqual(at(26, [down, up])["at_drop"]["unix_ms"], 20)
        self.assertTrue(at(30, [{"unix_ms": 10, "default": "CELLULAR", "cellular": None}])["drop_void"])
        self.assertFalse(at(20, [{"unix_ms": 5, "default": "CELLULAR", "cellular": None}, down])["drop_void"])
        self.assertTrue(at(14, [down])["drop_void"])
        self.assertNotIn("drop_void", en.per_round([{"round": 0, "began": 0, "ended": 1}], [down])[0])


class Holders(unittest.TestCase):
    def test_a_request_for_cellular_held_or_logged_names_its_package_and_nothing_else_does(self):
        """A REQUEST for CELLULAR alone, current or in the request log, names its package; a LISTEN, the system's
        BACKGROUND_REQUEST and a request for several transports do not."""
        caps = "Capabilities: INTERNET&NOT_RESTRICTED Uid: 10147 RequestorUid: 10147"
        dump = "\n".join([
            f"      NetworkRequest [ REQUEST id=235, [ Transports: CELLULAR {caps} RequestorPkg: com.example.search Und",
            f"  2026-12-22T15:26:21 - RELEASE uid/pid:10148/1 activeRequest: 234 callbackRequest: 234 [NetworkRequest "
            f"[ REQUEST id=234, [ Transports: CELLULAR {caps} RequestorPkg: com.example.mail UnderlyingNetworks: Null] ]]",
            f"      NetworkRequest [ LISTEN id=12, [ Transports: CELLULAR {caps} RequestorPkg: android Und",
            f"      NetworkRequest [ BACKGROUND_REQUEST id=2, [ Transports: CELLULAR {caps} RequestorPkg: android Und",
            f"      NetworkRequest [ REQUEST id=9, [ Transports: CELLULAR|WIFI {caps} RequestorPkg: com.example.both Und",
            f"      NetworkRequest [ REQUEST id=236, [ Transports: CELLULAR {caps} RequestorPkg: com.example.search Und",
        ])
        self.assertEqual(en.cellular_holders(dump), ["com.example.mail", "com.example.search"])


UDP = """  sl  local_address rem_address   st tx_queue rx_queue tr tm->when retrnsmt   uid  timeout inode ref pointer drops
 1: 1002000A:D3A1 0202000A:1151 01 00000000:00000000 00:00000000 00000000 10123        0 4242 2 0 0
 2: 0F02000A:9C40 0202000A:1151 01 00000000:00000000 00:00000000 00000000 10123        0 4243 2 0 0
 3: 0F02000A:9C41 0202000A:0050 01 00000000:00000000 00:00000000 00000000 10123        0 4244 2 0 0
  sl  local_address                         remote_address                        st
 4: 0000000000000000FFFF00001002000A:A000 0000000000000000FFFF00000202000A:1151 01 0 0
 5: 00000000000000000000000000000000:A001 0000000000000000FFFF00000202000A:1151 01 0 0
"""


class Sockets(unittest.TestCase):
    def test_sockets_to_the_port_by_local_address_ipv4_and_mapped(self):
        """Only sockets whose remote port is the server's are kept; the local address reads the same from udp and from
        udp6's IPv4-mapped form, byte order reversed."""
        self.assertEqual(en.udp_sockets(UDP, 4433),
                         [("10.0.2.16", 54177), ("10.0.2.15", 40000), ("10.0.2.16", 40960), ("0.0.0.0", 40961)])

    def test_each_socket_named_by_the_network_that_holds_its_address(self):
        """A socket is on the network whose address it holds; an unbound one is said so, and an address no network
        holds is other, not guessed."""
        got = en.socket_reading(en.agents(WIFI + "\n" + CELL), [("10.0.2.16", 1), ("10.0.2.15", 2), ("0.0.0.0", 3),
                                                              ("10.0.2.99", 4)], 7)
        self.assertEqual(got, {"unix_ms": 7, "sockets": [
            {"port": 1, "network": "WIFI", "net": 101}, {"port": 2, "network": "CELLULAR", "net": 100},
            {"port": 3, "network": "unbound", "net": None}, {"port": 4, "network": "other", "net": None}]})


def ev(kind, at, **f):
    return {"kind": kind, "at": at, **f}


ROW = {"round": 3, "arm": "built&change=recycle", "switches": [{"to": "mobile", "at": 100}, {"to": "wifi", "at": 200}],
       "result": {"events": [
           ev("dial", 10, dial=1), ev("dial-ready", 11, dial=1),
           ev("closed", 105, dial=1, error="WebTransportError"), ev("change", 105), ev("dial", 106, dial=2),
           ev("dial-ready", 107, dial=2),
           ev("change", 210), ev("online", 211), ev("dial", 212, dial=3), ev("dial-ready", 214, dial=3),
           ev("closed", 215, dial=2, code=0)]}}
SOCKS = [{"unix_ms": 205, "sockets": [{"port": 7, "network": "CELLULAR"}]},
         {"unix_ms": 213, "sockets": [{"port": 7, "network": "CELLULAR"}, {"port": 9, "network": "WIFI"}]},
         {"unix_ms": 216, "sockets": [{"port": 7, "network": "CELLULAR"}]},
         {"unix_ms": 220, "sockets": [{"port": 9, "network": "WIFI"}]}]


class Order(unittest.TestCase):
    def test_events_after_each_switch_by_the_order_they_came(self):
        """A `closed` that came before the `change` at the same instant is first: order is the worker's, not the
        clock's; each switch reads only its own events and the session open at it."""
        off, back = en.switch_order(ROW, [], 0)
        self.assertEqual((off["open_dial"], off["closed"], off["change"], off["closed_by"]), (1, 2, 3, "error"))
        self.assertEqual((back["open_dial"], back["change"], back["online"], back["closed"], back["closed_by"]),
                         (2, 6, 7, 10, "code"))
        self.assertIsNone(off["online"])
        self.assertFalse(off["ready_before_closed"])
        self.assertTrue(back["ready_before_closed"])

    def test_the_new_dials_socket_against_the_one_before_it_on_the_readings_clock(self):
        """The reading before the dial gives the old socket's network; the first after the dial's ready with a new port
        gives the new one's, skipping a reading with no new port; page times move by the offset first."""
        back = en.switch_order(ROW, SOCKS, 0)[1]
        self.assertEqual((back["before"], back["after"]), (["CELLULAR"], ["WIFI"]))
        self.assertIsNone(en.switch_order(ROW, SOCKS, 10)[1]["before"])  # the dial at 202 on the readings' clock
        self.assertIsNone(en.switch_order(ROW, SOCKS[:3], 0)[1]["after"])

    def test_the_open_session_is_the_newest_not_yet_closed(self):
        """A later dial already closed at the switch is not the session open at it."""
        row = {**ROW, "switches": ROW["switches"][:1], "result": {"events": [
            ev("dial", 10, dial=1), ev("dial-ready", 11, dial=1), ev("dial", 50, dial=2),
            ev("closed", 60, dial=2, error="WebTransportError"), ev("closed", 105, dial=1, error="WebTransportError")]}}
        self.assertEqual(en.switch_order(row, [], 0)[0]["open_dial"], 1)

    def test_a_round_with_no_result_has_its_switches_and_nothing_else(self):
        """A round the page never finished still yields a line a switch, every event none."""
        lines = en.switch_order({**ROW, "result": None}, SOCKS, 0)
        self.assertEqual([(l["to"], l["change"], l["closed"], l["dial"]) for l in lines],
                         [("mobile", None, None, None), ("wifi", None, None, None)])

    def test_the_old_socket_is_read_from_the_last_reading_before_the_dial(self):
        """An earlier reading on another network does not stand for the old socket at the dial."""
        socks = [{"unix_ms": 150, "sockets": [{"port": 5, "network": "WIFI"}]}] + SOCKS
        self.assertEqual(en.switch_order(ROW, socks, 0)[1]["before"], ["CELLULAR"])
        self.assertEqual(en.switch_order(ROW, socks, 0)[1]["after"], ["WIFI"])

    def test_a_new_session_ready_while_the_old_never_closed_was_ready_before_it(self):
        """The old session still open when the round's events end: the new one was ready first."""
        events = [e for e in ROW["result"]["events"] if not (e["kind"] == "closed" and e["dial"] == 2)]
        back = en.switch_order({**ROW, "result": {"events": events}}, [], 0)[1]
        self.assertIsNone(back["closed"])
        self.assertTrue(back["ready_before_closed"])

    def test_the_offset_is_the_emulators_clock_less_the_hosts(self):
        """`clocks.txt` as the cell writes it."""
        self.assertEqual(en.offset_ms("clocks: emulator 1000 host 1271\n"), -271)


class Dials(unittest.TestCase):
    def test_each_dial_after_a_switch_with_the_type_the_latest_change_named(self):
        """Every dial a switch brought, in the worker's order, carries the type of the latest `change` since the switch
        (none before any), how many came before it, and its own sockets, the second dial's read apart from the first."""
        row = {"round": 1, "arm": "built&change=recycle", "switches": [{"to": "wifi", "at": 200}], "result": {"events": [
            ev("dial", 10, dial=2), ev("dial-ready", 11, dial=2), ev("dial", 201, dial=3), ev("dial-ready", 202, dial=3),
            ev("change", 210, link={"type": "cellular"}), ev("dial", 211, dial=4), ev("dial-ready", 212, dial=4),
            ev("change", 220, link={"type": "cellular"}), ev("change", 221, link={"type": "wifi"}),
            ev("dial", 222, dial=5), ev("dial-ready", 223, dial=5), ev("dial", 230, dial=6)]}}
        socks = [{"unix_ms": 205, "sockets": [{"port": 7, "network": "CELLULAR"}]},
                 {"unix_ms": 215, "sockets": [{"port": 7, "network": "CELLULAR"}, {"port": 8, "network": "CELLULAR"}]},
                 {"unix_ms": 225, "sockets": [{"port": 7, "network": "CELLULAR"}, {"port": 8, "network": "CELLULAR"},
                                              {"port": 9, "network": "WIFI"}]}]
        lines = en.switch_dials(row, socks, 0)
        self.assertEqual([(l["dial"], l["on_change_naming"], l["changes_before"], l["after_switch_ms"], l["ready"])
                          for l in lines],
                         [(3, None, 0, 1, True), (4, "cellular", 1, 11, True), (5, "wifi", 3, 22, True),
                          (6, "wifi", 3, 30, False)])
        self.assertEqual([(l["before"], l["after"]) for l in lines],
                         [(None, None), (["CELLULAR"], ["CELLULAR"]), (["CELLULAR", "CELLULAR"], ["WIFI"]), (None, None)])
        self.assertEqual(en.switch_dials(row, socks, 5)[1]["after_switch_ms"], 6)


if __name__ == "__main__":
    unittest.main()
