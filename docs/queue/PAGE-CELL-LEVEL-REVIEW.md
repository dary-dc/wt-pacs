state: started
started: 2026-12-06 15:37 UTC
heartbeat: 2026-12-06 15:39 UTC
by: nittmS5v
outputs: findings here (blind review; this session ran none of PAGE-CELL-LEVEL)
## Resume
2026-12-06 15:39 UTC: every ratio of §11 re-derived from the rows (one-frame and four-view, RTT-adjusted and raw: all match); summary.mjs
reproduces both committed summaries; two mutants of summary.mjs killed (void kept: n=10 at 50 Mbit/s against 9; pairing shifted:
ranges change). Finding: §11's "W fits D, L does not" charges L with a ~0.2 s fixed cost W carries too (W 0.21/0.20/0.23 s over D);
net of it L's excess is +0.40/+0.05/-0.02 s, so the "grows with the rate" support fails and design.md states the theory as the cause.
Next: fix that blocker on claude/page-cell-level (docs only), then the result here.
