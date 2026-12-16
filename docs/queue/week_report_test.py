#!/usr/bin/env python3
"""week_report.py: the baseline column reproduced from the ledger; records not on account max left out and named."""
import json, os, re, subprocess, sys, tempfile
from datetime import timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import week_report as wr  # noqa: E402

BASELINE = os.path.join(HERE, "usage", "week-2026-12-21.md")
ARGS = ["--ledger", "da543e44f", "--lines", "600b96832", "--since", "2026-12-10 14:30", "--until", "2026-12-12 20:31",
        "--allowance", os.path.join(HERE, "usage", "fixture", "allowance-baseline.jsonl")]
ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")


def table(text, column):
    section = text.split("## Core measures")[1].split("\n## ")[0]
    rows = [line.split(" | ") for line in section.splitlines() if line.startswith("| ") and "---" not in line]
    return {r[0][2:]: r[column] for r in rows[1:]}


def tokens(cell):
    return set(re.findall(r"\d+(?:[ :\-]\d+)*(?:\.\d+)?", cell)), set(re.findall(wr.ROW, cell))


def test_baseline_reproduced():
    """Every baseline measure: the same numbers and row names, both ways, from the script on the baseline period."""
    if subprocess.run(["git", "cat-file", "-e", "da543e44f~900"], capture_output=True).returncode:
        sys.exit("week_report_test.py: needs the ledger's history (git fetch --unshallow origin)")
    out = subprocess.run([sys.executable, "-I", os.path.join(HERE, "week_report.py"), *ARGS],
                         capture_output=True, text=True, check=True).stdout
    baseline, got = table(open(BASELINE).read(), 1), table(out, 1)
    assert len(baseline) == 18, len(baseline)
    for measure, cell in baseline.items():
        assert measure in got, f"missing: {measure}"
        assert tokens(cell) == tokens(got[measure]), f"{measure}:\n  baseline {cell}\n  script   {got[measure]}"


def record(account, sid, usd):
    r = {"input": 4, "read": 76459, "w5m": 0, "w1h": 61995, "out": 354, "requests": 2, "start_load": 52798,
         "misses": [{"cause": "prefix changed", "rewrote": 45077}], "usd_list": usd, "models": ["claude-sonnet-5-5"],
         "first": "2026-12-16T00:31:13.914Z", "session_id": sid, "branch": "claude/work-ledger",
         "remote_session": f"cse_{sid}"}
    if account:
        r["account"] = account
    return r


def test_records_not_max_left_out_and_named():
    """A record with account pro, or none, is out of every number and named; the max one is in."""
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "sessions", "2026-12-16"))
        for account, sid, usd in [("max", "m1", 0.25), ("pro", "p1", 9.0), (None, "n1", 8.0)]:
            with open(os.path.join(d, "sessions", "2026-12-16", f"{sid}.json"), "w") as f:
                json.dump(record(account, sid, usd), f)
        for cmd in (["init", "-q", "-b", "usage"], ["add", "."], ["commit", "-qm", "r"]):
            subprocess.run(["git", *cmd], cwd=d, env=ENV, check=True)
        cwd = os.getcwd()
        os.chdir(d)
        try:
            kept, left_out = wr.load_records("usage", wr.utc("2026-12-15 04:00"), wr.utc("2026-12-21 23:59"))
        finally:
            os.chdir(cwd)
    assert [r["session_id"] for r in kept] == ["m1"]
    text = "\n".join(wr.records_section(kept, left_out, []))
    assert "`p1` (pro)" in text and "`n1` (none)" in text, text
    expensive = text[text.index("Ten most expensive"):]
    assert "cse_m1" in expensive and "p1" not in expensive and "n1" not in expensive, expensive
    assert "| claude-sonnet-5-5 | 1 |" in text, text
    assert wr.sessions_started(kept).startswith("1 with a record"), wr.sessions_started(kept)


def test_diagnosed_miss_causes_summed():
    """Claude Code's miss causes from each record's prompt_cache, summed by cause; a record without them counted out."""
    a, b, c = record("max", "a", 1.0), record("max", "b", 1.0), record("max", "c", 1.0)
    a["prompt_cache"] = {"misses": 3, "miss_causes": {"tools_changed": 2, "ttl_expired_5m": 1}}
    b["prompt_cache"] = {"misses": 1, "miss_causes": {"ttl_expired_5m": 1}}
    text = "\n".join(wr.records_section([a, b, c], [], []))
    assert "(2 of 3 records carry the cache figures): tools_changed 2, ttl_expired_5m 2." in text, text


def test_claims_resume_or_duplicate():
    """A re-claim after `blocked` or 60 minutes of silence is a resume; one within the hour is a duplicate."""
    t0 = wr.utc("2026-12-11 12:00")
    claim = lambda m: (t0 + timedelta(minutes=m), "ROW-A: claim")
    assert wr.claims([claim(0), claim(10)], []).startswith("1."), wr.claims([claim(0), claim(10)], [])
    blocked = [(t0 + timedelta(minutes=5), "ROW-A", "blocked")]
    assert wr.claims([claim(0), claim(10)], blocked).startswith("0."), wr.claims([claim(0), claim(10)], blocked)
    assert wr.claims([claim(0), claim(61)], []).startswith("0.")
    beat = (t0 + timedelta(minutes=30), "ROW-A: heartbeat")
    assert wr.claims([claim(0), beat, claim(61)], []).startswith("1.")
    assert "ROW-A's second" in wr.claims([claim(0), (t0, "ROW-A: claim time as stamped")], [])


def test_allowance_per_work_row():
    """Computed only when the period starts at the weekly reset of its last reading."""
    reading = [{"time": "2026-12-21T20:00Z", "seven_day": 0.6, "five_hour": 0.1, "resets_at": "2026-12-22T04:00Z"}]
    assert wr.allowance_per_work_row(reading, wr.utc("2026-12-15 04:00"), ["A"] * 20) == "3.00% (60% / 20)"
    assert wr.allowance_per_work_row(reading, wr.utc("2026-12-15 00:00"), ["A"] * 20).startswith("—")


def test_done_log_both_time_formats():
    """`DONE.log` lines stamped `YYYY-MM-DD HH:MM UTC` and `YYYY-MM-DDTHH:MMZ` are both read; an unreadable one stops the run."""
    text = "2026-12-16 01:31 UTC ROW-A done\n2026-12-16T01:45Z ROW-B done\n2026-12-14T09:00Z ROW-C done\n"
    git, wr.git = wr.git, lambda *a: text
    try:
        got = wr.done_log("L", wr.utc("2026-12-15 04:00"), wr.utc("2026-12-21 23:59"))
        assert [(r, s) for _, r, s in got] == [("ROW-A", "done"), ("ROW-B", "done")], got
        wr.git = lambda *a: "16 Dec ROW-D done\n"
        try:
            wr.done_log("L", wr.utc("2026-12-15 04:00"), wr.utc("2026-12-21 23:59"))
            assert False, "an unreadable line was dropped"
        except SystemExit as e:
            assert "ROW-D" in str(e), e
    finally:
        wr.git = git


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
