import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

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


ADDRESSES = {}


def path(session, remote, unix_ms):
    """A path row as the server writes it: the address `remote` names only by its number."""
    ip, port = remote.rsplit(":", 1)
    number = ADDRESSES.setdefault(ip, len(ADDRESSES))
    return {"session_id": session, "client_address": number, "client_port": int(port), "client_family": 4,
            "unix_ms": unix_ms}


class Verdict(unittest.TestCase):
    def test_a_port_change_at_the_same_address_is_a_move(self):
        """A NAT's rebinding changes the port alone: the session still moved."""
        v = handover.verdict(round_row(), [path(7, "10.0.0.2:5000", 100), path(7, "10.0.0.2:5009", 3800)])
        self.assertEqual(v["outcomes"][0], "moved")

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

    def test_a_session_recycled_at_a_switch_is_recycled_not_kept(self):
        """`change=recycle` dials a replacement and swaps without a re-dial: the switch did reach the session."""
        row = round_row()
        row["result"]["recycledAt"] = [3900]
        v = handover.verdict(row, [path("s1", "10.0.0.1:5000", 1000)])
        self.assertEqual(v["outcomes"], ["recycled", "kept"])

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


# The fetch arm: a round whose switches the phone stamps at 10 000 and 22 000 ms, the host's clock equal to it; nginx's
# error log stamps whole seconds, so epoch 0 is 1970/01/01 00:00:00.
TAG = "r0-1"


def get(g, started, protocol="h3", kind="frame", retry=False, ok=True):
    return {"g": g, "kind": kind, "startedAt": started, "protocol": protocol, "retry": retry, "ok": ok}


def fetch_row(gets, network="wifi", frames=None, done=True):
    frames = frames if frames is not None else [{"i": n, "askedAt": 1000 * n, "at": 1000 * n + 100} for n in range(30)]
    result = {"tag": TAG, "issuedAt": 0, "frames": frames, "failures": [], "shaMismatch": [], "gets": gets}
    return {"began": 0, "ended": 40_000, "network": network, "result": result if done else None,
            "switches": [{"to": "mobile", "at": 10_000}, {"to": "wifi", "at": 22_000}]}


def access(*pairs):
    """Access-log lines in `h3.sh phone`'s format: (g, "label port")."""
    return [f'{g}.5 HTTP/3.0 206 77593 0.050 "GET /h3/data/usb_cine/f/{g:03d}?tag={TAG}&g={g}" "bytes=0-" {who}'
            for g, who in pairs]


def migrated(sec, addr):
    return f"1970/01/01 00:00:{sec:02d} [info] 7#7: *3 quic migrated to path seq:1 addr:{addr} while reading packets"


def paced(n=30, retry_at=(), protocol_after=None):
    """A GET a second from 0 s, every one before 10 s on h3 (and the Alt-Svc one over h2, as on a first visit)."""
    rows = [get(-1, -500, protocol="h2", kind="alt-svc")]
    for g in range(n):
        p = protocol_after if protocol_after and g * 1000 >= 10_000 else "h3"
        rows.append(get(g, g * 1000, protocol=p, retry=g * 1000 in retry_at))
    return rows


def wifi_then(*later):
    """Every GET before 10 s at the Wi-Fi address, then `later` as (from_g, "label port")."""
    pairs, who = [], "remote-1 50001"
    for g in range(30):
        for since, w in later:
            if g >= since:
                who = w
        pairs.append((g, who))
    return access(*pairs)


class FetchVerdict(unittest.TestCase):
    def verdict(self, gets, access_lines, error_lines=(), **kw):
        return handover.verdict_fetch(fetch_row(gets, **kw), handover.access_addresses(access_lines),
                                      handover.migrations(error_lines))

    def test_a_logged_move_with_the_gets_following_it_is_moved(self):
        """nginx's migration line in the switch's span, the GETs after it at that address: moved, then kept."""
        v = self.verdict(paced(), wifi_then((11, "remote-2 40001")), [migrated(11, "remote-2:40001")])
        self.assertEqual(v["outcomes"], ["moved", "kept"])
        self.assertEqual(v["switches"][0]["moved_to"], ["remote-2:40001"])

    def test_a_new_address_no_move_explains_is_a_death(self):
        """GETs answered at a new address with no migration line: a new connection, died."""
        v = self.verdict(paced(), wifi_then((11, "remote-2 40001")))
        self.assertEqual(v["outcomes"], ["died", "kept"])
        self.assertEqual(v["switches"][0]["new_addresses"], ["remote-2:40001"])

    def test_a_retried_get_is_a_death_even_on_one_address(self):
        """The page asking again is a death the reader saw, whatever the addresses say."""
        v = self.verdict(paced(retry_at=(12_000,)), wifi_then())
        self.assertEqual((v["outcomes"], v["switches"][0]["retried"]), (["died", "kept"], 1))

    def test_one_address_no_move_no_retry_is_kept(self):
        """The switch never reached the connection."""
        self.assertEqual(self.verdict(paced(), wifi_then())["outcomes"], ["kept", "kept"])

    def test_a_get_over_h2_after_a_switch_fell_back(self):
        """A GET after the switch over TCP is a fallback, named as such even though its address is new."""
        v = self.verdict(paced(protocol_after="h2"), wifi_then((11, "remote-2 40001")))
        self.assertEqual(v["outcomes"], ["fell back", "fell back"])
        self.assertEqual(v["switches"][0]["protocols"], ["h2"])

    def test_moved_off_wifi_then_died_on_the_return(self):
        """An outcome a switch: a move at the first and a new connection at the second are told apart."""
        v = self.verdict(paced(), wifi_then((11, "remote-2 40001"), (23, "remote-1 50077")), [migrated(11, "remote-2:40001")])
        self.assertEqual(v["outcomes"], ["moved", "died"])

    def test_a_move_logged_up_to_the_slack_before_the_switch_is_its(self):
        """nginx's whole second and the host's clock may put the move before the phone's stamp, by up to 2 s."""
        v = self.verdict(paced(), wifi_then((11, "remote-2 40001")), [migrated(8, "remote-2:40001")])
        self.assertEqual(v["outcomes"], ["moved", "kept"])
        early = self.verdict(paced(), wifi_then(), [migrated(7, "remote-2:40001")])
        self.assertEqual((early["outcomes"], early["unclaimed_moves"]), (["kept", "kept"], [[7000, "remote-2:40001"]]))

    def test_a_refused_path_is_counted_and_is_not_a_move(self):
        """nginx's "no available client ids for new path" names no address and moves nothing: died, one refusal."""
        line = "1970/01/01 00:00:11 [info] 7#7: *3 quic no available client ids for new path while handling decrypted packet"
        v = self.verdict(paced(), wifi_then((11, "remote-2 40001")), [line, line.replace(":11 ", ":05 ")])
        self.assertEqual((v["outcomes"], v["switches"][0]["refused_paths"], v["unclaimed_moves"]), (["died", "kept"], 1, []))

    def test_an_ipv6_move_matches_its_gets(self):
        """nginx brackets an IPv6 address; the access log does not."""
        v = self.verdict(paced(), wifi_then((11, "remote-2 40001")), [migrated(11, "[remote-2]:40001")])
        self.assertEqual(v["outcomes"], ["moved", "kept"])

    def test_a_get_before_the_first_switch_not_over_h3_voids_the_round(self):
        """The rule's round count: every GET before the first switch over h3, the Alt-Svc GET excepted."""
        gets = paced()
        gets[3]["protocol"] = "h2"
        v = self.verdict(gets, wifi_then())
        self.assertEqual((v["outcomes"], v["why"]), (["void"], "a GET before the first switch over h2"))
        self.assertEqual(self.verdict(paced(), wifi_then())["outcomes"], ["kept", "kept"])

    def test_unfinished_or_off_wifi_rounds_are_void(self):
        self.assertEqual(self.verdict(paced(), wifi_then(), done=False)["outcomes"], ["void"])
        self.assertEqual(self.verdict(paced(), wifi_then(), network="cellular")["outcomes"], ["void"])

    def test_another_rounds_lines_are_not_read(self):
        """A GET of another tag at a new address, and a move outside the round's time, change nothing."""
        lines = wifi_then() + [line.replace(TAG, "r1-2").replace("remote-1 50001", "remote-9 1") for line in wifi_then()]
        v = self.verdict(paced(), lines, [migrated(50, "remote-9:1")])
        self.assertEqual(v["outcomes"], ["kept", "kept"])

    def test_a_round_with_an_answered_get_not_in_the_access_log_is_void(self):
        """Another block's logs, or none: a GET the server answered but these logs lack voids the round, never reads kept."""
        self.assertEqual(self.verdict(paced(), [])["outcomes"], ["void"])
        v = self.verdict(paced(), wifi_then()[:25])
        self.assertEqual((v["outcomes"], v["why"]), (["void"], "not in these logs"))

    def test_an_errored_get_missing_from_the_access_log_does_not_void(self):
        """A GET that errored may never have reached nginx; its absence voids nothing."""
        gets = paced()
        gets[16]["ok"] = False
        lines = [line for line in wifi_then() if "&g=15\"" not in line]
        self.assertEqual(self.verdict(gets, lines)["outcomes"], ["kept", "kept"])

    def test_a_retry_with_a_logged_move_is_a_death_not_a_move(self):
        """Precedence, read as written: a retried GET makes the switch died even when nginx logged a move in its span."""
        v = self.verdict(paced(retry_at=(12_000,)), wifi_then((11, "remote-2 40001")), [migrated(11, "remote-2:40001")])
        self.assertEqual((v["outcomes"], v["switches"][0]["moved_to"]), (["died", "kept"], ["remote-2:40001"]))

    def test_an_errored_get_after_a_switch_is_not_a_fallback(self):
        """A GET with no protocol (errored, no Resource Timing entry) is not a GET over another protocol."""
        gets = paced()
        gets[13]["protocol"] = None
        self.assertEqual(self.verdict(gets, wifi_then())["outcomes"], ["kept", "kept"])

    def test_a_move_in_the_slack_before_the_next_switch_is_the_next_switchs(self):
        """A switch's span ends 2 s before the next one: a move logged at 20 s belongs to the return at 22 s."""
        v = self.verdict(paced(), wifi_then((22, "remote-2 40001")), [migrated(20, "remote-2:40001")])
        self.assertEqual(v["outcomes"], ["kept", "moved"])

    def test_a_move_at_the_slack_before_the_first_switch_is_claimed_not_unclaimed(self):
        """The boundary: a move at the first switch minus the slack is the switch's, not printed as unclaimed."""
        v = self.verdict(paced(), wifi_then((11, "remote-2 40001")), [migrated(8, "remote-2:40001")])
        self.assertEqual((v["outcomes"], v["unclaimed_moves"]), (["moved", "kept"], []))

    def test_a_fills_silence_counts_from_the_ask_when_no_frame_came_before_the_switch(self):
        """The first silence runs from the round's issue, so a fill with no frame before the switch still has its wait."""
        frames = [{"i": i, "at": t} for i, t in enumerate([13_000, *range(14_000, 22_001, 1000)])]
        gets = [get(-1, -500, protocol="h2", kind="alt-svc"), get(0, 1000, kind="fill")]
        v = self.verdict(gets, access((0, "remote-1 50001")), frames=frames)
        self.assertEqual(v["switches"][0]["longest_silence_ms"], 13_000)

    def test_a_frames_wait_counts_at_the_switch_it_was_asked_in_flight_for(self):
        """A frame asked up to 2 s before the switch is the switch's wait; one asked earlier is not."""
        frames = [{"i": n, "askedAt": 1000 * n, "at": 1000 * n + 100} for n in range(30)]
        frames[8]["at"] = 8000 + 5000
        frames[7]["at"] = 7000 + 9000
        v = self.verdict(paced(), wifi_then(), frames=frames)
        self.assertEqual(v["switches"][0]["longest_wait_ms"], 5000)

    def test_a_get_whose_query_only_ends_in_tag_is_not_the_rounds(self):
        """Only the page's own `?tag=` or `&tag=` names a round: `?notag=` does not."""
        lines = wifi_then()[:29] + [wifi_then()[29].replace("?tag=", "?notag=")]
        self.assertEqual(self.verdict(paced(), lines)["why"], "not in these logs")

    def test_a_fills_silence_spans_the_switch(self):
        """In a fill the wait at a switch is the longest gap between frames across it, not one after the next switch."""
        times = [9000, 9500, 12_400, 12_500, *range(13_000, 22_001, 1000), 32_000]
        frames = [{"i": i, "at": t} for i, t in enumerate(times)]
        gets = [get(-1, -500, protocol="h2", kind="alt-svc"), get(0, 1000, kind="fill")]
        v = self.verdict(gets, access((0, "remote-1 50001")), [migrated(10, "remote-2:40001")], frames=frames)
        self.assertEqual((v["outcomes"][0], [w["longest_silence_ms"] for w in v["switches"]]), ("moved", [2900, 10_000]))


def lab_row(conn, unix_ms, remote=None, g=None, frm=None):
    """A lab GET row: a connection's address (`remote`) or a request of this round's tag (`g`, from `frm`)."""
    row = {"conn": conn, "unix_ms": unix_ms}
    if remote:
        row["remote"] = remote
    if g is not None:
        row.update({"request": f"/h3/data/cell/f/{g:03d}?tag={TAG}&g={g}", "from": frm})
    return row


class LabGetVerdict(unittest.TestCase):
    def verdict(self, gets, lab_rows):
        return handover.verdict_fetch(fetch_row(gets), *handover.lab_get_logs(lab_rows))

    def test_a_connections_new_address_with_the_gets_following_it_is_moved(self):
        """The connection's address changes in the switch's span and the later GETs come from the new one: moved, then kept."""
        rows = [lab_row(1, -900, remote="10.0.2.16:5000")]
        rows += [lab_row(1, 1000 * g + 10, g=g, frm="10.0.2.16:5000" if g < 11 else "10.0.2.16:6000") for g in range(30)]
        v = self.verdict(paced(), rows + [lab_row(1, 10_400, remote="10.0.2.16:6000")])
        self.assertEqual((v["outcomes"], v["switches"][0]["moved_to"]), (["moved", "kept"], ["10.0.2.16:6000"]))

    def test_a_get_from_a_new_connection_with_no_move_is_died(self):
        """A GET after the switch from an address no move explains is a new connection: died."""
        rows = [lab_row(1, -900, remote="10.0.2.16:5000"), lab_row(2, 10_900, remote="10.0.2.16:7000")]
        rows += [lab_row(1 if g < 11 else 2, 1000 * g + 10, g=g, frm="10.0.2.16:5000" if g < 11 else "10.0.2.16:7000")
                 for g in range(30)]
        v = self.verdict(paced(), rows)
        self.assertEqual((v["outcomes"][0], v["switches"][0]["new_addresses"]), ("died", ["10.0.2.16:7000"]))

    def test_a_connections_first_address_is_not_a_move(self):
        """Each connection's first row is where it began; only a later different row is a move."""
        _, moves = handover.lab_get_logs([lab_row(1, 0, remote="a"), lab_row(2, 5, remote="b"), lab_row(1, 9, remote="c")])
        self.assertEqual(moves, [(9, "c")])

    def test_in_flight_is_a_get_asked_and_not_settled_alt_svc_aside(self):
        """A GET open across the instant is in flight; one settled before it, or Alt-Svc's, is not."""
        gets = [dict(get(-1, -500, kind="alt-svc"), endedAt=50_000), dict(get(0, 100), endedAt=900)]
        self.assertFalse(handover.in_flight(gets, 1000))
        self.assertTrue(handover.in_flight(gets + [dict(get(1, 950), endedAt=1200)], 1000))
        self.assertTrue(handover.in_flight(gets + [get(2, 990)], 1000))
        self.assertTrue(handover.in_flight([get(3, 1000)], 1000))


class LabGetSummary(unittest.TestCase):
    def test_each_fetch_rounds_switch_says_whether_a_get_was_in_flight(self):
        """The summary prints a fetch round's outcomes with `in_flight` a switch, and skips the WebTransport arm's rounds."""
        gets = [dict(g, endedAt=g["startedAt"] + 500) for g in paced()]
        gets[11]["startedAt"], gets[11]["endedAt"] = 9800, 10_300
        gets[23]["startedAt"], gets[23]["endedAt"] = 22_100, 22_600
        rows = [dict(fetch_row(gets), round=0, arm="fetch"), dict(fetch_row([]), round=0, arm="built")]
        lab = [lab_row(1, -900, remote="r:1")] + [lab_row(1, 1000 * g + 10, g=g, frm="r:1") for g in range(30)]
        with tempfile.TemporaryDirectory() as d:
            for name, lines in (("rows", rows), ("lab", lab)):
                with open(os.path.join(d, name), "w") as f:
                    f.writelines(json.dumps(x) + "\n" for x in lines)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                handover.main(["lab-get-summary", os.path.join(d, "rows"), os.path.join(d, "lab")])
        printed = [json.loads(l) for l in out.getvalue().splitlines()]
        self.assertEqual([(p["arm"], [s["in_flight"] for s in p["switches"]]) for p in printed], [("fetch", [True, False])])


class Summary(unittest.TestCase):
    def test_the_fetch_arms_rounds_are_left_to_their_own_summary(self):
        """`summary` reads the WebTransport arms only: a fetch fill's frames have no ask time, and it is not a session."""
        rows = [dict(fetch_row([], frames=[{"i": 0, "at": 5}]), round=0, arm="fetch-fill"),
                dict(round_row(), round=0, arm="built")]
        with tempfile.TemporaryDirectory() as d:
            for name, lines in (("rows", rows), ("path", [])):
                with open(os.path.join(d, name), "w") as f:
                    f.writelines(json.dumps(x) + "\n" for x in lines)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                handover.main(["summary", os.path.join(d, "rows"), os.path.join(d, "path")])
        self.assertEqual([json.loads(l)["arm"] for l in out.getvalue().splitlines()], ["built"])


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


class Trial(unittest.TestCase):
    ARMS = ("built", "built&change=redial", "built&change=recycle", "fetch-fill")

    def tries(self, drops, outcomes=None, void=()):
        """One try an arm a round, the wait it added at the drop from `drops[arm][round]`, 500 ms at the return."""
        return [{"round": r, "arm": arm, "outcomes": ["void"] if (r, arm) in void else
                 (outcomes or {}).get(arm, ["moved", "moved"] if arm == "fetch-fill" else ["died", "died"]),
                 "extra": [] if (r, arm) in void else [drops[arm][r], 500]}
                for arm in drops for r in range(len(drops[arm]))]

    def test_a_silence_is_the_longest_gap_between_arrivals_that_overlaps_the_span(self):
        """Gaps wholly before or after the span are not its; the first ask stands for the first arrival."""
        res = {"issuedAt": 0, "frames": [{"at": 1000}, {"at": 2000}, {"at": 5000}, {"at": 6000}, {"at": 9000}]}
        self.assertEqual(handover.silence(res, 2500, 5500), 3000)
        self.assertEqual(handover.silence(res, 100, 200), 1000)
        self.assertIsNone(handover.silence(res, 9500, 10_000))

    def test_the_usual_gap_is_the_longest_between_arrivals_before_the_first_switch(self):
        """A paced fill's parts land 0.5 s and 1 s apart: its usual longest is 1 s, as a silence is a longest; the first
        ask is not an arrival."""
        res = {"issuedAt": 0, "frames": [{"at": 900}, {"at": 1400}, {"at": 2400}, {"at": 3500}, {"at": 9000}]}
        self.assertEqual(handover.usual_gap(res, 3000), 1000)
        self.assertIsNone(handover.usual_gap(res, 1000))

    def test_the_best_webtransport_arm_is_the_shortest_median_at_the_drop_and_the_fill_beats_it(self):
        """The fill is paired with the best (a) arm, not the shipped one, and holds when clearly shorter in most rounds."""
        d = self.tries({"built": [2600, 2700, 2500, 2800], "built&change=redial": [1500, 1600, 1550, 1650],
                        "built&change=recycle": [2000, 2100, 1900, 2050], "fetch-fill": [1000, 1100, 1050, 900]})
        v = handover.decide(d)
        self.assertEqual(v["best"], "built&change=redial")
        self.assertEqual((v["paired_rounds"], v["shorter"]), (4, 4))
        self.assertEqual(v["verdict"], "holds")

    def test_a_fill_shorter_than_as_shipped_but_not_than_the_best_is_refuted(self):
        """Beating `built` alone is not enough: the pairing is with the best arm of the sitting."""
        d = self.tries({"built": [2600, 2700, 2500, 2800], "built&change=redial": [1000, 1050, 1100, 950],
                        "fetch-fill": [1500, 1600, 1550, 1650]})
        self.assertTrue(handover.decide(d)["verdict"].startswith("refuted: not shorter"))

    def test_a_fill_that_died_at_most_drops_is_refuted_whatever_its_silence(self):
        """The outcome clause is a count and needs no noise rule."""
        d = self.tries({"built": [2600, 2700, 2500, 2800], "fetch-fill": [100, 100, 100, 100]},
                       outcomes={"fetch-fill": ["died", "moved"]})
        self.assertTrue(handover.decide(d)["verdict"].startswith("refuted: the fill died"))

    def test_a_difference_within_two_standard_errors_of_nought_is_not_decided(self):
        """Rounds that split both ways by large margins decide nothing at this n."""
        d = self.tries({"built": [1500, 1500, 1500, 1500], "fetch-fill": [500, 2600, 400, 2700]})
        self.assertEqual(handover.decide(d)["verdict"], "not decided at this n")

    def test_a_drop_with_cellular_already_up_is_neither_paired_nor_counted(self):
        """Such a drop has no switch to wait through; the try's return is still read."""
        d = self.tries({"built": [2600, 2700, 2500, 2800], "fetch-fill": [1000, 1100, 1050, 900]})
        for t in d:
            t["drop_void"] = t["round"] == 1
        v = handover.decide(d)
        self.assertEqual((v["fill_drops"], v["paired_rounds"]), (3, 3))
        self.assertEqual(v["drop_median_ms"]["built"], 2600)
        self.assertEqual(v["back_median_ms"]["fetch-fill"], 500)

    def test_a_void_try_is_neither_paired_nor_counted(self):
        """A void best-arm try drops its round from the pairing; a void fill is not one of its drops."""
        d = self.tries({"built": [2600, 2700, 2500, 2800], "fetch-fill": [1000, 1100, 1050, 900]},
                       void={(0, "built"), (3, "fetch-fill")})
        v = handover.decide(d)
        self.assertEqual((v["fill_drops"], v["paired_rounds"]), (3, 2))

    def test_a_median_between_one_and_two_standard_errors_of_nought_is_not_decided(self):
        """The noise rule's edge: 3 of 4 rounds shorter, the median 1.1 standard errors below nought, decides nothing."""
        d = self.tries({"built": [1500] * 4, "fetch-fill": [1200, 1100, 1000, 2100]})
        v = handover.decide(d)
        self.assertEqual((v["median_difference_ms"], v["standard_error_ms"]), (-350, 317))
        self.assertEqual(v["verdict"], "not decided at this n")

    def test_a_fill_lost_at_exactly_half_its_drops_is_not_refuted_by_the_count(self):
        """"At most drops" is more than half: 2 of 4 lost goes on to the waits."""
        d = self.tries({"built": [2600, 2700, 2500, 2800], "fetch-fill": [1000, 1100, 1050, 900]})
        for t in d:
            if t["arm"] == "fetch-fill" and t["round"] < 2:
                t["outcomes"] = ["died", "moved"]
        v = handover.decide(d)
        self.assertEqual((v["fill_drops"], v["fill_lost"]), (4, 2))
        self.assertEqual(v["verdict"], "holds")

    def test_a_fill_shorter_in_exactly_half_the_rounds_is_refuted(self):
        """Holding needs shorter in more than half the rounds: a 4-4 split is refuted, even with the median beyond two
        standard errors below nought."""
        d = self.tries({"built": [1500] * 8, "fetch-fill": [500] * 4 + [1500] * 4})
        v = handover.decide(d)
        self.assertEqual((v["paired_rounds"], v["shorter"], v["median_difference_ms"]), (8, 4, -500))
        self.assertLess(2 * v["standard_error_ms"], 500)
        self.assertTrue(v["verdict"].startswith("refuted: not shorter"))

    def test_trial_reads_the_files_end_to_end(self):
        """From `run`'s rows, the path rows, the lab GET rows and `drops.jsonl`: each switch's wait added is its silence
        less the try's usual gap, and a drop marked void in `--drops` is neither paired nor counted."""
        def row(r, arm, after_drop, after_return):
            frames = [1000, 2000, 3000, 4000, *range(after_drop, 19_001, 500), after_return, after_return + 1000]
            res = {"issuedAt": 0, "frames": [{"at": t, "askedAt": t - 100} for t in frames], "failures": [],
                   "resumedAt": [], "tag": f"t{r}", "gets": [{"kind": "fill", "g": 0, "startedAt": 500, "protocol": "h3",
                                                              "ok": True}]}
            return {"round": r, "arm": arm, "network": "wifi", "began": 0, "ended": 30_000, "result": res,
                    "switches": [{"to": "mobile", "at": 5000}, {"to": "wifi", "at": 20_000}]}
        rows = [row(0, "built", 7000, 21_500), row(0, "fetch-fill", 5500, 20_500),
                row(1, "built", 7000, 21_500), row(1, "fetch-fill", 5500, 20_500)]
        lab_get = [{"unix_ms": 0, "request": f"/lab?tag=t{r}&g=0", "from": "10.0.0.x"} for r in (0, 1)]
        drops = [{"drop_void": False}, {"drop_void": False}, {"drop_void": False}, {"drop_void": True}]
        with tempfile.TemporaryDirectory() as d:
            paths = []
            for name, lines in (("rows", rows), ("path", []), ("lab-get", lab_get), ("drops", drops)):
                paths.append(os.path.join(d, name))
                with open(paths[-1], "w") as f:
                    f.writelines(json.dumps(x) + "\n" for x in lines)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                handover.main(["trial", *paths[:3], "--drops", paths[3]])
        *tries, v = [json.loads(l) for l in out.getvalue().splitlines()]
        self.assertEqual([t["extra"] for t in tries], [[2000, 1500], [500, 500], [2000, 1500], [500, 500]])
        self.assertEqual([t["drop_void"] for t in tries], [False, False, False, True])
        self.assertEqual((v["fill_drops"], v["paired_rounds"], v["median_difference_ms"]), (1, 1, -1500))


class CellularDown(unittest.TestCase):
    def wait(self, states, timeout_s):
        states = iter(states)
        with mock.patch.object(handover.emulator_networks, "dumpsys", return_value=""), \
                mock.patch.object(handover.emulator_networks, "parse", side_effect=lambda _: next(states)), \
                mock.patch.object(handover.emulator_networks, "cellular_holders", return_value=["a.holder"]), \
                mock.patch.object(handover.time, "sleep"):
            return handover.cellular_down("adb", timeout_s)

    def test_a_try_waits_until_no_cellular_network_is_up(self):
        """Read again while cellular is up; the holders of the last reading are named."""
        up, down = {"networks": [{"net": 7, "transports": ["CELLULAR"]}]}, {"networks": []}
        v = self.wait([up, up, down], 60)
        self.assertFalse(v["cellular_up"])
        self.assertEqual(v["cellular_holders"], ["a.holder"])

    def test_past_the_timeout_the_try_starts_with_cellular_up_and_says_so(self):
        """A network that never goes does not stop the cell: the row carries it, and `trial` voids the drop."""
        up = {"networks": [{"net": 7, "transports": ["CELLULAR"]}]}
        self.assertTrue(self.wait([up, up], -1)["cellular_up"])


class Run(unittest.TestCase):
    def run_rows(self, *args, held=()):
        """`run` with the phone mocked; `held[i]` is whether the i-th try's wait for cellular ended with it up."""
        held = iter(list(held) + [False] * 99)
        wait = lambda adb, s: {"cellular_wait_s": s if (up := next(held)) else 1.0, "cellular_up": up,
                               "cellular_holders": ["a.holder"] if up else []}
        out, err = io.StringIO(), None
        with tempfile.TemporaryDirectory() as d, mock.patch.object(handover.devtools, "forward"), \
                mock.patch.object(handover, "one_round", return_value={"network": "wifi", "switches": [], "result": {}}), \
                mock.patch.object(handover, "cellular_down", side_effect=wait) as down, \
                mock.patch.object(handover.time, "sleep"), contextlib.redirect_stdout(out):
            path = os.path.join(d, "rows.jsonl")
            try:
                handover.main(["run", "--base", "http://x", "--out", path, *args])
            except SystemExit as e:
                err = str(e)
            rows = [json.loads(l) for l in open(path)]
        return rows, out.getvalue(), err, down.call_count

    def test_order_gives_each_round_its_arms_rounds_split_by_semicolons(self):
        """A protocol's written order is run as written: round by round, each round's arms in its order."""
        rows, *_ = self.run_rows("--order", "a,b&c=d;b&c=d,a")
        self.assertEqual([(r["round"], r["arm"]) for r in rows], [(0, "a"), (0, "b&c=d"), (1, "b&c=d"), (1, "a")])

    def test_each_try_waits_for_cellular_and_its_row_says_how_it_went(self):
        """With --cellular-down-s, every try first waits for cellular to go, and the row carries what the wait found."""
        rows, _, _, calls = self.run_rows("--order", "a,b", "--cellular-down-s", "90")
        self.assertEqual(calls, 2)
        self.assertEqual([(r["cellular_wait_s"], r["cellular_up"]) for r in rows], [(1.0, False), (1.0, False)])

    def test_a_try_starting_with_cellular_up_names_its_holder_on_the_console(self):
        """The person at the phone is told which app to close."""
        _, console, err, _ = self.run_rows("--order", "a,b", "--cellular-down-s", "90", held=[False, True])
        self.assertIn("round 0 b: cellular still up after 90.0 s, held by a.holder: close it", console)
        self.assertIsNone(err)

    def test_held_stop_ends_the_rounds_at_that_many_held_tries_in_a_row(self):
        """Two held tries, a clean one, then three held: the third of those stops before its try, the rows kept."""
        rows, _, err, _ = self.run_rows("--order", "a,b,c;a,b,c;a,b,c", "--cellular-down-s", "90", "--held-stop", "3",
                                        held=[True, True, False, True, True, True])
        self.assertEqual(len(rows), 5)
        self.assertEqual(err, "stopped before round 1 c: cellular up at 3 tries in a row")


class InAnApp(unittest.TestCase):
    def test_run_with_an_app_forwards_its_web_views_socket_and_hands_each_try_the_app(self):
        """With --app, DevTools is reached through the app's web view socket, and every try opens in that app."""
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(handover.devtools, "webview_socket", return_value="webview_devtools_remote_42") as sock, \
                mock.patch.object(handover.devtools, "forward") as forward, \
                mock.patch.object(handover, "one_round", return_value={"network": "wifi", "switches": [], "result": {}}) as one, \
                mock.patch.object(handover.time, "sleep"), contextlib.redirect_stdout(io.StringIO()):
            handover.main(["--adb", "adb", "run", "--base", "http://x", "--out", os.path.join(d, "r.jsonl"),
                           "--order", "a,b", "--app", "net.example.app/net.example.app.Main"])
        sock.assert_called_once_with("adb", "net.example.app")
        self.assertEqual(forward.call_args.args[2], "webview_devtools_remote_42")
        self.assertEqual([c.args[-1] for c in one.call_args_list], ["net.example.app/net.example.app.Main"] * 2)

    def test_a_try_in_an_app_leaves_its_page_for_a_blank_one_and_does_not_close_the_web_view(self):
        """The app's one web view is kept between tries: its page goes to about:blank, Page.close is never sent."""
        calls = []
        page = mock.Mock()
        page.call.side_effect = lambda method, **kw: calls.append((method, kw))
        with mock.patch.object(handover.devtools, "open_tab", return_value={"webSocketDebuggerUrl": "ws://x"}) as tab, \
                mock.patch.object(handover.devtools, "Page", return_value=page), \
                mock.patch.object(handover.devtools, "evaluate", side_effect=[True, "wifi", 0, 0, True, {"frames": []}]), \
                mock.patch.object(handover, "wifi"), mock.patch.object(handover.time, "sleep"):
            handover.one_round("adb", 9222, "http://p", 0, 0, 60, "net.example.app/net.example.app.Main")
        tab.assert_called_once_with(9222, "http://p", "adb", "net.example.app/net.example.app.Main")
        self.assertEqual(calls, [("Page.navigate", {"url": "about:blank"})])
        page.ws.sock.close.assert_called_once()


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
