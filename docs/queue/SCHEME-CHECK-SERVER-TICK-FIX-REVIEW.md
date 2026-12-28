state: done
started: 2026-12-28 05:02 UTC
heartbeat: 2026-12-28 05:06 UTC
by: PRLtGUsz
outputs: docs/queue/SCHEME-CHECK-SERVER-TICK-FIX-REVIEW/findings.md on claude/work-ledger 81f39d86b1; reviewed claude/iphone-scheme-check-stall 3213a078b5 (PR 1084), ready to merge, not merged

## Plan

Blind review of SCHEME-CHECK-SERVER-TICK-FIX (i7eJTpRu) on `claude/iphone-scheme-check-stall`, its commits be7d8c4c3d,
0520fe6ba9, d009886664, 3213a078b5 (40c5f73fcf, 50517b66eb, bd8c3db96f are SCHEME-CHECK-RUNTIME-BUSY's, not reviewed here).
1. Recompute the new share from run 52218094606's `ticks.log` against `path.jsonl`'s gaps with my own script (no import of
   `tick_windows.py`); compare with the page and the review's 95, 90, 87, 78, 97, 99, 93 %, 81 %.
2. The pre-registered rule, share and verdict untouched (diff of `tick_windows.py`'s `stalled`/verdict, the page's protocol).
3. The retraction in place (struck, dated), not dropped; the figures and the 7-of-8 claim checked.
4. Mutate `busy()` and the test; rerun `tick_windows_test.py`.
5. Nothing in `server/` changed by those commits. Findings in `docs/queue/<ROW>/findings.md`; ends ready-to-merge or fix rows.

## Resume

2026-12-28 05:05 UTC: Recomputed, mutants 7/7 killed, server/ untouched by the FIX's 4 commits, merge onto base clean, app.md 12 276 B; gate --quick stops at WASM prerequisite. Next: findings.md with scripts, done.
2026-12-28 05:04 UTC: Plan pushed; the new share recomputed by a 1 ms bitmap (scratch recheck.py): 95.4, 89.5, 87.3, 77.9, 96.8, 99.0, 92.6 %, run 80.6 %, as the page. Next: page diff (retraction in place, verdict untouched), mutants of busy() and the test, server/ untouched, findings.
2026-12-28 05:02 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: claude/iphone-scheme-check-stall, 3213a078b5 (PR 1084; the fix's four commits); not merged.
Holds: the new share recomputed by an independent 1 ms bitmap from ticks.log against path.jsonl's gaps: thread 95.4, 89.5, 87.3, 77.9, 96.8, 99.0, 92.6 %, run 80.6 %, as the page.
The pre-registered rule, thresholds and verdict (unsettled: runner 3, unsettled 3) untouched; the protocol section not edited.
Both retracted claims struck and dated in place, not dropped; the spans' figures (61 over 100 ms, 2 248 ms longest, the task inside 7 of the 8 longest, up to 1.4 s late) hold.
tick_windows_test.py: seven mutants of busy() each fail it. No server/ change in the fix's commits (the branch's server/ changes are SCHEME-CHECK-RUNTIME-BUSY's).
Merges clean onto claude/iphone-named-buffer-link; line docs within size (app.md 12 276 B); comment budget ok. gate.sh --quick stops at its WASM prerequisite here; CI's gate does not run on a PR into that branch.
m1: the unsettled gaps' outside-sleep ms quoted as 1 840, 2 249, 1 540 count spans by their ending wake; inside the gaps 1 840, 3 284, 1 614.
m2: the new share is time not asleep, independent of lateness, background median 80 % (all 250 outside spans over 50 %): the rule's thresholds do not discriminate on it. Both for the gathering row.
Fixtures: run 52218094606, dbts_a1, iOS 27.2 simulator, one xcode-27 runner (3 cores), loopback relay, 9 visits; behaviour only, no iPhone's time.
Findings and scripts: docs/queue/SCHEME-CHECK-SERVER-TICK-FIX-REVIEW/.
For the owner: the correction to the server-timer reading is right. Recounted my own way, the server's plain timer thread was stuck in every slow stretch, so the earlier hint at the server's async runtime is properly withdrawn, crossed out where it stood. Two small wording points remain, neither changes the conclusion.
