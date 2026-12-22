state: done
started: 2026-12-22 20:28 UTC
heartbeat: 2026-12-22 20:41 UTC
by: voVZxrWE
outputs: review of PR 652 at 819aec0d5: ready to merge; findings docs/queue/FILL-STOPS-SHORT-REVIEW/findings.md

## Plan

Review of FILL-STOPS-SHORT (PR 652, `claude/fill-stops-short` at 819aec0d5), blind (I wrote none of it).
1. Page before rows: the page's protocol commit on `claude/work-ledger` dated before the first counted row's commit.
2. Rows are what the page says: rows-fill.jsonl / rows-fill-fix.jsonl fields, round counts, seeds, arms interleaved.
3. Recompute every number on the page and in the Result from the rows with a script.
4. Code: read the diff against `claude/release-v0` (minus the merged `claude/waste-decode`); rerun test S1b on parent and fix; redo the `!held(i)` mutant and one of my own.
5. Nothing outside the brief changed; look for a simpler form; perf_counts baseline unchanged.
6. Gate on the branch (--quick / --no-browser as the container allows), named.
Ends "ready to merge: branch, commit" or fix rows + their reviews appended to the queue file.

## Resume

2026-12-22 20:39 UTC: perf_counts: 9 as in the baseline on the fix (TS bundles built first). Next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/FILL-STOPS-SHORT-REVIEW/gate.log on 819aec0d5, then findings + done.
2026-12-22 20:32 UTC: S1b rerun: fails on parent 3c77dbb6b, passes on fix; mutants: wrong-state killed, 'decoding' equivalent passes, theirs killed, only-head-held survives (test covers one held frame; minor). Next: perf_counts, gate --brief, findings.
2026-12-22 20:30 UTC: page 8d22d7e72 before first counted row (17:41:45); seeds and interleave order checked; every window and decode count on the page recomputed from both rows files, all match. Next: rerun S1b on parent/fix, mutants, perf_counts, gate.
2026-12-22 20:28 UTC: claimed. Next: the brief.

## Result

Done. Blind review of FILL-STOPS-SHORT (PR 652, `claude/fill-stops-short` `819aec0d5`); findings `docs/queue/FILL-STOPS-SHORT-REVIEW/findings.md`.
Page before rows: protocol `8d22d7e72` (17:40:57 UTC) precedes the first counted row (17:41:45); seed 20261225's draw is the rows' order.
Recomputed from both rows files: every window (9–11 of 15 today's code; parent 11 × 5 and 15; fix 15 × 6 at 5 s and 30 s) and every decode count on the page, in §11.16 and in its Result match.
Test S1b rerun: fails on the parent's `downloader.js`, passes on the fix. Mutants: a wrong-state exclusion killed; theirs killed; `!== "decoding"` survives, equivalent.
The fix's form: a new want put held frames back into `order` for one `serveKept`; the fix counts them as every later call already did. No extra reads past today's steady state. It is the simplest form.
Nothing outside the brief changed. `perf_counts`: 9 as in the baseline. All 38 node suites of the gate and the comment budget pass by hand. The gate itself stops at its prerequisites here (no WASM client build; nothing installed). No CI runs on this branch; the merge runs it.
Minors, none blocking, no fix row: m1 S1b covers one held frame, so a head-only mutant survives (the measured run covers six). m2 "four or five slices short" should be 4 to 6. m3 `arms.sh` leaves the fix's file in the tree and the page names `run.sh` as the drawer.
Fixtures as the row's: `dbts_b1` exact HTJ2K, headless Chromium, SwiftShader, software decode, loopback, one 4-core container. Behaviour, not time.
ready to merge: claude/fill-stops-short, 819aec0d5 (it brings claude/waste-decode with it).
In plain words: the earlier session found that after a jump to the end of a large study and a scroll back, the viewer stopped loading a few slices short. It fixed that with a one-line change. I checked their numbers against the raw records and reran their test on the old and new code, and both hold up. The fix is the smallest correct one, and it can go in.
