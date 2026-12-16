#!/usr/bin/env python3
"""usage.py against a hand-built transcript whose every total is worked out below."""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import usage  # noqa: E402


def entry(t, req, out, read=0, w1h=0, w5m=0, inp=0, model="claude-opus-5-5", side=False):
    return {"type": "assistant", "timestamp": t, "requestId": req, "isSidechain": side,
            "message": {"id": "msg_" + req, "model": model, "usage": {
                "input_tokens": inp, "cache_read_input_tokens": read,
                "cache_creation_input_tokens": w1h + w5m,
                "cache_creation": {"ephemeral_1h_input_tokens": w1h, "ephemeral_5m_input_tokens": w5m},
                "output_tokens": out}}}


def build(d):
    main = [
        entry("2026-12-14T10:00:00Z", "A", 10, w1h=20000, inp=3),
        entry("2026-12-14T10:00:01Z", "A", 100, w1h=20000, inp=3),  # same request, streamed: counted once, last output
        entry("2026-12-14T10:00:30Z", "B", 50, read=20000, w1h=1500),
        {"type": "assistant", "timestamp": "2026-12-14T10:00:31Z",
         "message": {"model": "<synthetic>", "usage": {"input_tokens": 0, "output_tokens": 0}}},
        entry("2026-12-14T10:40:00Z", "C", 30, w1h=22000),  # 39.5 min idle: the cache was gone, a miss
        {"type": "system", "subtype": "compact_boundary", "timestamp": "2026-12-14T10:41:00Z"},
        entry("2026-12-14T10:42:00Z", "D", 20, read=3000, w1h=1000),  # after a compaction: not a miss
    ]
    p = os.path.join(d, "s1.jsonl")
    with open(p, "w") as f:
        f.write("not json\n")
        f.writelines(json.dumps(e) + "\n" for e in main)
    os.makedirs(os.path.join(d, "s1", "subagents"))
    with open(os.path.join(d, "s1", "subagents", "agent-x.jsonl"), "w") as f:
        f.write(json.dumps(entry("2026-12-14T10:01:00Z", "S", 200, w5m=5000, model="claude-sonnet-5-5")) + "\n")
    return p


def test_totals():
    """Streamed lines count once, synthetic lines and a compaction's rebuild are not misses, a subagent file is side work, and list cost is priced per model."""
    with tempfile.TemporaryDirectory() as d:
        p = build(d)
        s = usage.summarize([p, os.path.join(d, "s1", "subagents", "agent-x.jsonl")])
    assert s["requests"] == 5 and s["side_requests"] == 1, s
    assert (s["read"], s["w1h"], s["w5m"], s["input"], s["out"]) == (23000, 44500, 5000, 3, 400), s
    assert s["peak_context"] == 22000, s
    assert s["start_load"] == 20003, s  # request A: 3 input + 20 000 written; the subagent's request is not the start
    assert [(m["cause"], m["rewrote"], m["idle_s"]) for m in s["misses"]] == [("idle>5m", 22000, 2370)], s["misses"]
    assert s["idle_over_5m"] == 1 and s["compactions"] == 1, s
    # A 0.162012 + B 0.017 + C 0.1766 + D 0.009 + S 0.0145
    assert s["usd_list"] == 0.3791, s["usd_list"]
    assert s["models"] == ["claude-opus-5-5", "claude-sonnet-5-5"]


def test_cli_line():
    """The command line finds the subagent files next to the transcript and prints one status-file line."""
    with tempfile.TemporaryDirectory() as d:
        p = build(d)
        out = subprocess.run([sys.executable, "-I", os.path.join(HERE, "usage.py"), p],
                             capture_output=True, text=True, check=True).stdout.strip()
    assert out.startswith("usage: 5 requests (1 subagent), read 23k, write 5k 5m + 44k 1h"), out
    assert "start load 20k, peak context 22k, 1 misses (22k rewritten)" in out and "~$0.38 at list price" in out and out.endswith("2026-12-14 10:42 UTC"), out


FIXTURE = os.path.join(HERE, "usage_fixture")  # real transcripts of Claude Code 2.1.348, content scrubbed (docs/design/worker-usage.md §8)


def test_real_print_session():
    """A real `claude -p --output-format json` run with a subagent: the sums equal the run's own modelUsage, to the token."""
    s = usage.summarize(usage.with_subagents(os.path.join(FIXTURE, "print.jsonl")))
    assert (s["input"], s["read"], s["w5m"], s["w1h"], s["out"]) == (12, 104222, 15589, 9934, 594), s
    assert (s["requests"], s["side_requests"], s["start_load"]) == (6, 2, 24435), s
    assert abs(s["usd_list"] - 0.1901894) < 1e-4, s["usd_list"]  # the run's total_cost_usd


def test_real_streamed_session():
    """A real interactive cloud session writes one line per content block, each repeating its request's usage: 13 requests,
    not 20. Its large writes are new tool output on a prefix read whole, so none is a miss."""
    s = usage.summarize([os.path.join(FIXTURE, "interactive.jsonl")])
    assert (s["requests"], s["input"], s["read"], s["w1h"], s["out"]) == (13, 29, 1227041, 64878, 2715), s
    assert s["misses"] == [] and max(r["w1h"] for r in usage.requests(os.path.join(FIXTURE, "interactive.jsonl"))[0]) > 10000


if __name__ == "__main__":
    test_totals()
    test_cli_line()
    test_real_print_session()
    test_real_streamed_session()
    print("ok")
