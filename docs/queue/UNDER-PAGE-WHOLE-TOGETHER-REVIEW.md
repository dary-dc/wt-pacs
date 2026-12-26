state: done
started: 2026-12-26 14:19 UTC
heartbeat: 2026-12-26 14:31 UTC
by: JpHbDQ84
outputs: findings on claude/work-ledger; ready to merge claude/under-page-whole-together ab233ea20 (PR 996), not merged

## Plan
Decided: is PR 996 (claude/under-page-whole-together) ready to merge into claude/under-page-whole-fix-2. Blind; I wrote none of it.
1. Each side's fix survives the merges: diff each merge against both parents in whole.sh, verdict.py, the native code; each PR's own diff still present in the tip.
2. The prediction pushed before the run: commit of the protocol vs. CI run 51954748487's head and start; any earlier counted run on the branch.
3. The rows: committed artifacts match the run's artifacts; verdict tables recomputed from them.
4. Mutants redone: rerun what runs here (client/native cargo test, the keep-alive mutant, verdict.py on rows); emulator-only mutants read from the CI rows.
5. Nothing outside the brief changed: tip vs. the three PRs' heads and the base.
6. Gate here (--quick), and the line-doc size on the merge onto the target.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 14:28 UTC: 14:55 UTC: each side's code at tip (differences explained by 953 over 981, the set split, the minors); keep-alive mutant redone 3/3 each way interleaved; next: missing-dial mutant on the together rows, client/native cargo test, gate --quick, line-doc size on merge onto fix-2
2026-12-26 14:22 UTC: 14:40 UTC: artifacts match committed rows byte for byte; verdict.py recomputed same verdicts; next: each side's added code lines present at tip, then cargo test keep-alive mutant in /tmp/rv/client/native
2026-12-26 14:21 UTC: 14:30 UTC: plan pushed; merges checked at reviewed commits (981 797112c8f, 953 4c51f7292, 956 23b6ad798), union in whole.sh/verdict.py; next: worktree of ab233ea20 at /tmp/rv, verdict.py recompute on committed rows, cargo test client/native + keep-alive mutant
2026-12-26 14:19 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/under-page-whole-together`, `ab233ea20` (PR 996, into `claude/under-page-whole-fix-2`); not merged.
Each side's fix survives the conflicts. The three merges are at the reviewed commits 797112c8f, 4c51f7292 and 23b6ad798. Every code line each PR added is at the tip, except lines that 953 supersedes over 981, the visits set re-indented under the restart set, and the commented minors.
The prediction is in `0d756a8e2`. That is the commit CI 51954748487 built and the branch's only run, pushed with the workflow.
Rows: both artifacts equal the committed files byte for byte. `verdict.py` rerun on them gives the committed verdicts exactly.
Mutants redone (*measured*, this container, Linux loopback): the keep-alive's fails 3 of 3 and the fix passes 3 of 3, interleaved. The missing-dial mutant on the joined rows is NOT RUN 3 of 3, not a kill. The emulator mutants are read from the recomputed verdicts and are killed or survive as the page says.
`client/native` tests: 18 passed. Gate `--quick` stops at its prerequisites (no WASM client here). The budget and the line doc (12 285 B) pass. CI's gate did not run.
Minors: m1, two ranges in the `ended` row (22–138 ms and 1.88–2.04 s in the rows); m2, a lock line not named in its commit. Both in `docs/queue/UNDER-PAGE-WHOLE-TOGETHER-REVIEW/findings.md`.
Not shown: iOS, a phone, the emulator runs again.
For the owner: the joined branch does what each fix did alone, and the numbers on its page come out the same when recomputed from the raw rows. You can merge it into the fix-2 line. The 1 s or 15 s ping is still your decision.
