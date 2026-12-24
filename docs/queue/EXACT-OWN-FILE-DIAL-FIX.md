state: done
started: 2026-12-24 21:58 UTC
heartbeat: 2026-12-24 23:13 UTC
by: Jn2jA47G
outputs: claude/exact-own-file-dial 92f58ab4d, PR 842 (draft, into claude/exact-own-file); appended ASK-AHEAD-TEST-TIMING

## Resume

2026-12-24 22:54 UTC: gate red twice on an_ask_finishes_ahead_of_the_fill_queued_before_it (timing; fails too on a clean 5ada02cb4 worktree, passes 5 of 6 outside the gate on this branch); third gate run now
2026-12-24 22:45 UTC: gate run 1: series-server test an_ask_finishes_ahead_of_the_fill_queued_before_it failed once under the full suite, passes 3/3 alone (untouched path); re-running the gate (PYTHON=.venv/bin/python, unshallowed clone)
2026-12-24 22:29 UTC: result 92f58ab4d pushed; prerequisites built (README); running scripts/gate.sh --brief, log in the ledger tree; next: draft PR into claude/exact-own-file, done
2026-12-24 22:23 UTC: result pushed; next: gate --brief on the branch, draft PR into claude/exact-own-file, done
2026-12-24 22:17 UTC: smoke ok (665 vs 3561 ms, held 3 s); counted run started 22:17 UTC: ARMS=REL,EF CELLS=nearby:X FORMS=LOSS,CLEAN RUNS=12 OUT=lab/one-bundle/rows/dial-1224.jsonl, TREE scratch tree; next: ARM=EF REF=REL FIRST=REL rule.py, more rounds per rule if wide
2026-12-24 22:09 UTC: pre-registered 19e03c4ba 22:09; building: ingest/tools.sh, TREE=scratch tree (HEAD+log.patch), tree0 (5ada02cb4+log.patch); next: demo-series.sh dbts_b1, smoke HOLD_PAIR_MS=3000, then ARMS=REL,EF CELLS=nearby:X FORMS=LOSS,CLEAN RUNS=12 run.mjs
2026-12-24 22:07 UTC: dd4059227 pushed (server ?exact= coded UID beside the view, client dial from metadata; tests mutated); next: fixtures (fetch_data, tools, demo-series dbts_b1), run.mjs page metadata naming EXAC, pre-register, run REL vs EF
2026-12-24 22:00 UTC: claimed 21:59; branch claude/exact-own-file-dial from claude/exact-own-file 5ada02cb4 (local); next: option (a), ?exact= = view metadata's exactSeries, server joins it to the view's study
2026-12-24 21:58 UTC: claimed. Next: the brief.

## Result

Done. Form (a) was built on `claude/exact-own-file-dial` at `92f58ab4d` (draft PR 842 into `claude/exact-own-file`). `?exact=` carries the view metadata's `exactSeries`, and the server finds it by its coded UID in the view's own study folder under `--root`. The dial's `await` on the pair's two fetches is removed. Server +4 lines, client net +1.
Ingest was read first, and nothing rules (a) out: an exact series at its tree name has a coded stem. No ingest path writes a pair into a tree yet, so the lab names both files.
Tests, each mutated: the dial URL is a string with every fetch held, a series beside another is found by its coded UID alone, and an exact ask still reads the exact file.
Measured (pre-registered `19e03c4ba`; 48 visits, REL against EF, LOSS and CLEAN, 12 rounds each, no error). EF's first picture against REL: CLEAN −22 [−56, +1] ms, LOSS +8 [−8, +20] ms, against +104 for the waiting build. The pre-registered line was an upper end under +50: the wait is removed. Smoke with the pair's fetches held 3 s: 665 ms on this branch, 3 561 ms on `5ada02cb4`.
Fixtures: one 4-vCPU cloud container, headless Chromium, the link relay, `dbts_b1`. Times are between interleaved arms only. QUIC only; no re-dial measured.
The gate passed on its third run. The first two failed on a series-server timing test that also fails on `5ada02cb4`; ASK-AHEAD-TEST-TIMING and its review are appended for it.
For the owner: when you choose one downloader, the page used to wait for two small downloads before it connected, so on the lossy link the first picture came about 0.1 s after today's release. The page now takes the lossless series' name from the view's own description and connects at once. Measured again, the first picture matches the release on both links. No decision is asked of you here.
