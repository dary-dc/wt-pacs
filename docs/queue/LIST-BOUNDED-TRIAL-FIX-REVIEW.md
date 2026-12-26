state: done
started: 2026-12-26 12:23 UTC
heartbeat: 2026-12-26 12:26 UTC
by: jrY5p7wK
outputs: docs/queue/LIST-BOUNDED-TRIAL-FIX-REVIEW/findings.md on claude/work-ledger; reviewed claude/list-bounded c140423ad, PR 891

## Resume

2026-12-26 12:25 UTC: 12:40 B1 check recomputed (bounded.py --all and own script: 2012/2026, 5280/5448), M1 ratios recomputed, M2 test red on 359e7e706 form and on a mutant, green at c140423ad; scope 8 files in brief; next: gate --quick --brief in /tmp/wt-lb, findings, done
2026-12-26 12:24 UTC: 12:30 read the fix (359e7e706..c140423ad, 8 files), B1 check recomputed from rows (matches); next: M2 test red on 359e7e706's frame-session.ts, mutants, scope, gate
2026-12-26 12:23 UTC: claimed. Next: the brief.

## Result

No blocker: B1, M1 and M2 are closed on `claude/list-bounded` `c140423ad` (PR 891). Not merged here, as the row says. Ready to merge: `claude/list-bounded`, `c140423ad`. Findings: `docs/queue/LIST-BOUNDED-TRIAL-FIX-REVIEW/findings.md`.
B1: the check recomputed from `rows/bounded-opts-check.jsonl` (16 visits, uncounted, 9 VOID kept), both by an independent script and by `bounded.py --all`. Measured first picture, B against A4: 2 012.5 against 2 025.5 ms at r40; 5 280 against 5 448 ms at r150. This matches §9. The rounds are interleaved. §§8 and 9 and the owner's paragraph are corrected in place and dated.
M1: B ÷ A*-bound on BURST recomputed: 0.825 (r40) and 1.588 (r150). B ÷ A4 is 1.004 and 1.000. This matches §9.
M2: the new TS test fails on `359e7e706`'s `frame-session.ts` and passes at the fix. Two mutants were tried, and each was killed by one of the two tests.
Nothing else changed: the 8 files are the ones the brief names, and nothing under `server/`, `common/` or `deploy/` changed. The line doc is within its size on the merged tree, with no conflict.
Checked: TS tests, tsc, the bundle's pin, the comment budget, downloader tests.
Not run: the gate's product part (no transport WASM, nothing installed). `--parts lab` stops at the disk-access arms' patch check. That check was already failing before this change, because `server/` is identical at both commits. CI did not run.
Fixtures: one 4-core cloud container, headless Chromium, a userspace relay at 20 Mbit/s, no loss, `dbts_b1`. No time here is a phone's.
For the owner: the earlier trial claimed the leash made the first image appear sooner. The fix showed that the test page was slowing down every other arm, and it corrected the claim. I rechecked its numbers from the raw rows and got the same answer: with the page fixed, the first images match. I also confirmed that the small change to the shipped client keeps today's behaviour. Its new test catches the old form. Nothing in the decision moves.
