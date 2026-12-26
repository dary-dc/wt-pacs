state: done
started: 2026-12-26 11:29 UTC
heartbeat: 2026-12-26 13:36 UTC
by: hVgLVLjK
outputs: claude/server-refill-when-busy 3faff9b64, PR 993 (draft, into claude/list-bounded)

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

SERVER-REFILL-WHEN-BUSY done 2026-12-26: docs/transport/evidence/refill-when-busy.md (+ .svg) on claude/server-refill-when-busy 3faff9b64, draft PR 993 into claude/list-bounded; lab/refill-load (client, run.sh, rule tested and mutated), workflow refill-when-busy.yml; protocol pushed at 8f75d4c4c before any counted run.
Theory: under the small bound the next frame is read only after the bound opens; the time allowed is unsent ÷ rate, about 2 × min RTT under BBR, whatever the rate. The poll (1 ms), a hit (61 µs) and a pool read fit on every link of 10 ms+ with 5x to spare. Only a device miss on a 1–2 ms link reaches it (ratio 0.89–1.78, derived). Answers, none built: a bound in time (the simplest), a larger bound, a frame read ahead.
Measured, run 2 (CI 51953111858, 96/96 visits valid): one ubuntu-24.04 runner, server on 2 cores, one HTB+netem link per session (lan 1 Gbit/1 ms, nearby 200 Mbit/2 ms, common 20 Mbit/40 ms), every read a pool read, 4 interleaved rounds. Below the host's edge the bound's idle share is within 1.2 % of a fill of today's 10 MB (every |Δ| ≤ 0.012, rule 0.02). The edge: nearby at 16 sessions (server cores full); common at 128 (the rig's limit). Under the bound the sender ran out on 12–17 % of frames at one session, but the link did not idle: the bottleneck's queue covers it, so the theory is a lower bound.
Run 1 (CI 51942412142) was cut at 90 min. Its common 32–128 cells were void because the admission bound refused sessions (the rig's fault). Fixed and the lan cell added, as a dated amendment before run 2. Its valid cells agree (|Δ| ≤ 0.003).
Answer: not needed below the host's edge. No fix row: no defect found. Limits: no device miss forced (no store lever delays a read), no CPU quota, no loss, a runner's times between arms only.
Gate: scripts/gate.sh stops at its prerequisites here (no transport WASM). Comment budget and check_links pass by hand (3 unresolved, not these files). The line doc is 12 288 bytes on the merged tree. CI's gate did not run.
For the owner: refill is the server topping up the bytes QUIC has left to send. Today it can keep 10 MB in hand, which lasts seconds. The small bound keeps under one window, which lasts about two round trips. A test machine filled the server's two cores with readers, and the small pile left the link idle no more often than the big one. Nothing needs building. If the bound ever serves readers next to the server, keep a few milliseconds in hand.
