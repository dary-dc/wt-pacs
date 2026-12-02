state: started
started: 2026-12-02 20:06 UTC
heartbeat: 2026-12-02 20:12 UTC
by: BXx3MiHt
outputs: draft PR 473 (claude/release-asks-first into claude/eval-release), opened 2026-12-02 20:07 UTC
## Resume
PR 473 opened. Diff read whole; summary.mjs re-run on rows-1202.jsonl reproduces summary-1202.txt byte for byte;
pre-registration ad7af8b57 16:48:48 predates the first counted row 16:49:14. Found so far: B1 the product ships
asks first uncapped (quinn's send window) while the evidence it cites (page-runs WT-AF) and quic-compared 9.7's
theory are for asks first under a 6 MiB send window, and the deep-FIFO no-loss cells where 9.7 predicts a loss
(103 Mbit/s and up) were not timed; B2 docs still stating the removed shape as today's (WIRE.md banner line,
§An ask during a fill, candidate 2; transport-conclusions "tree as it builds"; telemetry-server-pipeline summary).
Gate (full) running on the local merge in /home/user/review. Next: gate result, the two mutants, findings.md, PR body.
