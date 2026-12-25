state: started
started: 2026-12-25 20:45 UTC
heartbeat: 2026-12-25 20:53 UTC
by: 6YKp47rr
outputs: (none yet)

## Plan

Decided: a blind review of `claude/native-transport-arms` (PR 900) at its tip, not merged.
1. Protocol before rows: the protocol commits (2834f9e0b, c373b0d79) against the first counted run's commit and time.
2. Rows are what the page says: the committed raw rows read against §11's counts, forms, arms.
3. Recompute: §11's ratios and outcome from the rows with the branch's own summary tool, and one by hand.
4. Each control arm at its best (the brief): HTTP/3, HTTP/2, WebSocket, raw QUIC clients and server ends read in `lab/native-arms`
   and `lab/htj2k-transports` for window sizes, controller, Nagle, frame sizes, buffering, connection reuse; name any setting lacking.
5. Claims inside the fixtures (Linux runners, relay, Chrome 158); code: mutants as said, nothing outside the brief changed.
Checked by: findings in `docs/queue/NATIVE-TRANSPORT-ARMS-REVIEW/findings.md`; blockers append a fix row and its review.

## Resume

2026-12-25 20:53 UTC: Summary recomputed byte-identical; found: mutants fired on one arm each and cubic never read (artifact 17862943664); next: comment budget, findings, fix rows
2026-12-25 20:48 UTC: Protocol commits precede counted run (c373b0d79 18:22:59 < run 18:23:03); recomputing summary.py into scratch; next: arm code in lab/native-arms, findings
2026-12-25 20:45 UTC: claimed. Next: the brief.

## Result
