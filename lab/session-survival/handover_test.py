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
def with_h3(row, error=None, ended_at=8000, parts=((1000, 1), (5000, 2), (7000, 3))):
    row["result"]["h3"] = {"bytes": 3, "error": error, "endedAt": ended_at, "parts": [list(p) for p in parts]}
    return row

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


def channel_row(events, failures=(), frames=None, network="wifi"):
    """A data channel round: switches at 10 s and 20 s, the page done at 40 s."""
    frames = frames if frames is not None else [{"i": i, "askedAt": i * 1000, "at": i * 1000 + 100} for i in range(30)]
    return {
        "began": 0, "ended": 45_000, "network": network,
        "switches": [{"to": "mobile", "at": 10_000}, {"to": "wifi", "at": 20_000}],
        "result": {"frames": frames, "failures": list(failures), "resumedAt": [], "restarts": [
            {"at": 10_050, "why": "change"}, {"at": 20_050, "why": "change"}, {"at": 20_060, "why": "send failed"}],
            "events": list(events) + [{"at": 40_000, "what": "done"}, {"at": 40_001, "what": "channel", "state": "close"}]},
    }


class ChannelVerdict(unittest.TestCase):
    def test_a_channel_open_throughout_is_kept_at_each_switch(self):
        """No close in a span reads `kept`, the page's own close once done counted at no switch."""
        v = handover.channel_verdict(channel_row([{"at": 500, "what": "channel", "state": "open"}]))
        self.assertEqual(v["outcomes"], ["kept", "kept"])
        self.assertEqual([s["bytes_lost"] for s in v["switches"]], [0, 0])

    def test_a_close_after_a_switch_is_that_switchs(self):
        """A close in the return's span is the return's alone, with the bytes of the frames that failed there."""
        row = channel_row([{"at": 21_000, "what": "channel", "state": "close"}],
                          failures=[{"i": 21, "at": 21_000, "askedAt": 21_000}, {"i": 22, "at": 22_000, "askedAt": 22_000}])
        v = handover.channel_verdict(row)
        self.assertEqual(v["outcomes"], ["kept", "closed"])
        self.assertEqual(v["switches"][1]["bytes_lost"], 2 * handover.FRAME_BYTES)

    def test_a_close_before_the_first_switch_belongs_to_none(self):
        """A channel that closed before any switch is counted apart, not given to the first."""
        v = handover.channel_verdict(channel_row([{"at": 5_000, "what": "channel", "state": "closing"}]))
        self.assertEqual((v["outcomes"], v["closed_before"]), (["kept", "kept"], 1))

    def test_restarts_are_counted_by_cause_in_their_span(self):
        """Each switch reports the restarts the page called after it, by why."""
        v = handover.channel_verdict(channel_row([]))
        self.assertEqual([s["restarts"] for s in v["switches"]], [{"change": 1}, {"change": 1, "send failed": 1}])

    def test_the_order_runs_to_the_first_frame_after_the_switch(self):
        """The events from the switch to the first frame landed after it, then `frame`; later events are not listed."""
        row = channel_row([{"at": 10_010, "what": "connection", "type": "cellular"},
                           {"at": 10_020, "what": "ice", "state": "disconnected"},
                           {"at": 12_000, "what": "ice", "state": "connected"}],
                          frames=[{"i": 0, "askedAt": 0, "at": 100}, {"i": 10, "askedAt": 10_000, "at": 11_500},
                                  {"i": 25, "askedAt": 25_000, "at": 25_100}])
        v = handover.channel_verdict(row)
        self.assertEqual(v["switches"][0]["order"], ["connection cellular", "ice disconnected", "frame"])

    def test_unfinished_or_off_wifi_rounds_are_void(self):
        """As the WebTransport verdict: a round not done or not started on Wi-Fi is void."""
        self.assertEqual(handover.channel_verdict({**channel_row([]), "result": None})["outcomes"], ["void"])
        self.assertEqual(handover.channel_verdict(channel_row([], network="cellular"))["outcomes"], ["void"])


class ArmOrders(unittest.TestCase):
    def test_a_seed_shuffles_every_round_the_same_way_each_run(self):
        """Seeded, each round holds every arm once, the order reproduced by the seed and not one order throughout."""
        a = handover.arm_orders(["built", "datachannel"], 10, 20261223)
        self.assertEqual(a, handover.arm_orders(["built", "datachannel"], 10, 20261223))
        self.assertTrue(all(sorted(o) == ["built", "datachannel"] for o in a))
        self.assertGreater(len({tuple(o) for o in a}), 1)

    def test_no_seed_rotates_by_one_a_round(self):
        """Unseeded, the order the rig always had: rotated by one a round."""
        self.assertEqual(handover.arm_orders(["a", "b"], 3, None), [["a", "b"], ["b", "a"], ["a", "b"]])


class RunByPackage(unittest.TestCase):
    def test_the_forward_goes_to_the_named_package_only(self):
        """The person's own Chrome holds the plain DevTools socket: `run` attaches to the named channel's, never to it."""
        import argparse
        import tempfile
        import devtools_test as dt
        d = dt.Device(self, {"chrome_devtools_remote": dt.STABLE, "chrome_devtools_remote_222": dt.BETA},
                      {dt.STABLE: "111", dt.BETA: "222"})
        with tempfile.NamedTemporaryFile() as out:
            handover.run(argparse.Namespace(adb=d.adb, port=d.port, package=dt.BETA, out=out.name, arms="built", rounds=0, seed=1))
        self.assertEqual(handover.devtools.answering_package(d.port), dt.BETA)
        self.assertFalse([c for c in d.calls() if dt.STABLE in " ".join(c)])


if __name__ == "__main__":
    unittest.main()
