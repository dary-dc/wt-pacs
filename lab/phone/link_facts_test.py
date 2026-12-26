#!/usr/bin/env python3
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import link_facts as f  # noqa: E402

MS = 1000


def event(rtt_ms, min_ms=40, lost=1200, persistent=False, conn=0, now_ns=0):
    return {"conn": conn, "now_ns": now_ns, "rtt_latest_us": rtt_ms * MS, "min_rtt_us": min_ms * MS, "srtt_us": rtt_ms * MS,
            "persistent": persistent, "lost_bytes": lost}


def cc(t_ms, in_flight=100_000, lost=0, delivered=0, srtt_ms=40, min_ms=40, rtt_ms=40, at_send=1200, conn=0, unix_ms=None, b13=False):
    r = {"conn": conn, "t_us": t_ms * MS, "in_flight": in_flight, "lost": lost, "delivered": delivered, "srtt_us": srtt_ms * MS,
         "min_rtt_us": min_ms * MS}
    if not b13:
        r.update(unix_ms=unix_ms if unix_ms is not None else 10_000_000 + t_ms, rtt_latest_us=rtt_ms and rtt_ms * MS, in_flight_at_send=at_send)
    return r


def path(session, unix_ms, t_ms=250, sent=100, lost=0, events=0, family=4, address=0, dropped=0, closed=False, rtt_ms=40):
    return {"session_id": session, "unix_ms": unix_ms, "t_ms": t_ms, "sent_packets": sent, "lost_packets": lost, "sent_bytes": sent * 1200,
            "congestion_events": events, "client_family": family, "client_address": address, "dropped_since_last": dropped,
            "closed": closed, "rtt_us": rtt_ms * MS}


def open_row(arm="jump", at=10_000.0, ok=True, **extra):
    return {"kind": "open", "cell": "C", "arm": arm, "pair": 0, "origin": "cubic-restart", "at": at, "seconds": 30, "ok": ok,
            "device": {"wifi": False}, "deviceAfter": {"wifi": False}, "visibility": "visible", **extra}


def lines(rows):
    return [json.dumps(r) for r in rows]


class Rule(unittest.TestCase):
    def test_q_star_is_an_eighth_of_min_rtt_within_4_and_16_ms(self):
        self.assertEqual([f.q_star_us(m * MS) for m in (20, 64, 200)], [4 * MS, 8 * MS, 16 * MS])

    def test_the_upper_bound_counts_byte_losses_under_q_star_and_never_persistent_ecn_or_an_unset_min(self):
        """Under q* with bytes lost is the bound's; at q*, persistent, an ECN mark (no bytes) or a min RTT of 0 is not."""
        self.assertEqual([f.may_skip(e) for e in (event(44.9), event(45), event(41, persistent=True), event(41, lost=0), event(41, min_ms=0))],
                         [True, False, False, False, False])
        self.assertEqual([f.may_skip(event(m + 15.9, min_ms=m)) for m in (200, 300)], [True, True])
        self.assertFalse(f.may_skip(event(216, min_ms=200)), "the 16 ms ceiling, not min / 8 = 25 ms")
        self.assertFalse(f.may_skip(event(3, min_ms=0)), "an unset min RTT, though 3 ms is under the 4 ms floor")

    def test_a_queue_met_is_q_star_or_more(self):
        self.assertEqual([f.met_queue(e) for e in (event(45), event(44.9), event(80, min_ms=0))], [True, False, False])


class Round(unittest.TestCase):
    def test_a_round_ends_at_the_first_row_whose_last_packet_was_sent_after_it_began(self):
        """B14: row 2's packet left before row 0, row 3's at row 0's time ends the round; a batch that acked none ends nothing."""
        rows = [cc(0), cc(10, rtt_ms=None), cc(20, rtt_ms=30), cc(30, rtt_ms=30), cc(40, rtt_ms=15), cc(70, rtt_ms=40)]
        self.assertEqual(f.round_starts(rows), [0, 3, 5])

    def test_without_the_round_trip_field_a_round_is_one_start_row_srtt(self):
        rows = [cc(0, srtt_ms=25, b13=True), cc(20, b13=True), cc(25, srtt_ms=50, b13=True), cc(70, b13=True), cc(75, b13=True)]
        self.assertEqual(f.round_starts(rows), [0, 2, 4])

    def test_an_event_joins_the_row_before_it_by_bytes_and_its_round_bounds_it_at_2_percent(self):
        """In-flight 200 000: 4 000 B a round is within; the third event's round passes 2 % with it; the fourth, after the
        row that ends the round, is in a new one of 300 000 in flight, its 5 000 B within; an event before any row has no round."""
        rows = [cc(0, in_flight=200_000), cc(10, lost=1200, rtt_ms=30), cc(20, lost=2400, rtt_ms=30), cc(50, in_flight=300_000, lost=4100, rtt_ms=40)]
        events = [event(41, lost=1200), event(41, lost=1200), event(41, lost=1700), event(41, lost=5000)]
        self.assertEqual(f.within_bound(rows, events), [True, True, False, True])
        self.assertEqual(f.within_bound([cc(0, lost=5000)], [event(41, lost=100)]), [None])
        self.assertEqual(f.within_bound([cc(0), cc(10, lost=2000)], [event(41, lost=2000)]), [True], "2 % exactly is within")


class Falls(unittest.TestCase):
    @staticmethod
    def samples(rates_mb, standing=True, step_ms=100):
        return [(k * step_ms * MS, r * 1e6, standing) for k, r in enumerate(rates_mb)]

    def test_the_rate_is_delivered_over_one_srtt_and_a_queue_stands_at_q_star(self):
        rows = [cc(0, delivered=0, srtt_ms=45), cc(40, delivered=40_000, srtt_ms=45), cc(50, delivered=100_000, srtt_ms=44)]
        got = f.rates(rows)
        self.assertEqual([(t, round(x), s) for t, x, s in got], [(50 * MS, 2_000_000, False)])
        self.assertTrue(f.rates([cc(0), cc(45, delivered=1, srtt_ms=45)])[0][2])

    def test_a_fall_is_under_half_the_prior_2_s_median_its_depth_and_time_back_to_80_percent(self):
        got = f.falls(self.samples([10] * 25 + [4, 3, 3, 5, 7.9, 8, 10, 10]))
        self.assertEqual(len(got), 1)
        self.assertAlmostEqual(got[0]["depth"], 0.3)
        self.assertEqual((got[0]["at_us"], got[0]["back_us"]), (2_500 * MS, 500 * MS))

    def test_samples_without_a_queue_are_not_the_links_rate_and_a_fall_not_back_by_the_end_is_kept(self):
        self.assertEqual(f.falls(self.samples([10] * 25) + [(2_600 * MS, 1e6, False)]), [])
        self.assertIsNone(f.falls(self.samples([10] * 25 + [4, 4]))[0]["back_us"])
        self.assertEqual(f.falls(self.samples([10] * 25 + [5.1, 10])), [], "5.1 is not under half of 10")

    def test_window_limited_time_keeps_a_gap_of_exactly_100_ms_and_leaves_out_a_longer_one(self):
        """A wake is a gap over 100 ms: a standing row 100 ms after the last counts its gap, one 101 ms after does not."""
        rows = [cc(0), cc(100), cc(201)]
        self.assertEqual(f.standing_us(rows, [(100 * MS, 1e6, True), (201 * MS, 1e6, True)]), 100 * MS)

    def test_the_prior_median_is_of_the_last_2_s_only(self):
        """10 for 3 s, 6 for 2.1 s (no fall), then 2.9: a fall from the last 2 s' 6, not from a median that kept the 10s."""
        got = f.falls(self.samples([10] * 30 + [6] * 21 + [2.9, 6]))
        self.assertEqual(len(got), 1)
        self.assertAlmostEqual(got[0]["depth"], 2.9 / 6)


class Quiet(unittest.TestCase):
    def read_open(self, rows):
        return [{"conns": [(rows, [])]}]

    def test_a_quiet_sample_left_with_one_initial_window_in_flight_and_a_wake_is_apart(self):
        """12 000 B in flight at send is quiet, 12 001 is not; a row 101 ms after the last is a wake."""
        rows = [cc(0, rtt_ms=42, at_send=12_000), cc(10, rtt_ms=90, at_send=12_001), cc(20, rtt_ms=None),
                cc(121, rtt_ms=70, at_send=1200), cc(131, rtt_ms=44, at_send=1200)]
        out = f.fact_3(self.read_open(rows), 2.4e6)
        self.assertEqual((out["quiet samples, ms over min RTT"]["n"], out["quiet samples, ms over min RTT"]["max"]), (2, 4.0))
        self.assertEqual(out["wakes, ms over min RTT"]["max"], 30.0)
        self.assertEqual((out["q*, ms (derived: the read sessions' median min RTT)"], out["W, ms (derived: 12 000 B ÷ the half's median fill rate)"]), (5.0, 5.0))

    def test_a_gap_of_exactly_100_ms_is_not_a_wake(self):
        """The page's wake is a row more than 100 ms after its connection's last."""
        out = f.fact_3(self.read_open([cc(0, rtt_ms=42), cc(100, rtt_ms=44)]), 2.4e6)
        self.assertEqual(out["quiet samples, ms over min RTT"]["n"], 2)

    def test_the_outcome_follows_the_pages_thresholds(self):
        def outcome(noise_ms):
            rows = [cc(0, rtt_ms=40)] + [cc(k * 10, rtt_ms=40 + noise_ms) for k in range(1, 10)]
            return f.fact_3(self.read_open(rows), 2.4e6)["outcome"]
        self.assertEqual([outcome(n) for n in (5, 9, 14, 16)],
                         ["holds: p90 ≤ q*", "not decided: q* < p90 ≤ q* + W", "between q* + W and 2 q* + W", "does not hold"])

    def test_a_quarter_of_windows_with_a_raised_minimum_does_not_hold(self):
        rows = [cc(k * 50, rtt_ms=41) for k in range(400)] + [cc(20_000 + k * 50, rtt_ms=52) for k in range(200)]
        out = f.fact_3(self.read_open(rows), 2.4e6)
        self.assertAlmostEqual(out["windows whose minimum is over min + q* + W"], 1 / 3)
        self.assertEqual(out["outcome"], "does not hold")

    def test_a_quarter_of_windows_exactly_is_not_more_than_a_quarter(self):
        rows = [cc(k * 50, rtt_ms=41) for k in range(600)] + [cc(30_000 + k * 50, rtt_ms=52) for k in range(200)]
        out = f.fact_3(self.read_open(rows), 2.4e6)
        self.assertEqual(out["windows whose minimum is over min + q* + W"], 0.25)
        self.assertEqual(out["outcome"], "between q* + W and 2 q* + W")

    def test_rows_without_in_flight_at_send_owe_fact_3(self):
        self.assertIn("owed", f.fact_3(self.read_open([cc(0, b13=True)]), 1e6))


class Opens(unittest.TestCase):
    def test_sessions_and_conns_join_an_open_by_the_clock_rule_and_the_hosts_offset(self):
        """A conn whose first row is 3 s after the open's start on the host's clock, 30 s ahead, is its; one 44 s after is no open's."""
        rows = [open_row(at=10_000.0)]
        ccs = [cc(0, unix_ms=10_033_000), cc(100, unix_ms=10_033_100), cc(0, conn=1, unix_ms=10_074_000)]
        got = f.per_open(rows, lines([path(0, 10_033_000)]), [], lines(ccs), "mobile", offset_s=30.0)
        self.assertEqual((len(got[0]["sessions"]), len(got[0]["conns"]), len(got[0]["conns"][0][0])), (1, 1, 2))
        self.assertIsNone(got[0]["void"])

    def test_rows_without_the_wall_clock_are_refused(self):
        with self.assertRaises(SystemExit):
            f.per_open([open_row()], [], [], lines([cc(0, b13=True)]), "mobile")

    def test_each_void_of_the_page(self):
        """Failed, no session, rows dropped, no CC rows, loss rows missing, Wi-Fi up on mobile, the address changed on Wi-Fi, hidden."""
        def why(o=None, ps=None, ccs=None, evs=(), link="mobile"):
            ps = [path(0, 10_001_000)] if ps is None else ps
            ccs = [cc(0, unix_ms=10_001_000)] if ccs is None else ccs
            return f.per_open([o or open_row()], lines(ps), lines(evs), lines(ccs), link)[0]["void"]
        self.assertIsNone(why())
        self.assertEqual(why(o=open_row(ok=False)), "failed")
        self.assertEqual(why(ps=[], ccs=[]), "no session in the clock rule's window")
        self.assertEqual(why(ps=[path(0, 10_001_000, dropped=1)]), "path rows dropped")
        self.assertEqual(why(ccs=[]), "no CC rows")
        self.assertEqual(why(ps=[path(0, 10_001_000, events=1)]), "loss rows missing")
        self.assertIsNone(why(ps=[path(0, 10_001_000, events=1)], evs=[event(50)]))
        self.assertEqual(why(o=open_row(deviceAfter={"wifi": True})), "Wi-Fi up on the mobile half")
        self.assertIsNone(why(o=open_row(deviceAfter={"wifi": True}), link="wifi"))
        self.assertEqual(why(ps=[path(0, 10_001_000), path(0, 10_001_250, t_ms=500, address=1)], link="wifi"), "the client's address changed")
        self.assertEqual(why(o=open_row(visibility="hidden")), "hidden at its end")


class Read(unittest.TestCase):
    def test_fact_1_withholds_the_estimate_where_the_rows_lost_differs_from_the_events_sum(self):
        good = {"conns": [([cc(0), cc(10, lost=1200, rtt_ms=30)], [event(41)])]}
        bad = {"conns": [([cc(0), cc(10, lost=1300, rtt_ms=30)], [event(41), event(80)])]}
        out = f.fact_1([good, bad])
        self.assertEqual((out["events"], out["upper bound"], out["estimate"], out["estimable events"]), (3, 2, 1, 1))
        self.assertEqual(out["opens with the estimate withheld (lost sums differ)"], 1)
        self.assertEqual(out["estimate's outcome"], "30 % or more, under 20 events")

    def test_the_command_reads_a_half_per_kind(self):
        """A fill and a read open, a loss each: the mix per kind, the loss rate per path row, the voids none, both kinds under 6 opens."""
        rows = [open_row("jump", at=10_000.0), open_row("read", at=10_040.0)]
        ps = [path(0, 10_001_000, sent=100), path(0, 10_001_250, t_ms=500, sent=300, lost=2, events=1),
              path(1, 10_041_000, sent=10, events=1)]
        ccs = [cc(0, unix_ms=10_001_000), cc(10, lost=1200, rtt_ms=30, unix_ms=10_001_010),
               cc(0, conn=1, unix_ms=10_041_000), cc(10, conn=1, lost=1200, rtt_ms=30, at_send=1200, unix_ms=10_041_010)]
        evs = [event(50), event(41, conn=1)]
        with tempfile.TemporaryDirectory() as d:
            names = {}
            for name, content in (("rows", lines(rows)), ("path", lines(ps)), ("loss", lines(evs)), ("cc", lines(ccs))):
                names[name] = os.path.join(d, name)
                with open(names[name], "w") as out:
                    out.write("\n".join(content) + "\n")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                f.main([names["rows"], "--path", names["path"], "--loss", names["loss"], "--cc", names["cc"], "--link", "mobile"])
        got = json.loads(out.getvalue())
        self.assertEqual((got["counted opens"], got["void opens"], got["counts, not shares"]), ({"fill": 1, "read": 1}, {}, ["fill", "read"]))
        self.assertEqual((got["fact 1, mix"]["fill"]["upper bound"], got["fact 1, mix"]["read"]["upper bound"]), (0, 1))
        self.assertEqual(got["fact 1, loss rate"]["fill"]["per path row, lost / sent"]["max"], 0.01)
        self.assertEqual(got["fact 2, falls and buffer"]["largest buffer, ms"], 10.0)


if __name__ == "__main__":
    unittest.main()
