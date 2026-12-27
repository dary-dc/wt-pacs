state: done
started: 2026-12-27 01:43 UTC
heartbeat: 2026-12-27 02:16 UTC
by: 7mBWMWg8
outputs: claude/cubic-queue-cap 67f74ccb3, PR 1045

## Resume

2026-12-27 02:11 UTC: 2026-12-27 04:40 UTC: docs at 67f74ccb3 (evidence §The build, page note, design.md line, line doc 12 286 B). PR 1045 carries the branch (same head, no second PR). Gate --parts lab running; then server default/telemetry tests by hand, gate log to ledger, brief note for RUN, done.
2026-12-27 02:08 UTC: 2026-12-27 04:00 UTC: code complete at 357b8b59d (arms, relay, driver, trace, gate step); found: the page's alarm at 3x least equals g=3's own round trip (smoke: Q3 drained every ~100 ms), built as (g+1)x least, same for g=2. Next: evidence §The build, brief note for RUN, line doc, merged-tree size check, gate --brief log, draft PR into claude/release-gather-13, done.
2026-12-27 01:59 UTC: 2026-12-27 03:20 UTC: arms 3c8e7af15, relay 1 commit later, driver+trace at 37d53d527 (lab/scripts/long_cells.py, 10 mutants caught). Next: one smoke visit per kind (NO_CHRT=1 --dwell-ms 4000, rows to scratch, not counted), gate step for the three python tests, evidence §Build, line doc, gate, draft PR into claude/release-gather-13.
2026-12-27 01:56 UTC: 2026-12-27 02:45 UTC: arms at 3c8e7af15, relay's delay/--jitter-hold-ms at 728999dc1 (5 mutants caught). Next: lab/scripts/long_cells.sh (driver from neighbour_cells.sh: per-cell relay args, window every 250 ms, sojourn, drain lines, delay at a set time), the STEP-RATE trace script, gate step, evidence §Build, line doc, PR.
2026-12-27 01:50 UTC: 2026-12-27 02:20 UTC: arms cubic-bdp2/cubic-bdp3 at 3c8e7af15 (server/src/transport/bdp_cap.rs, 15 mutants each caught: /tmp list to go in the evidence). Next: lab/scripts/link_impair.py delay datagram and --jitter-hold-ms, then the long-cell driver, the STEP-RATE trace.
2026-12-27 01:46 UTC: 2026-12-27 01:55 UTC: claimed; on claude/cubic-queue-cap from 20db7002a. Next: server/src/transport/bdp_cap.rs (arms cubic-bdp2, cubic-bdp3), then the relay's delay datagram and --jitter-hold-ms, the long-cell driver, the STEP-RATE trace.
2026-12-27 01:43 UTC: claimed. Next: the brief.

## Result

Done: the BDP cap built on `claude/cubic-queue-cap` at `67f74ccb3` (PR 1045's head, so no second PR; draft, into `claude/release-gather-13`); nothing timed.
Arms `Q2` = `--congestion cubic-bdp2`, `Q3` = `cubic-bdp3` (`server/src/transport/bdp_cap.rs`, `lab-levers` only, over `cubic-restart` on quinn's public trait): the page's §1 rule, its drain line one per verdict.
Relay: `delay <ms>` and `--jitter-hold-ms`; fixed on the way, a `window` poll no longer empties the exit tally. Long cells: `lab/scripts/long_cells.py` (§Cells, the order and seeds, `--plan`, the STEP-RATE trace). Viewer cells: `run.mjs` takes `Q2`, `Q3`, `WIFI`, `SEED`, each visit's drain lines.
Tests: server 14 (lab-levers) + 1, relay 6, driver 10, drain reader 1; 39 mutants, each caught (`docs/queue/CUBIC-QUEUE-CAP-BUILD/mutants.txt`).
Found and acted on: the page's alarm at 3 × the least is g = 3's own round trip; on the relay `Q3` drained 29 times in 4 s, all by the alarm. Built as (g + 1) × the least (unchanged at g = 2); named in the protocol's §The build, in the page beside the rule, and in RUN's brief for its review.
Behaviour checks only (4–12 s, one visit each, no chrt): every cell kind ran, drain lines read, let-gos on NB20, NB500 and STEP-RTT, holds on CELL-HELD and WIFI; no number of theirs is a result.
Not run here: `run.mjs` end to end (no demo series, no traces in this container); the gate's product part (no WASM build tool; not installed). The server's tests run by hand (default, telemetry, lab-levers) all pass; `gate.sh --parts lab --quick` OK (log in the ledger); merged onto `claude/release-gather-13` in a scratch tree: line docs within 12 288 B, comment budget ok. CI on PR 1045 not read.
For the owner: the fix that keeps the mobile network's queue short now exists as two lab-only switches on the server, with the tools to test it; nothing has been measured yet. One thing changed from the paper design: its safety alarm would have gone off all the time at the larger size, so it was moved just above where that size normally runs.
