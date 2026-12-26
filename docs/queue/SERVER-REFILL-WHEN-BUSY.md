state: started
started: 2026-12-26 11:29 UTC
heartbeat: 2026-12-26 13:17 UTC
by: hVgLVLjK
outputs: claude/server-refill-when-busy

## Plan

Decided by the brief: theory first, then one CI run; nothing built in the product. Answers: not needed / needed past N / needed now.
1. Theory: under the small bound (`--begin-under-cwnd`) the next frame is begun once unsent < cwnd, and its read starts only then
   (server.rs `steps`: poll every 1 ms, then `serve` reads, then writes). Budget = unsent at that moment / rate ~ cwnd / rate ~ one RTT.
   Today's: unsent up to quinn's 10 MB, budget 10 MB / rate. Against it: the poll (1 ms), a page-cache hit (ADR 60.9 us), a pool
   read, a device miss (ADR figures), the scheduler at N sessions, a CFS throttle (period 100 ms; SERVER-CPUS-BY-LOAD not yet run).
   Table by link (link-profiles.md); where it first bites; which of a larger bound, a bound in time, a frame read ahead would answer.
2. Protocol page pushed before any counted run: a CI workflow on this branch, one ubuntu runner; per-session links by tc (HTB class
   per client port + netem delay); a raw-QUIC lab client of N sessions, each one fill; arms today / bound, both --force-pool-reads,
   interleaved seeded; N raised until the host saturates (CPU or aggregate rate flat). Readings: client receive gaps (idle link
   time), fill time over bytes/rate, the server's "frame begun" lines with unsent = 0.
3. Run, verdict with scope, plain-prose for the owner with a drawing of "refill".
Simplest first: if theory shows the budget is >> every delay at every link, the run checks it; nothing is built either way.

## Resume

2026-12-26 13:17 UTC: Run 1 (51942412142) cut at 90 min, rows at lab/refill-load/rows/run-1 (d37f0185e): common >=32 void by the admission bound (rig). Amended §4; run 2 started by the push of d37f0185e. Next: wait for it, rows to rows/run-2, summary.py, page §5-§7, line doc, draft PR into claude/list-bounded.
2026-12-26 12:55 UTC: Run 51942412142 still in progress at 12:55; its 90-min timeout at about 13:10, the artifact uploads always. Next: as before.
2026-12-26 12:26 UTC: Run 51942412142 still in progress at 12:27 (step started 11:42; job timeout 90 min, artifact uploads always). Next: as before.
2026-12-26 11:59 UTC: Run 51942412142 (workflow refill-when-busy at 19bbff237) in progress, four rounds. Next: when completed, gh api .../actions/runs/51942412142/artifacts, download, rows to lab/refill-load/rows/, summary.py, page §5-§7, line doc, draft PR into claude/list-bounded.
2026-12-26 11:39 UTC: Theory and protocol pushed at 8f75d4c4c (docs/transport/evidence/refill-when-busy.md); workflow refill-when-busy.yml pushed, its run counts. Next: gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/server-refill-when-busy, download artifact refill-when-busy, commit rows to lab/refill-load/rows/, summary.py, §5-§7 of the page, draft PR into claude/list-bounded.
2026-12-26 11:29 UTC: claimed. Next: the brief.

## Result
