#!/usr/bin/env python3
"""statusline_usage.py: the plan, the context and the cache on one line; whole snapshot files; the start load read once."""
import json, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import statusline_usage, usage, usage_test  # noqa: E402


def run(payload, snap):
    env = dict(os.environ, CLAUDE_USAGE_SNAPSHOT=snap)
    return subprocess.run([sys.executable, "-I", os.path.join(HERE, "statusline_usage.py")], input=json.dumps(payload),
                          capture_output=True, text=True, env=env, check=True).stdout.strip()


def limits(week, five):
    return {"rate_limits": {"seven_day": {"used_percentage": week, "resets_at": 1765843200},
                            "five_hour": {"used_percentage": five, "resets_at": 1765760000}}}


def full(transcript, total=142000, **cache):
    pc = {"warm": True, "caching_observed": True, "ttl": "1h", "expires_at": int(time.time()) + 52 * 60 + 20,
          "requests": 40, "misses": 2, "hit_ratio": 0.9612, "miss_causes": {"tools_changed": 1, "ttl_expired_5m": 1},
          "last_miss_cause": {"causes": ["ttl_expired_5m"]}}
    pc.update(cache)
    return dict(limits(11.2, 5.0), session_id="s-1", transcript_path=transcript, prompt_cache=pc,
                context_window={"total_input_tokens": total, "context_window_size": 1000000, "used_percentage": 14})


def test_snapshot():
    with tempfile.TemporaryDirectory() as d:
        snap = os.path.join(d, "s.json")
        assert run(limits(41.96, 12.0), snap) == "7d 42% · 5h 12%"
        assert run(limits(43.0, 15.5), snap) == "7d 43% · 5h 16%"
        s = json.load(open(snap))
        assert (s["seven_day_pct"], s["five_hour_pct"], s["seven_day_resets_at"]) == (43.0, 15.5, 1765843200), s
        assert not os.path.exists(snap + ".tmp")


def test_time_into_each_window():
    """The line says how far into each window it is: 1h45m of 5 hours, day 2 of 7; a past reset shows nothing."""
    now = time.time()
    p = {"rate_limits": {"seven_day": {"used_percentage": 13, "resets_at": now + 5 * 86400 + 3600},
                         "five_hour": {"used_percentage": 21, "resets_at": now + 3 * 3600 + 15 * 60 + 30}}}
    with tempfile.TemporaryDirectory() as d:
        assert run(p, os.path.join(d, "s.json")) == "7d 13% (day 2/7) · 5h 21% (1h44m/5h)"
        p["rate_limits"]["five_hour"]["resets_at"] = now + 5 * 3600 - 30
        p["rate_limits"]["seven_day"]["resets_at"] = now + 60
        assert run(p, os.path.join(d, "s.json")) == "7d 13% (day 7/7) · 5h 21% (0h00m/5h)"


def test_no_limits():
    with tempfile.TemporaryDirectory() as d:
        snap = os.path.join(d, "s.json")
        assert run({"model": {"display_name": "Opus"}}, snap) == "plan limits: n/a"
        assert os.listdir(d) == []


def test_context_and_cache():
    """The brief's example line, from the reference's fields; the session snapshot carries prompt_cache whole."""
    with tempfile.TemporaryDirectory() as d:
        snap, t = os.path.join(d, "s.json"), usage_test.build(d)
        p = full(t)
        assert run(p, snap) == "7d 11% · 5h 5% · ctx 142k/1M (start 20k) · cache warm 52m, 96%, 2 misses"
        s = json.load(open(os.path.join(d, "s-s-1.json")))
        assert (s["session_id"], s["start_load"], s["prompt_cache"]) == ("s-1", 20003, p["prompt_cache"]), s
        assert run(full(t, misses=1, warm=False, expires_at=None, hit_ratio=None), snap).endswith("cache cold, 1 miss")


def test_early_in_a_session():
    """Before the first response: no prompt_cache, a zero context, null percentages; nothing shown or kept for them."""
    with tempfile.TemporaryDirectory() as d:
        snap, t = os.path.join(d, "s.json"), os.path.join(d, "t.jsonl")
        open(t, "w").write(json.dumps({"type": "user", "message": {"content": "go"}}) + "\n")
        p = {"session_id": "s-1", "transcript_path": t, "rate_limits": None,
             "context_window": {"total_input_tokens": 0, "context_window_size": 200000, "used_percentage": None,
                                "current_usage": None}}
        assert run(p, snap) == "plan limits: n/a"
        assert os.listdir(d) == ["t.jsonl"], os.listdir(d)
        p["transcript_path"] = os.path.join(d, "missing.jsonl")
        p["context_window"]["total_input_tokens"] = 9000
        assert run(p, snap) == "plan limits: n/a · ctx 9k/200k"


def test_start_load_read_once_and_after_compact():
    """Kept from the first reading: a later transcript does not move it, and a compaction's smaller context shows."""
    with tempfile.TemporaryDirectory() as d:
        snap, t = os.path.join(d, "s.json"), usage_test.build(d)
        run(full(t), snap)
        open(t, "w").write(json.dumps(usage_test.entry("2026-12-14T11:00:00Z", "Z", 1, w1h=90000)) + "\n")
        assert "ctx 31k/1M (start 20k)" in run(full(t, total=31000), snap)


def test_start_load_as_usage_computes_it():
    """The status line's start load is usage.py's: hand-built transcripts (one opening with a subagent's and a synthetic request) and both recorded ones."""
    with tempfile.TemporaryDirectory() as d:
        side_first = os.path.join(d, "side-first.jsonl")
        with open(side_first, "w") as f:
            for e in (usage_test.entry("2026-12-14T09:59:00Z", "S", 5, w5m=7000, side=True),
                      usage_test.entry("2026-12-14T09:59:30Z", "Y", 5, inp=9, model="<synthetic>"),
                      usage_test.entry("2026-12-14T10:00:00Z", "A", 5, w1h=30000, inp=4)):
                f.write(json.dumps(e) + "\n")
        paths = [usage_test.build(d), side_first] + [os.path.join(HERE, "usage_fixture", f) for f in ("interactive.jsonl", "print.jsonl")]
        for p in paths:
            want = usage.summarize([p])["start_load"]
            assert want and statusline_usage.start_load(p) == want, (p, want, statusline_usage.start_load(p))


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
