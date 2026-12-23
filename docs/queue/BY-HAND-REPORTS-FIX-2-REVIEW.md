state: started
started: 2026-12-23 18:59 UTC
heartbeat: 2026-12-23 18:59 UTC
by: x8bG1hjz
outputs: (none yet)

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

2026-12-23 18:59 UTC: claimed. Next: the brief.

## Result
