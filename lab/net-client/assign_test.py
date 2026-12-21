#!/usr/bin/env python3
"""lab/net-client/assign.py: a check counts for an arm only when it ran wholly inside that arm's slot, clear of the margin."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import assign  # noqa: E402

SLOTS = [{"slot": 0, "block": 0, "arm": "A", "start": 10_000, "end": 70_000},
         {"slot": 1, "block": 0, "arm": "B", "start": 80_000, "end": 140_000},
         {"slot": 2, "block": 1, "arm": "B", "start": 150_000, "end": 210_000}]


def stamp(round_, t0, t1, drops=(3, 3)):
    return f"round={round_} arm=ts stamp t0={t0} t1={t1} rcvbuf_errors={drops[0]} {drops[1]} exit=0"


def test_a_check_inside_a_slot_takes_its_arm_and_one_near_or_across_a_switch_is_dropped():
    rows = assign.checks([
        "job 7", "region=westus cloud=azure image=x",
        stamp(0, 12_000, 30_000), 'round=0 arm=ts jump {"cell": "J1", "jumpMs": 410, "fillMs": 9000}',
        stamp(1, 30_500, 69_500),
        stamp(2, 60_000, 90_000, (3, 9)),
        stamp(3, 81_000, 139_000),
        stamp(4, 211_000, 230_000),
    ])
    placed = [assign.assigned(c, SLOTS, 1000) for c in rows]
    assert [p.get("arm") for p in placed] == ["A", None, None, "B", None], placed
    assert placed[0]["jump"]["jumpMs"] == 410 and (placed[0]["job"], placed[0]["region"]) == ("7", "westus")
    assert placed[1]["dropped"] == placed[2]["dropped"] == "within a slot's margin or across a switch"
    assert placed[4]["dropped"] == "outside every slot"
    assert placed[2]["rcvbuf_errors"] == 6 and placed[3]["slot"] == 1


def test_a_check_s_lines_stay_with_it_and_another_round_s_are_not_taken():
    rows = assign.checks([stamp(0, 12_000, 13_000), "round=0 arm=ts hosted, client ts: 24/24 received",
                          "round=1 arm=ts stray line", stamp(1, 14_000, 15_000)])
    assert [r["lines"] for r in rows] == [["hosted, client ts: 24/24 received"], []]


def test_the_command_reads_the_switch_log_and_the_rows_files_and_ignores_the_restore_line():
    with tempfile.TemporaryDirectory() as d:
        Path(d, "switch.jsonl").write_text("".join(json.dumps(s) + "\n" for s in SLOTS) + '{"restored": 220000}\n')
        Path(d, "rows.txt").write_text("\n".join([stamp(0, 13_000, 30_000), stamp(1, 152_000, 160_000)]) + "\n")
        r = subprocess.run([sys.executable, HERE / "assign.py", Path(d, "switch.jsonl"), Path(d, "rows.txt"), "--margin-ms", "2500"],
                           capture_output=True, text=True)
        assert r.returncode == 0, r
        assert [json.loads(line).get("arm") for line in r.stdout.splitlines()] == ["A", None], r.stdout
        assert r.stderr.strip() == "1 of 2 checks placed: A 1, B 0; 1 dropped", r.stderr


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
