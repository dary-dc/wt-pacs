state: done
started: 2026-12-28 03:52 UTC
heartbeat: 2026-12-28 04:01 UTC
by: hGo89pWs
outputs: claude/work-ledger, docs/queue/ROUTE-A-PHONE-KIT-2-BROWSER-FRAMES-FIX-REVIEW/findings.md; reviewed claude/route-a-phone-kit-2 892f60640, PR 1083

## Plan

Review `fa8b98519..892f60640` on `claude/route-a-phone-kit-2` (PR 1083) against the FIX brief and the prior findings.
1. Every arm's `shown` a display frame's present: download run 52210837512's artifact, run `frames.py` at `892f60640`
   on each trace with the `perfetto` trace processor (scratch venv), and recompute independently: per app frame, the
   joined display frame's end; check one row per app frame (no join duplicates), the browser's tracer presents unchanged.
2. Mutants redone: the three the fix names, plus the SQL reverted to `a.ts + a.dur` (does any test see it?).
3. Counts recomputed: `read.py` on the re-read `frames.json` against the committed `rows.jsonl`; the before/after deltas.
4. Nothing else changed: the diff's file list against the brief. Ends "ready to merge" or fix rows.

## Resume

2026-12-28 03:59 UTC: 2026-12-28 04:10 UTC: reproduced rows, table, sources-agree from run 52210837512's traces; mutants redone (SQL revert survives the tests); lab gate running; next: findings.md, then done
2026-12-28 03:52 UTC: claimed. Next: the brief.

## Result

Ready to merge: `claude/route-a-phone-kit-2`, `892f60640` (PR 1083). No blocker; not merged. Findings: `docs/queue/ROUTE-A-PHONE-KIT-2-BROWSER-FRAMES-FIX-REVIEW/findings.md`.
* B1 closed: on run 52210837512's 12 traces (API 36 emulator, SwiftShader; behaviour only), each app frame's `shown` equals its display frame's end, recomputed independently; the browser's tracer presents unchanged; no frame joined twice.
* m1 closed: no dropped or no-display frame on this run; the code and tests name them apart.
* `sources-agree.txt` recomputed line for line (1053 of 1069 within 1 ms; ready never). `rows-as-run.jsonl`, `rows.jsonl` and `table.txt` reproduced byte for byte; the three one-frame moves confirmed.
* Mutants: the fix's four Python mutants killed; the B1 SQL line reverted survives all 15 tests (minor m1: guarded only by the by-hand re-read; no fix row, the code is right on the traces).
* n1 (theory): display frames with token 0 repeat; an app frame with token 0 would be counted several times. None on this run.
* Lab gate green at `892f60640`; CI's gate did not run on that commit.

For the owner, in plain words: the fix is right and I got the same numbers from the raw traces myself. One gap: no automatic test would notice if the changed query line went back. Ready to merge.
