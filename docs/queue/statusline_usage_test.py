#!/usr/bin/env python3
"""statusline_usage.py: writes the latest reading as a whole file, and writes nothing without plan limits."""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def run(payload, snap):
    env = dict(os.environ, CLAUDE_USAGE_SNAPSHOT=snap)
    return subprocess.run([sys.executable, "-I", os.path.join(HERE, "statusline_usage.py")], input=json.dumps(payload),
                          capture_output=True, text=True, env=env, check=True).stdout.strip()


def limits(week, five):
    return {"rate_limits": {"seven_day": {"used_percentage": week, "resets_at": 1765843200},
                            "five_hour": {"used_percentage": five, "resets_at": 1765760000}}}


def test_snapshot():
    with tempfile.TemporaryDirectory() as d:
        snap = os.path.join(d, "s.json")
        assert run(limits(41.96, 12.0), snap) == "7d 42% · 5h 12%"
        assert run(limits(43.0, 15.5), snap) == "7d 43% · 5h 16%"
        s = json.load(open(snap))
        assert (s["seven_day_pct"], s["five_hour_pct"], s["seven_day_resets_at"]) == (43.0, 15.5, 1765843200), s
        assert not os.path.exists(snap + ".tmp")


def test_no_limits():
    with tempfile.TemporaryDirectory() as d:
        snap = os.path.join(d, "s.json")
        assert run({"model": {"display_name": "Opus"}}, snap) == "plan limits: n/a"
        assert not os.path.exists(snap)


if __name__ == "__main__":
    test_snapshot()
    test_no_limits()
    print("ok")
