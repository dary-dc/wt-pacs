import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handover  # noqa: E402


def round_row(resumed=(), network="wifi", frames=None):
    frames = frames if frames is not None else [
        {"i": 0, "askedAt": 1000, "at": 1100},
        {"i": 1, "askedAt": 1500, "at": 1600},
        {"i": 3, "askedAt": 2000, "at": 10_000},
        {"i": 2, "askedAt": 2500, "at": 9000},
    ]
    return {
        "began": 0, "ended": 20_000, "network": network,
        "switches": [{"to": "mobile", "at": 3600}, {"to": "wifi", "at": 6000}],
        "result": {"frames": frames, "failures": [], "resumedAt": list(resumed)},
    }


def path(session, remote, unix_ms):
    return {"session_id": session, "remote": remote, "unix_ms": unix_ms}


class Verdict(unittest.TestCase):
    def test_a_session_whose_address_changes_without_a_redial_moved(self):
        """A migration is the server seeing one session at two addresses while the page never re-dialled."""
        v = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "100.64.1.9:6000", 5000)])
        self.assertEqual(v["outcome"], "moved")
        self.assertEqual(v["moved_sessions"], [7])

    def test_a_redial_is_a_death_even_if_the_old_session_moved_first(self):
        """The reader's experience decides: a re-dial means the session the page had was lost."""
        rows = [path(7, "10.0.0.2:5000", 100), path(7, "100.64.1.9:6000", 5000), path(8, "100.64.1.9:6001", 9000)]
        v = handover.verdict(round_row(resumed=[7000]), rows)
        self.assertEqual((v["outcome"], v["redials"], v["sessions"]), ("died", 1, 2))

    def test_one_address_and_no_redial_means_the_switch_never_reached_the_session(self):
        """`kept` flags a round where the phone did not leave the network the session was on."""
        v = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "10.0.0.2:5000", 5000)])
        self.assertEqual(v["outcome"], "kept")

    def test_rows_outside_the_round_are_not_its_sessions(self):
        """Path rows join a round by wall clock only; a neighbour round's move does not count."""
        v = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "100.64.1.9:6000", 25_000)])
        self.assertEqual(v["outcome"], "kept")

    def test_a_session_opened_in_an_earlier_round_is_not_this_rounds(self):
        """A dead session's server half lingers until its idle timeout; its rows must not make a later round `moved`."""
        rows = [path(6, "10.0.0.2:4000", -5000), path(6, "100.64.1.9:7000", 5000), path(7, "10.0.0.2:5000", 100)]
        v = handover.verdict(round_row(), rows)
        self.assertEqual((v["outcome"], v["sessions"]), ("kept", 1))

    def test_a_round_that_started_off_wifi_is_void(self):
        """The cell is Wi-Fi to mobile data; a round that began on mobile data measures nothing."""
        self.assertEqual(handover.verdict(round_row(network="cellular"), [])["outcome"], "void")

    def test_the_wait_at_the_switch_against_the_wait_before(self):
        """The reader's wait is the longest ask from just before the switch on (one in flight at it counts), beside the
        median before it."""
        v = handover.verdict(round_row(), [])
        self.assertEqual((v["wait_before_ms"], v["longest_wait_ms"]), (100, 8000))


if __name__ == "__main__":
    unittest.main()
