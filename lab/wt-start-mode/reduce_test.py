#!/usr/bin/env python3
"""reduce.py and split.py on a made-up visit whose every step is known."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import reduce  # noqa: E402
import shaper_drops  # noqa: E402
import split  # noqa: E402

TYPES = ["QUIC_SESSION_WEBTRANSPORT_CLIENT_ALIVE", "QUIC_SESSION_PACKET_SENT", "QUIC_SESSION_PACKET_RECEIVED",
         "QUIC_SESSION_HANDSHAKE_DONE_FRAME_RECEIVED", "QUIC_SESSION_WEBTRANSPORT_SESSION_READY",
         "QUIC_SESSION_STREAM_FRAME_SENT", "QUIC_SESSION_STREAM_FRAME_RECEIVED", "QUIC_SESSION_ACK_FRAME_SENT",
         "QUIC_SESSION_STREAMS_BLOCKED_FRAME_RECEIVED", "QUIC_SESSION_WINDOW_UPDATE_FRAME_SENT"]
T0 = 10_000


def ev(t, name, phase=0, **params):
    return {"time": str(T0 + t), "type": TYPES.index(name), "phase": phase, "params": params}


def visit(dir, resent_at=None, truncated=False):
    events = [
        ev(-10, TYPES[0], phase=2),
        ev(0, TYPES[0], phase=1),
        ev(1, TYPES[1], transmission_type="NOT_RETRANSMISSION", encryption_level="ENCRYPTION_INITIAL", size=1250),
        ev(41, TYPES[2], size=1200),
        ev(74, TYPES[2], size=100),
        ev(82, TYPES[3]),
        ev(83, TYPES[4]),
        ev(80, TYPES[5], stream_id=2, offset=0, length=9, fin=False),
        ev(83, TYPES[5], stream_id=0, offset=0, length=40, fin=False),
        ev(60, TYPES[6], stream_id=3, offset=0, length=25, fin=False),
        ev(125, TYPES[6], stream_id=4, offset=0, length=9, fin=False),
        ev(130, TYPES[2], size=1400),
        ev(131, TYPES[6], stream_id=15, offset=0, length=1300, fin=False),
        ev(140, TYPES[7], missing_packets=[]),
        ev(150, TYPES[7], missing_packets=[7]),
        ev(160, TYPES[8]),
        ev(170, TYPES[9]),
        ev(400, TYPES[8]),
        ev(470, TYPES[2], size=1400),
    ]
    if resent_at is not None:
        events.insert(2, ev(resent_at, TYPES[1], transmission_type="PTO_RETRANSMISSION", encryption_level="ENCRYPTION_INITIAL"))
    netlog = json.dumps({"constants": {"logEventTypes": {n: i for i, n in enumerate(TYPES)}}, "events": events})
    if truncated:
        netlog = netlog[: netlog.rindex("]")] + ","
    (dir / "netlog.json").write_text(netlog)
    start_ns = (T0 + 21) * 1_000_000
    cc = [
        {"start_ns": start_ns, "t_us": 40_000, "window": 241_000, "in_flight": 0, "delivered": 1_000, "lost": 0,
         "srtt_us": 333_000, "latest_us": 40_000, "mode": "Startup"},
        {"start_ns": start_ns, "t_us": 60_000, "window": 5_304, "in_flight": 9, "delivered": 30_000, "lost": 0,
         "srtt_us": 41_000, "latest_us": 41_000, "mode": "ProbeRtt"},
        {"start_ns": start_ns, "t_us": 100_000, "window": 999_999, "in_flight": 9, "delivered": 300_000, "lost": 0,
         "srtt_us": 41_000, "latest_us": 41_000, "mode": "ProbeRtt"},
        {"start_ns": start_ns, "t_us": 200_000, "window": 300_000, "in_flight": 9, "delivered": 900_000, "lost": 1_200,
         "srtt_us": 41_000, "latest_us": 160_000, "mode": "Startup"},
        {"start_ns": start_ns, "t_us": 900_000, "window": 900_000, "in_flight": 0, "delivered": 9_000_000, "lost": 1_200,
         "srtt_us": 42_000, "latest_us": 500_000, "mode": "ProbeBw"},
    ]
    (dir / "cc.jsonl").write_text("".join(json.dumps(r) + "\n" for r in cc))
    path = [{"closed": False, "lost_packets": 0}, {"closed": True, "rtt_us": 41_000, "min_rtt_us": 40_000, "cwnd": 9,
             "congestion_events": 1, "lost_packets": 1, "sent_packets": 99, "current_mtu": 1452}]
    (dir / "path.jsonl").write_text("".join(json.dumps(r) + "\n" for r in path))
    return reduce.reduce(dir / "netlog.json", dir / "cc.jsonl", dir / "path.jsonl", 800_000)


class Reduce(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())

    def test_the_client_steps_are_read_from_the_webtransport_client_s_creation(self):
        """Each step is its first event's time less the client's creation; media, the first server uni past HTTP/3's control."""
        c = visit(self.dir)["client"]
        self.assertEqual((c["firstSent"], c["firstReceived"], c["handshakeDone"], c["ready"]), (1, 41, 82, 83))
        self.assertEqual(c["askSent"], 83)
        self.assertEqual(c["firstMedia"], 131)

    def test_resent_packets_gap_acks_blocked_frames_and_window_updates_are_counted(self):
        """A timer's resend is listed with its time; an ACK naming a missing packet, a BLOCKED frame and an update count."""
        c = visit(self.dir, resent_at=301)["client"]
        self.assertEqual(c["resent"], [{"t": 301, "level": "ENCRYPTION_INITIAL", "type": "PTO_RETRANSMISSION"}])
        self.assertEqual((c["acksWithGaps"], c["firstAckWithGap"]), (1, 150))
        self.assertEqual((c["blockedReceived"], c["firstBlocked"]), (["QUIC_SESSION_STREAMS_BLOCKED_FRAME_RECEIVED"], 160))
        self.assertEqual((c["windowUpdatesSent"], c["firstWindowUpdate"]), (1, 170))

    def test_received_bytes_fall_in_25_ms_bins_and_the_largest_silence_is_found(self):
        """1 200 B at 41 ms is bin 1, 100 B at 74 ms bin 2, 1 400 B at 130 ms bin 5; the silence is 130 → 470 ms."""
        c = visit(self.dir)["client"]
        bins = c["receivedBytesPer25ms"]
        self.assertEqual((bins[1], bins[2], bins[3], bins[5], bins[18]), (1200, 100, 0, 1400, 1400))
        self.assertEqual(c["largestReceiveGap"], {"ms": 340, "from": 130})

    def test_the_server_s_trace_lands_on_the_client_s_clock(self):
        """The connection starts 21 ms after the client's creation; frame 0 is the first row past its bytes."""
        s = visit(self.dir)["server"]
        self.assertEqual(s["connectionStart"], 21)
        self.assertEqual(s["firstAck"]["t"], 61)
        self.assertEqual(s["atFrame0"]["t"], 221)
        self.assertEqual(s["atFrame0"]["lost"], 1_200)
        self.assertEqual(s["largestSampleMsBeforeFrame0"], 160)
        self.assertEqual(s["path"]["lost_packets"], 1)

    def test_the_time_at_a_small_window_counts_from_the_data_s_start_to_frame_0(self):
        """Below 1 MB from 60 to 200 ms, frame 0's row; the row before the data started is not counted."""
        self.assertEqual(visit(self.dir)["server"]["smallWindowMsBeforeFrame0"], 140)

    def test_bbr_s_modes_to_frame_0_are_listed_once_each_in_their_first_order(self):
        """Startup, ProbeRtt, Startup again to frame 0's row: two modes; ProbeBw after frame 0 is not one."""
        self.assertEqual(visit(self.dir)["server"]["modesToFrame0"], ["Startup", "ProbeRtt"])

    def test_without_a_net_log_the_server_lands_on_the_driver_s_clock(self):
        """No net log: the connection's start is read from the visit's own CLOCK_MONOTONIC time."""
        visit(self.dir)
        (self.dir / "netlog.json").unlink()
        r = reduce.reduce(self.dir / "netlog.json", self.dir / "cc.jsonl", self.dir / "path.jsonl", 800_000, T0 + 15)
        self.assertEqual((r["client"], r["server"]["connectionStart"]), ({}, 6))

    def test_a_net_log_cut_at_the_browser_s_end_still_reads(self):
        """A net log without its closing brackets reads the same."""
        self.assertEqual(visit(self.dir, truncated=True)["client"]["ready"], 83)


class Split(unittest.TestCase):
    def test_each_signature_marks_its_own_visit(self):
        """(a) a sample ≥ 150 ms, (b) an early resend or a connection ≥ 100 ms late, (c) a BLOCKED frame before frame 0
        or media ≥ 150 ms after ready, (d) a drop or lost bytes,
        (e) ≥ 150 ms at a window under 1 MB before frame 0."""
        start = visit(Path(tempfile.mkdtemp()), resent_at=60)
        row = {"counters": {"server->client": [{"dropped": 0}]}, "F0": 500}
        self.assertEqual(split.signature({"start": start, "row": row}), {"a": True, "b": True, "c": True, "d": True, "e": False})
        row["F0"] = 160
        start["server"]["atFrame0"]["lost"] = 0
        start["server"]["largestSampleMsBeforeFrame0"] = 150
        start["client"]["resent"] = []
        start["server"]["connectionStart"] = start["client"]["firstSent"] + 100
        self.assertEqual(split.signature({"start": start, "row": row}), {"a": True, "b": True, "c": False, "d": False, "e": False})
        row["counters"]["server->client"][0]["dropped"] = 1
        self.assertTrue(split.signature({"start": start, "row": row})["d"])
        row["counters"]["server->client"][0]["dropped"] = 0
        start["server"]["connectionStart"] = start["client"]["firstSent"] + 99
        start["server"]["largestSampleMsBeforeFrame0"] = 149
        start["client"]["resent"] = []
        start["server"]["firstAck"]["t"] = start["server"]["connectionStart"] + 150
        self.assertTrue(split.signature({"start": start, "row": row})["b"])
        start["server"]["firstAck"]["t"] = start["server"]["connectionStart"] + 149
        start["server"]["smallWindowMsBeforeFrame0"] = 150
        self.assertTrue(split.signature({"start": start, "row": row})["e"])
        start["server"]["smallWindowMsBeforeFrame0"] = 149
        start["client"]["firstMedia"] = start["client"]["ready"] + 150
        self.assertTrue(split.signature({"start": start, "row": row})["c"])
        start["client"]["firstMedia"] = start["client"]["ready"] + 149
        start["server"]["atFrame0"]["lost"] = 0
        self.assertEqual(split.signature({"start": start, "row": row}), {"a": False, "b": False, "c": False, "d": False, "e": False})

    def test_each_arm_counts_its_visits_through_probe_rtt_and_probe_bw_and_its_mode_at_frame_0(self):
        """WT met ProbeRtt twice and reached ProbeBw once before frame 0; WTs met neither and was in Startup; a jump's
        time is not a plain fill's."""
        server = lambda modes: {"modesToFrame0": modes, "atFrame0": {"mode": modes[-1]}}
        rows = [{"arm": "WT", "kind": "plain", "F": 800, "start": {"server": server(["Startup", "ProbeRtt", "ProbeBw"])}},
                {"arm": "WT", "kind": "jump", "F": 900, "start": {"server": server(["Startup", "ProbeRtt"])}},
                {"arm": "WTs", "kind": "plain", "F": 470, "start": {"server": server(["Startup"])}},
                {"arm": "WTs", "kind": "jump", "F": 9_000, "start": {"server": server(["Startup"])}}]
        lines = split.arm_modes(rows).splitlines()
        self.assertIn("| WT | 2 | 2 | 1 | ProbeBw 1, ProbeRtt 1 | 800 | 0 | 0, None |", lines)
        self.assertIn("| WTs | 2 | 0 | 0 | Startup 2 | 470 | 0 | 0, None |", lines)


class ShaperDrops(unittest.TestCase):
    def test_a_drop_reads_against_the_sends_before_the_counters_read(self):
        """quinn's packets past the counters' read are not charged to the shaper: two sends of 24 dropped, 48 never
        crossed, 24 a send, though 100 more left after the page's end."""
        row = {"arm": "WT", "dial": 1_000, "end": 500,
               "counters": {"server->client": [{"packets": 952, "dropped": 2}, {"packets": 952, "dropped": 2}]}}
        samples = [{"unix_ms": 1_450, "sent_packets": 1_000, "lost_packets": 48},
                   {"unix_ms": 1_550, "sent_packets": 1_100, "lost_packets": 48}]
        v = shaper_drops.visit(row, samples)
        self.assertEqual((v["sends_dropped"], v["never_crossed"], v["per_send"], v["lost"]), (2, 48, 24, 48))
        self.assertIn("| 0 | 0 |", shaper_drops.table([v]))


if __name__ == "__main__":
    unittest.main()
