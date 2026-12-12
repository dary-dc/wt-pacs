#!/usr/bin/env python3
"""lab/bbr-host-three/read.py: each check's reading by its cell, the rule's words, and a session's totals from kept rows."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import read  # noqa: E402


def check(lines, exit="0", jump=None):
    return {"arm": "B", "block": 0, "exit": exit, "lines": lines, **({"jump": jump} if jump else {})}


def test_each_cell_reads_its_own_number():
    assert read.reading(check([], jump={"cell": "J1", "jumpMs": 900, "fillMs": 5000})) == ("J1", 900)
    assert read.reading(check([], jump={"cell": "F", "fillMs": 5000})) == ("F", 5000)
    assert read.reading(check(["tcp cell=FT goodput_mbps=12.50 from=1 to=2"], jump={"cell": "F", "fillMs": 7000})) == ("FT", 7000)
    assert read.reading(check(["tcp cell=T goodput_mbps=30.00 from=1 to=2"])) == ("T", 30.0)
    assert read.flow_beside(check(["tcp cell=FT goodput_mbps=12.50 from=1 to=2"], jump={"cell": "F", "fillMs": 7000})) == 12.5
    assert read.reading(check(["tcp cell=T goodput_mbps=none from=1 to=2"])) is None
    assert read.reading(check([], exit="1", jump={"cell": "J1", "jumpMs": 900})) is None
    assert read.reading({k: v for k, v in check([], jump={"cell": "J1", "jumpMs": 900}).items() if k != "arm"}) is None


def test_decided_needs_the_interval_off_one_and_the_guard():
    assert read.verdict(1.30, 1.10, 1.50) == "worse"
    assert read.verdict(0.70, 0.50, 0.90) == "better"
    assert read.verdict(1.05, 1.01, 1.09) == "not decided"
    assert read.verdict(1.30, 0.95, 1.60) == "not decided"
    assert read.noisy([(0, 100), (0, 110), (1, 200)]) and not read.noisy([(0, 100), (1, 140)])


def test_a_visit_sums_the_sessions_that_started_within_its_check():
    with tempfile.TemporaryDirectory() as d:
        Path(d, "slot-000-AR").mkdir()
        row = {"closed": False, "cwnd": 900, "sent_bytes": 1, "lost_bytes": 0, "lost_packets": 0, "congestion_events": 0, "unix_ms": 1, "t_ms": 0}
        rows = [{**row, "session_id": 7},
                {**row, "session_id": 7, "closed": True, "cwnd": 300, "sent_bytes": 8_000_000, "lost_bytes": 2_000_000,
                 "lost_packets": 1500, "congestion_events": 4, "unix_ms": 25_000, "t_ms": 23_000},
                {**row, "session_id": 8, "closed": True, "cwnd": 100, "sent_bytes": 10_000, "unix_ms": 1_200, "t_ms": 700},
                {**row, "session_id": 9, "closed": True, "cwnd": 100, "sent_bytes": 10_000, "unix_ms": 99_000, "t_ms": 1_000}]
        Path(d, "slot-000-AR", "server.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        placed = [{**check([], jump={"cell": "J1", "jumpMs": 900}), "arm": "AR", "t0": 1_000, "t1": 3_000}]
        assert read.visits(placed, d) == {
            ("AR", "J1"): [{"arm": "AR", "cell": "J1", "sent": 8_010_000, "lost": 2_000_000, "lost_packets": 1500, "events": 4, "widest": 900, "sessions": 2}],
            ("AR", None): [{"at": 98_000, "sent": 10_000, "lost": 0, "lost_packets": 0, "events": 0, "widest": 100}]}

if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("read: ok")
