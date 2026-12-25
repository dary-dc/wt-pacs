state: done
started: 2026-12-25 03:21 UTC
heartbeat: 2026-12-25 03:24 UTC
by: C729rPUe
outputs: findings 359d775d9; PR 860 at 1e2acf5dc reviewed, not merged

## Plan

Decided: whether the fix closes B1, m1, m4 with nothing else changed, and whether PR 860 and the ledger's Sitting 3 are ready.
1. Attack first: every place Sitting 3 (ledger `PHONE-SHORT-SITTING/page.md` at fbf4f3ee9 and its run sheet) runs C0 on a fill;
   for each, `git merge-base --is-ancestor ad291e2c1` on the server image's commit (B5 `0e3174c89`). None may run without it.
2. `git diff` of PR 860 before/after the fix (1e2acf5dc^..): only the brief's lines move; each corrected line grepped.
3. m1: 35 of 40 recounted from the raw rows; m4 in the plain words.
4. Gate (`--quick` where the container allows) on 1e2acf5dc; line-doc size on a scratch merge onto the PR's base.
5. Findings in `docs/queue/NATIVE-C0-FILL-MOVES-FIX-REVIEW/findings.md`; ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-25 03:23 UTC: Attack first done: sitting 3 (fbf4f3ee9) runs no C0 anywhere, --arms D1,E-os from claude/native-keep-alive-arm (no --fill-arms); B5 0e3174c89 lacks ad291e2c1 (checked); diff 1e2acf5dc^.. docs only; m1 35/40 and 37/40 recomputed from runs.tsv. Next: gate --quick on 1e2acf5dc, line-doc size on scratch merge, findings.
2026-12-25 03:21 UTC: claimed. Next: the brief.

## Result

No blocker. Sitting 3 as finally written (ledger fbf4f3ee9) runs C0 nowhere: `--arms D1,E-os`, no `--fill-arms`, `phone.py` from
`claude/native-keep-alive-arm` (which has no `--fill-arms`); no other sitting names C0. So no C0 fill round runs on B5 (`0e3174c89`,
checked: `ad291e2c1` not an ancestor, its `patch_crate.sh` without `bbr-min-rtt-from-start`); the return line waits for an image at
a commit carrying it. B1, m1, m4 closed on PR 860 (`1e2acf5dc`, four docs only); m1's 35 of 40 and the verdict's 37 of 40 deaths
recomputed from `runs.tsv`. `phone_test.py`, line-doc sizes and the comment budget pass on the scratch merge onto
`claude/native-keep-alive-late-route`; `scripts/gate.sh --quick` stops at its prerequisites here (no WASM pkg) and CI did not run
(the PR's base is not `claude/release-v0`). Minors m1–m3 (a dropped *was*; the return route via BBR-START-FOR-RELEASE; D1 and E-os
on B5 carry ProbeRtt too, already that row's) in `docs/queue/NATIVE-C0-FILL-MOVES-FIX-REVIEW/findings.md`; no fix row.
ready to merge: claude/native-c0-fill-moves, 1e2acf5dc (not merged, as the row says).
In plain words: the fix is right. The phone run's third sitting no longer tries the no-switch arm during a download, because its
server lacks the congestion fix that arm needs; those rounds come back when the server is rebuilt with that fix.
