import json
import tempfile
import unittest
from pathlib import Path

from visits import NATIVE, WEB, decision, proof, relay_opened, rows, sessions, udp

SERIES = 1000
LOG = (
    "\x1b[2m2026-12-26T15:00:01.000000Z\x1b[0m \x1b[32m INFO\x1b[0m series_server::transport::server: session opened "
    "peer=[::ffff:192.168.1.20]:40112 alpn=wt-pacs/1\n"
    "2026-12-26T15:00:02.000000Z  INFO series_server::transport::server: session opened peer=[::ffff:192.168.1.20]:40113 alpn=h3\n"
    "2026-12-26T15:00:03.000000Z  INFO series_server::transport::websocket: WebSocket session opened reader=192.168.1.20\n"
    "2026-12-26T15:00:04.000000Z  INFO series_server::transport::server: session path mtu=1200\n"
)
T = 1798297200.0  # 2026-12-26T15:00:00Z
NETDEV = "Inter-|   Receive\n face |bytes\n    lo: {lo} 0\n  wlan0: {wlan} 0\n  rmnet0: {radio} 0\n"


def visit(d: Path, start: float, end: float, wlan: int = 2000, radio: int = 0, listening=(47200, 41000),
          relay_log: str = "", reverse: str = "", host_relays: str = "", phone: str = "192.168.1.20",
          result: dict | None = None) -> Path:
    d.mkdir(parents=True, exist_ok=True)
    (d / "visit.json").write_text(json.dumps({"t0": T + start, "t1": T + end, "wifi": "wlan0", "result": result}))
    (d / "netdev-before.txt").write_text(NETDEV.format(lo=0, wlan=0, radio=0))
    (d / "netdev-after.txt").write_text(NETDEV.format(lo=9999, wlan=wlan, radio=radio))
    (d / "listening.json").write_text(json.dumps(list(listening)))
    (d / "relay.log").write_text(relay_log)
    (d / "wifi-address.txt").write_text(phone)
    for when in ("before", "after"):
        (d / f"reverse-{when}.txt").write_text(reverse)
        (d / f"host-relays-{when}.txt").write_text(host_relays)
    return d


OPENED = f"{T + 0.5:.3f} session 1 opened, opening ask none\n{T + 1.5:.3f} session 1 from the server: frame 0\n"
EXACT = {"page": {"n": 2, "received": 2, "exact": 2, "inexact": 0, "status": "first picture 120 ms"}}


class Sessions(unittest.TestCase):
    def test_reads_kind_peer_and_time_through_colour(self):
        """Each `session opened` line gives its ALPN or `ws`, the peer's host without IPv4 mapping, and its UTC time."""
        got = sessions(LOG)
        self.assertEqual([s["kind"] for s in got], [NATIVE, WEB, "ws"])
        self.assertEqual({s["peer"] for s in got}, {"192.168.1.20"})
        self.assertEqual(got[0]["at"], T + 1)

    def test_relay_opened_counts_quic_sessions_in_the_window(self):
        """A page session sent over the server's WebSocket is not a QUIC session; one outside the window not counted."""
        log = OPENED + f"{T + 0.6:.3f} session 2 opened, opening ask none\n{T + 0.7:.3f} session 2 over the server's WebSocket\n"
        self.assertEqual(relay_opened(log + f"{T + 99:.3f} session 3 opened, x\n", T, T + 10), 1)


class Udp(unittest.TestCase):
    def test_counts_the_processs_own_sockets_by_remote(self):
        """Only sockets in the process's fd list count; a remote of port 0 is not connected."""
        text = ("pid 1 uid 10216\nsocket:[11]\nsocket:[12]\n"
                "  1: 00000000:C421 00000000:0000 07 0:0 00:0 0 10216 0 11 2 0 25\n"
                "  2: 1002000A:E65D 0202000A:1151 01 0:0 00:0 0 10216 0 12 2 0 127\n"
                "  3: 1002000A:E65E 0202000A:1151 01 0:0 00:0 0 10216 0 13 2 0 127\n")
        self.assertEqual(udp(text), {"connected": 1, "unconnected": 1})


class Proof(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.all = sessions(LOG)
    def test_a_relay_visit_with_no_native_session_fails_line_1(self):
        """(a) whose window holds no session at the server fails line 1 by name, not only by line 4."""
        d = visit(self.dir / "e", 5, 6, relay_log=f"{T + 5.5:.3f} session 1 opened, opening ask none\n")
        self.assertIn(f"1: no {NATIVE} session at the server", proof("relay", d, self.all, SERIES, emulator=True))

    def test_the_relay_carrying_more_than_the_server_saw_voids_the_visit(self):
        """(a): two sessions carried by the app's relay against one native at the server is a relay elsewhere's count."""
        two = OPENED + f"{T + 0.8:.3f} session 2 opened, opening ask none\n"
        d = visit(self.dir / "c2", 0, 1.5, relay_log=two)
        self.assertEqual([f[:2] for f in proof("relay", d, self.all, SERIES, emulator=True)], ["4:"])

    def test_a_relay_visit_with_no_relay_listener_voids_the_visit(self):
        """(a) with only the shell's port listening has no relay in the app, though its log carried a session."""
        d = visit(self.dir / "l", 0, 1.5, listening=(47200,), relay_log=OPENED)
        self.assertEqual([f[:2] for f in proof("relay", d, self.all, SERIES, emulator=True)], ["4:"])

    def test_a_relay_visit_from_the_phone_over_wifi_is_counted(self):
        """(a) with one native session at the server, one carried by the app's relay, Wi-Fi bytes: nothing fails."""
        d = visit(self.dir / "a", 0, 1.5, relay_log=OPENED)
        self.assertEqual(proof("relay", d, self.all, SERIES, emulator=False), [])

    def test_the_relay_on_the_laptop_voids_the_visit(self):
        """The relay-on-host mutant: adb reverse, a relay process on the laptop, and the app's relay carrying none."""
        d = visit(self.dir / "m", 0, 1.5, reverse="UsbFfs tcp:47300 tcp:47300", host_relays="123 loopback-relay")
        failed = proof("relay", d, self.all, SERIES, emulator=True)
        self.assertTrue(any("adb reverse" in f for f in failed) and any("on the laptop" in f for f in failed), failed)
        self.assertTrue(any(f.startswith("4:") for f in failed), failed)

    def test_an_arm_on_another_network_voids_the_visit(self):
        """The other-network mutant: the series' bytes came over the radio, not Wi-Fi; on the emulator too."""
        d = visit(self.dir / "n", 0, 1.5, wlan=10, radio=2000, relay_log=OPENED)
        failed = proof("relay", d, self.all, SERIES, emulator=True)
        self.assertTrue(any("over Wi-Fi" in f for f in failed) and any("rmnet0" in f for f in failed), failed)

    def test_a_session_from_another_address_voids_a_phones_visit_only(self):
        """Line 2's peer test holds on a phone and is reported, not applied, on the emulator."""
        d = visit(self.dir / "p", 0, 1.5, relay_log=OPENED, phone="192.168.1.99")
        self.assertTrue(proof("relay", d, self.all, SERIES, emulator=False))
        self.assertEqual(proof("relay", d, self.all, SERIES, emulator=True), [])

    def test_the_own_arm_needs_webtransport_and_no_relay(self):
        """(b): an h3 session and no relay listener counts; a native session or the relay's port voids it."""
        own = visit(self.dir / "b", 1.5, 2.5, listening=(47200,), relay_log="s_glBindAttribLocation: bind attrib 0\n")
        self.assertEqual(proof("own", own, self.all, SERIES, emulator=False), [])
        relayed = visit(self.dir / "b2", 0, 2.5, listening=(47200,), relay_log=OPENED)
        failed = proof("own", relayed, self.all, SERIES, emulator=False)
        self.assertTrue(any(f.startswith("1: other") for f in failed) and any(f.startswith("4:") for f in failed), failed)
        listener = visit(self.dir / "b3", 1.5, 2.5, listening=(47200, 41000))
        self.assertTrue(any(f.startswith("4:") for f in proof("own", listener, self.all, SERIES, emulator=False)))

    def test_the_pages_websocket_fallback_voids_chrome(self):
        """A WebSocket session in the browser's visit is the page's fallback, not the arm."""
        d = visit(self.dir / "c", 1.5, 3.5)
        self.assertTrue(any("ws" in f for f in proof("chrome", d, self.all, SERIES, emulator=False)))

class Rows(unittest.TestCase):
    def setUp(self):
        self.out = Path(tempfile.mkdtemp())
        (self.out / "server.log").write_text(LOG)
        (self.out / "device-arms.txt").write_text("emulator=1\n")

    def row(self, d: Path, events: str = "") -> dict:
        (d / "samples.jsonl").write_text(json.dumps({"procs": [{"pid": 4242, "name": "app.relay", "pss_kb": 10, "ticks": 1}]}))
        (d / "events.txt").write_text(events)
        return next(rows(self.out, SERIES))

    def test_an_inexact_page_voids_a_proven_visit(self):
        """A visit the proof passes is void, not counted, when a frame the page took did not match."""
        inexact = {"page": {**EXACT["page"], "exact": 1, "inexact": 1}}
        r = self.row(visit(self.out / "1-relay", 0, 1.5, relay_log=OPENED, result=inexact))
        self.assertEqual((r["counted"], r["void"]), (False, ["not exact"]))

    def test_the_control_row_is_counted(self):
        """The same visit, exact, is counted: the two tests around it differ only in what they break."""
        r = self.row(visit(self.out / "1-relay", 0, 1.5, relay_log=OPENED, result=EXACT))
        self.assertEqual((r["counted"], r["void"], r["killed"]), (True, [], []))

    def test_a_killed_visit_is_never_void(self):
        """A visit the system killed is a kill, whatever the proof says of it: never moved into the voids."""
        d = visit(self.out / "1-relay", 0, 1.5, reverse="UsbFfs tcp:47300 tcp:47300", result=EXACT)
        r = self.row(d, events="I am_kill: [0,4242,app.relay,900,lmk]\n")
        self.assertEqual((r["counted"], r["void"], len(r["killed"])), (False, [], 1))


class Decision(unittest.TestCase):
    @staticmethod
    def ratios(floor, peak, cpu):
        return ({"relay/compose peak_kb": {"median": floor}},
                {"relay/chrome peak_kb": {"median": peak}, "relay/chrome cpu_ticks": {"median": cpu}})

    def test_the_table_in_its_order(self):
        """A kill refutes first; then Compose's 2.5 x; then Chrome's 1.5 x on memory or processor; else it stands."""
        killed = [{"arm": "relay", "killed": ["am_kill"]}]
        self.assertTrue(decision(killed, *self.ratios(1.0, 1.0, 1.0)).startswith("refutes: a kill"))
        self.assertTrue(decision([], *self.ratios(2.6, 1.0, 1.0)).startswith("refutes: 2.6"))
        self.assertTrue(decision([], *self.ratios(2.0, 1.0, 1.6)).startswith("refutes: 1.6"))
        self.assertEqual(decision([], *self.ratios(2.5, 1.5, 1.5)), "stands")


if __name__ == "__main__":
    unittest.main()
