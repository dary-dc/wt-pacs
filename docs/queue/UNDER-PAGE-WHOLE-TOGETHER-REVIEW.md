state: started
started: 2026-12-26 14:19 UTC
heartbeat: 2026-12-26 14:19 UTC
by: JpHbDQ84
outputs: (none yet)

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

2026-12-26 14:19 UTC: claimed. Next: the brief.

## Result
