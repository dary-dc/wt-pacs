state: done
started: 2026-12-23 18:59 UTC
heartbeat: 2026-12-23 19:05 UTC
by: x8bG1hjz
outputs: docs/queue/BY-HAND-REPORTS-FIX-2-REVIEW/findings.md on claude/work-ledger; ready to merge claude/host-by-hand 200ed05dc (PR 758); mutants claude/host-by-hand-fix-2-review-mutant-folder f7eac25af, -noreopen 8c5167712

## Plan

Decides: whether FIX-2 closes M1 and may merge. Blind (FIX-2 by another session).
1. Diff `c1999ac38..200ed05dc` on `claude/host-by-hand`: only `reopen()`'s two counts split, `server-alone.md`'s sentence, the
   line doc; anything else is a finding.
2. Rerun the claim locally: the new `reopen()` lines under `set -e` stop at a failing first count (bash).
3. Read CI: `by-hand.yml` at `200ed05dc` green on four runners; the counts in the logs.
4. Mutant redone: the folder mutant's diff is the fix plus the root folder only; its run red at `[ 0 = 1 ]` before `stat`.
   Plus one mutant of my own on a throwaway branch (renamed file's count wrong) red at the second count.
5. Simpler form looked for. End "ready to merge: branch, commit" or the fix rows.

## Resume

2026-12-23 19:01 UTC: 2026-12-23 19:01 UTC: diff c1999ac38..200ed05dc read (by-hand.yml's two counts split, server-alone.md, line doc only); claim rerun in bash; CI at 200ed05dc and the folder mutant's run read. Mutants pushed: claude/host-by-hand-fix-2-review-mutant-folder f7eac25af, -noreopen 8c5167712. Next: read their by-hand runs (gh api repos/dary-dc/wt-pacs/actions/runs?head_sha=...), findings.md, done.
2026-12-23 18:59 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: `claude/host-by-hand`, `200ed05dc` (PR 758 into `claude/deploy-from-zero`); findings in `docs/queue/BY-HAND-REPORTS-FIX-2-REVIEW/findings.md`.
M1 closed: `reopen()`'s two counts are two commands under `set -euxo pipefail`, called as a plain command. *Measured* in bash here: the old `&&` form runs on past a failing first test, the new one exits 1.
*Measured*, CI: `by-hand.yml` green on four jobs at `200ed05dc` (run 51412086949); the three reports-on jobs trace `1 = 1` then `2 = 2`, folder `www-data`/`www-data`/`nginx` 700.
Mutants (one x86-64 nginx 1.24.0 runner each): FIX-2's folder mutant (run 51411339463) and this review's at the tip (`f7eac25af`, run 51413531179) red at `[ 0 = 1 ]` before `stat` and the `[emerg]` grep; a new one with `nginx -s reopen` removed (`8c5167712`, run 51413538960 attempt 2, attempt 1 the known 443 setup flake) red at the new file's count.
Nothing else changed: three files, each for M1. Simpler form: none.
m1 (doc wording, for the minors row): `server-alone.md` says all four runners show both counts; the reports-off one shows none.
Not run here: `scripts/gate.sh` (no Docker daemon, no built client); CI is the evidence. Fixtures: GitHub runners only, one rotation by hand.
For the owner: the robot's check that reports keep landing after the log file is rotated now really fails when they don't; shown three ways by breaking it on purpose. The by-hand branch is ready to merge.
