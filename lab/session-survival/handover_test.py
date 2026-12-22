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
        v = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "100.64.1.9:6000", 3800)])
        self.assertEqual(v["outcomes"], ["moved", "kept"])
        self.assertEqual(v["switches"][0]["moved_sessions"], [7])

    def test_a_redial_is_a_death_even_if_the_old_session_moved_first(self):
        """The reader's experience decides: a re-dial after a switch means the session the page had was lost at it."""
        rows = [path(7, "10.0.0.2:5000", 100), path(7, "100.64.1.9:6000", 4000), path(8, "100.64.1.9:6001", 5000)]
        v = handover.verdict(round_row(resumed=[4500]), rows)
        self.assertEqual((v["outcomes"][0], v["switches"][0]["redials"], v["sessions"]), ("died", 1, 2))

    def test_one_address_and_no_redial_means_the_switch_never_reached_the_session(self):
        """`kept` flags a round where the phone did not leave the network the session was on."""
        v = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "10.0.0.2:5000", 5000)])
        self.assertEqual(v["outcomes"], ["kept", "kept"])

    def test_rows_outside_the_round_are_not_its_sessions(self):
        """Path rows join a round by wall clock only; a neighbour round's move does not count."""
        v = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "100.64.1.9:6000", 25_000)])
        self.assertEqual(v["outcomes"], ["kept", "kept"])

    def test_a_session_opened_in_an_earlier_round_is_not_this_rounds(self):
        """A dead session's server half lingers until its idle timeout; its rows must not make a later round `moved`."""
        rows = [path(6, "10.0.0.2:4000", -5000), path(6, "100.64.1.9:7000", 5000), path(7, "10.0.0.2:5000", 100)]
        v = handover.verdict(round_row(), rows)
        self.assertEqual((v["outcomes"], v["sessions"]), (["kept", "kept"], 1))

    def test_a_round_that_started_off_wifi_is_void(self):
        """The cell is Wi-Fi to mobile data; a round that began on mobile data measures nothing."""
        self.assertEqual(handover.verdict(round_row(network="cellular"), [])["outcomes"], ["void"])

    def test_the_wait_at_the_switch_against_the_wait_before(self):
        """The reader's wait is the longest ask from just before the switch on (one in flight at it counts), beside the
        median before it: three asks of 100, 100 and 400 ms give 100, where a mean would give 200."""
        frames = [
            {"i": 0, "askedAt": 500, "at": 600},
            {"i": 1, "askedAt": 1000, "at": 1100},
            {"i": 2, "askedAt": 1200, "at": 1600},
            {"i": 3, "askedAt": 2000, "at": 10_000},
        ]
        v = handover.verdict(round_row(frames=frames), [])
        self.assertEqual((v["wait_before_ms"], v["switches"][0]["longest_wait_ms"]), (100, 8000))

    def test_a_move_off_wifi_then_a_death_on_the_return_reads_moved_then_died(self):
        """Each switch has its own outcome: a session that moves at Wi-Fi to mobile data and dies on the way back must
        not print the theory's `died` for the round."""
        rows = [path(7, "10.0.0.2:5000", 100), path(7, "100.64.1.9:6000", 3800), path(8, "10.0.0.2:5001", 9000)]
        v = handover.verdict(round_row(resumed=[7000]), rows)
        self.assertEqual(v["outcomes"], ["moved", "died"])
        self.assertEqual([(s["to"], s["moved_sessions"], s["redials"]) for s in v["switches"]],
                         [("mobile", [7], 0), ("wifi", [], 1)])

    def test_each_switch_waits_from_just_before_it_to_just_before_the_next(self):
        """The wait at the return is not the wait at the first switch: each switch takes the asks from 2 s before it
        to 2 s before the next."""
        frames = [
            {"i": 0, "askedAt": 1000, "at": 1100},
            {"i": 1, "askedAt": 2000, "at": 2300},
            {"i": 2, "askedAt": 4500, "at": 6000},
            {"i": 3, "askedAt": 7000, "at": 9000},
        ]
        v = handover.verdict(round_row(frames=frames), [])
        self.assertEqual([s["longest_wait_ms"] for s in v["switches"]], [300, 2000])

    def test_a_move_at_the_return_is_the_returns_alone(self):
        """A session that kept its address on mobile data and moved back on Wi-Fi moved at the second switch only."""
        v = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "10.0.0.2:5000", 4000),
                                           path(7, "10.0.0.3:5000", 7000)])
        self.assertEqual(v["outcomes"], ["kept", "moved"])

    def test_a_move_before_the_first_switch_belongs_to_no_switch(self):
        """An address change long before the phone leaves Wi-Fi is not the switch's doing."""
        v = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "10.0.0.3:5000", 500)])
        self.assertEqual(v["outcomes"], ["kept", "kept"])


    def test_a_fast_move_with_the_phones_clock_ahead_is_the_switchs(self):
        """The switch is stamped on the phone's clock and the move on the host's: with the phone 500 ms ahead, a move
        sampled 300 ms after the switch reads 3 400 on the host against a switch at 3 600, and is still `moved`."""
        v = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "100.64.1.9:6000", 3400)])
        self.assertEqual((v["outcomes"], v["switches"][0]["moved_sessions"]), (["moved", "kept"], [7]))

    def test_a_move_no_switch_claims_is_printed_not_dropped(self):
        """A change outside every switch's span is shown with its time and session, so a mis-joined clock is visible."""
        v = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "10.0.0.3:5000", 500)])
        self.assertEqual(v["unclaimed_moves"], [[500, 7]])

    def test_a_redial_before_the_first_switch_belongs_to_no_switch(self):
        """A re-dial while the phone is still on Wi-Fi is not the switch's doing: both are on the phone's clock, so no
        slack, even 600 ms before it."""
        v = handover.verdict(round_row(resumed=[3000]), [path(7, "10.0.0.2:5000", 100)])
        self.assertEqual((v["outcomes"], [s["redials"] for s in v["switches"]]), (["kept", "kept"], [0, 0]))

    def test_a_return_to_the_first_address_is_a_move_at_each_switch(self):
        """Off Wi-Fi and back to the same address is two moves, not one session seen at one address."""
        rows = [path(7, "10.0.0.2:5000", 100), path(7, "100.64.1.9:6000", 3800), path(7, "10.0.0.2:5000", 7000)]
        v = handover.verdict(round_row(), rows)
        self.assertEqual(v["outcomes"], ["moved", "moved"])

    def test_path_rows_out_of_time_order_read_as_in_order(self):
        """The server's rows are read in time order whatever order the file holds them in."""
        rows = [path(7, "10.0.0.2:5000", 100), path(7, "10.0.0.2:5000", 3000), path(7, "10.0.0.3:5000", 7000)]
        self.assertEqual(handover.verdict(round_row(), rows[::-1])["outcomes"], ["kept", "moved"])


    def test_a_moves_span_is_the_switchs_shifted_back_by_the_clock_slack(self):
        """With 2 s of slack, a move at host time 1 600 is the first switch's (stamped 3 600) and claimed, and one at
        4 000 is the return's (stamped 6 000)."""
        first = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "10.0.0.3:5000", 1600)])
        self.assertEqual((first["outcomes"], first["unclaimed_moves"]), (["moved", "kept"], []))
        back = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "10.0.0.3:5000", 4000)])
        self.assertEqual(back["outcomes"], ["kept", "moved"])


def with_h3(row, error=None, ended_at=8000, parts=((1000, 1), (5000, 2), (7000, 3))):
    row["result"]["h3"] = {"bytes": 3, "error": error, "endedAt": ended_at, "parts": [list(p) for p in parts]}
    return row


def peer(conn, remote, unix_ms):
    return {"conn": conn, "remote": remote, "unix_ms": unix_ms}


def asked(conn, unix_ms):
    return {"conn": conn, "request": "https://host/body", "unix_ms": unix_ms}


class H3Verdict(unittest.TestCase):
    def test_a_fetch_whole_past_both_switches_carried_each_with_the_servers_moves(self):
        """A body that ended whole after both switches carried each; the server's peer changes count at the switch whose
        span holds them."""
        got = handover.h3_verdict(with_h3(round_row()),
                                  [peer(1, "a", 500), asked(1, 510), peer(1, "b", 3000), peer(1, "c", 6500)])
        self.assertEqual([(s["h3"], s["parts_after"], s["moves"]) for s in got["h3_switches"]],
                         [("carried", 2, 1), ("carried", 1, 1)])
        self.assertEqual(got["h3_connections"], 1)

    def test_an_error_between_the_switches_fails_the_first_and_ends_before_the_second(self):
        """An error after Wi-Fi is lost and before it returns is the first switch's failure; the return finds it ended."""
        got = handover.h3_verdict(with_h3(round_row(), error="Failed to fetch", ended_at=5000, parts=((1000, 1),)), [])
        self.assertEqual([s["h3"] for s in got["h3_switches"]], ["failed", "ended"])

    def test_an_error_after_the_return_carried_the_first_switch_and_failed_the_second(self):
        """A fetch that lived through Wi-Fi lost and died after its return carried the first switch, not failed it."""
        got = handover.h3_verdict(with_h3(round_row(), error="Failed to fetch", ended_at=9000), [])
        self.assertEqual([s["h3"] for s in got["h3_switches"]], ["carried", "failed"])

    def test_a_connection_reused_from_an_earlier_round_is_this_rounds_when_it_took_its_request(self):
        """Chromium keeps one connection across rounds: one opened before the round that took the round's request is the
        round's, its moves before the round are not counted, and a connection that took no request in it is not."""
        got = handover.h3_verdict(with_h3(round_row()), [
            peer(9, "a", -900), peer(9, "b", -500), asked(9, 300), peer(9, "c", 3000),
            peer(8, "x", 100), peer(8, "y", 3000), asked(8, -400)])
        self.assertEqual(got["h3_connections"], 1)
        self.assertEqual([s["moves"] for s in got["h3_switches"]], [1, 0])

    def test_a_reused_connections_moves_after_the_round_are_not_the_returns(self):
        """The last switch's span ends with the round: the same connection's moves in a later round are that round's."""
        got = handover.h3_verdict(with_h3(round_row()), [
            peer(9, "a", 100), asked(9, 300), peer(9, "b", 7000), peer(9, "c", 30_000)])
        self.assertEqual([s["moves"] for s in got["h3_switches"]], [0, 1])

    def test_a_round_without_the_fetch_or_started_off_wifi_is_void(self):
        """No fetch beside the fill, or a round not started on Wi-Fi, reads void."""
        self.assertEqual(handover.h3_verdict(round_row(), []), {"h3": "void"})
        self.assertEqual(handover.h3_verdict(with_h3(round_row(network="cellular")), []), {"h3": "void"})


class Ready(unittest.TestCase):
    def evaluate_raising(self, message):
        def evaluate(page, expression):
            raise RuntimeError(message)
        return evaluate

    def test_a_tab_without_its_page_yet_is_not_ready_and_any_other_error_still_raises(self):
        """A new tab's evaluate before the page loads (Chrome 113 in the emulator) is "not ready yet", not a failed
        round; every other DevTools error still ends the run."""
        real = handover.devtools.evaluate
        try:
            handover.devtools.evaluate = self.evaluate_raising(
                "Runtime.evaluate: {'code': -32000, 'message': 'Cannot find default execution context'}")
            self.assertFalse(handover.ready(None))
            handover.devtools.evaluate = self.evaluate_raising("Runtime.evaluate: {'code': -32601}")
            with self.assertRaises(RuntimeError):
                handover.ready(None)
        finally:
            handover.devtools.evaluate = real


class ArmOrders(unittest.TestCase):
    def test_a_seed_shuffles_each_round_the_same_way_every_run(self):
        """With a seed every round holds each arm once, the order is the seed's every run, and not one fixed order."""
        arms = ["built", "built&change=recycle"]
        got = handover.arm_orders(arms, 20, 7)
        self.assertEqual(got, handover.arm_orders(arms, 20, 7))
        self.assertTrue(all(sorted(o) == sorted(arms) for o in got))
        self.assertGreater(len({tuple(o) for o in got}), 1)

    def test_no_seed_rotates_by_one_a_round(self):
        """Without a seed the arms rotate, as the runs before the seed did."""
        self.assertEqual(handover.arm_orders(["a", "b", "c"], 4, None),
                         [["a", "b", "c"], ["b", "c", "a"], ["c", "a", "b"], ["a", "b", "c"]])


if __name__ == "__main__":
    unittest.main()
