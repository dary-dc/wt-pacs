state: done
started: 2026-12-21 19:03 UTC
heartbeat: 2026-12-21 19:18 UTC
by: 7AEy9z4Z
outputs: claude/work-ledger b45eb1b69, docs/queue/PHONE-VIEWER-DRIVER-REVIEW/findings.md, PR 591 reviewed (not merged)

## Plan

Decided by the brief: a blind review of PR 591 (`claude/phone-viewer-driver` at `bd9fcda2c`), not merged.
1. Read the diff whole against the brief and the 2026-12-10 cells T, D, J (`docs/phone-rows/run-card-2026-12.md`)
   before the author's status file or PR body.
2. Check no server change and no report: grep the diff for server/, deploy/, telemetry send, `--allow-origin`.
3. Redo the dry run (`lab/phone/viewer_cells_dry.sh`) against a local `deploy` image in headless Chromium; where
   the container cannot (docker), name the step and run what it can.
4. Mutants of my own against `viewer_cells_test.py`; record each killed or survived.
5. Findings (blocker/major/minor/nit) in `docs/queue/PHONE-VIEWER-DRIVER-REVIEW/findings.md`; on a blocker, append
   the fix loop rows to the queue file.

## Resume

2026-12-21 19:16 UTC: 19:55 UTC: dry run redone (14 opens ok, no report POSTed with reports offered; a send mutant POSTs 8); several-series host without --series fails every open; 18 mutants, 10 survive. Next: gate --quick on bd9fcda2c, then findings.md.
2026-12-21 19:05 UTC: 19:30 UTC: diff read whole at bd9fcda2c; candidate findings noted (no --series on an EVERY_SERIES host opens the list; dry run used dev-server not a deploy image; budget counts the view session only). Next: build OpenJPH and the servers, redo lab/phone/viewer_cells_dry.sh, then a --series-dir variant, then mutants.
2026-12-21 19:03 UTC: claimed. Next: the brief.

## Result

Blind review of PR 591 at `bd9fcda2c`, not merged: B1, M1, M2, m1-m4, n1-n3 in `docs/queue/PHONE-VIEWER-DRIVER-REVIEW/findings.md`; PHONE-VIEWER-DRIVER-FIX and -FIX-REVIEW appended (12-21 20:30).
Held: no change under server/, deploy/ or client/; no report sent (measured: 0 POSTs in 14 opens with the dev server offering reports; a `send` mutant POSTed 8 in 4).
Dry run redone (dev-server, headless Chromium, 20-frame synthetic pair, loopback; times nothing): 14 of 14 opens ok. Several-series shape without --series: 4 of 4 failed, run stopped.
B1: rows lack the bytes at the fill, so goodput (the round's band read) cannot be derived; M1: --series must be given on a several-series host; M2: no check holds "no report sent".
Mutants: 18 of mine, 10 survive (retry on a missing context, resume, stops, budget, wipe). Not run: a deploy image (no container daemon), the gate (no wasm-pack here); its new test step passes.
For the owner: the driver opens each host's own viewer on the phone and reads the page's own numbers, so no host needs a change, and it truly sends nothing home. It works on a test page. But it keeps the data count only at the end of each open, so you could not tell afterwards how fast the phone's link was during the fill, which the round needs to say whether the link or the phone's decoding set the pace. It also fails on a host that lists several series unless the series is named. Both are small fixes, asked for before a phone sitting spends time on it.
