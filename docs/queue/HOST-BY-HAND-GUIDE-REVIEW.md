state: started
started: 2026-12-23 16:14 UTC
heartbeat: 2026-12-23 16:14 UTC
by: WjN2GXWX
outputs: (none yet)

## Plan
Decides: whether PR 758 (`claude/host-by-hand` d60d39fc6 into `claude/deploy-from-zero`) holds to its brief, so ready to merge or fix rows.
1. The brief's five parts against `deploy/BY-HAND.md`: listed contents only, each step command/check/undo, read-only checks and a stop point first; cores (`--cpuset-cpus` at start, `--cpus` pins nothing); update beside the old, way back; README pointer, no second copy; managed nginx one rule; no host named.
2. The proof: does `by-hand.yml` take the page's blocks from the page (not copied); x86-64 and ARM64; other site unchanged before/during/after; no-HTTP/2 nginx; every undo; host as found. Read run 51377141928's jobs and raw rows; recompute the result's numbers (asks per runner, cores).
3. A mutant: break one page block (e.g. the undo) on a scratch branch and see the workflow fail, if the push of a scratch branch's workflow runs; else say so.
4. Claims inside the fixtures; simpler form looked for; nothing outside the brief changed; line-doc size step on a scratch merge.
Ends: "ready to merge: branch, commit", or fix row + review appended.

## Resume

2026-12-23 16:14 UTC: claimed. Next: the brief.

## Result
