#!/usr/bin/env python3
"""lab/fast-link/summary.py: each arm's visits are reported by their start, and P2 and P3 against both floors."""
import contextlib
import io
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import summary  # noqa: E402


def visit(arm, f0, f, drops=0):
    queues = [{"qdisc": "netem", "dropped": drops}, {"qdisc": "tbf", "dropped": drops}]
    return {"arm": arm, "kind": "plain", "F0": f0, "F": f, "counters": {"server->client": queues}}


def test_a_bimodal_arm_is_reported_by_start_not_only_by_its_median():
    """Two WT visits starting at 200 and 500 ms are reported apart, each with its F, F − F0, its F against the
    WebSocket's median, and the shaper's drops counted once, at tbf."""
    rows = [visit("WT", 200, 500, 3), visit("WT", 500, 850, 5), visit("WS", 450, 840), visit("WS", 450, 860)]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        found = summary.print_modes(rows)
    assert found["WT fast"] == (1, 500, 500, 500, 200, 300, 3), found
    assert found["WT slow"] == (1, 850, 850, 850, 500, 350, 5), found
    assert "| WT | fast | 1 | 500 (500–500) | 0.59 | 200 | 300 | 3 |" in out.getvalue(), out.getvalue()


def test_the_run_at_1000_40_is_read_by_start_and_against_both_floors():
    """On the counted rows at 1000 · 40, WT's five fast starts fill in a median 468 ms, and P2 is read against the
    floors from quinn's 240 000-B start (WT 513–533 ms) and, as registered, from 12 000 B (685–705 ms)."""
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(out):
        summary.main(Path(tmp), [Path(__file__).resolve().parent / "rows" / "1000-40-run-1.jsonl"])
    text = out.getvalue()
    assert "| WT | fast | 5 | 468 (445–539) | 0.55 | 182 | 280 | 0 |" in text, text
    assert "* **P2** refuted: WT 664 ms against 513–533" in text, text
    assert "* **P2 as registered** (QUIC from 12000 B) refuted: WT 664 ms against 685–705" in text, text


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
