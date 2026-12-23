state: started
started: 2026-12-23 16:14 UTC
heartbeat: 2026-12-23 16:21 UTC
by: WjN2GXWX
outputs: claude/host-by-hand-review 9be6e8517

## Plan
Decides: whether PR 758 (`claude/host-by-hand` d60d39fc6 into `claude/deploy-from-zero`) holds to its brief, so ready to merge or fix rows.
1. The brief's five parts against `deploy/BY-HAND.md`: listed contents only, each step command/check/undo, read-only checks and a stop point first; cores (`--cpuset-cpus` at start, `--cpus` pins nothing); update beside the old, way back; README pointer, no second copy; managed nginx one rule; no host named.
2. The proof: does `by-hand.yml` take the page's blocks from the page (not copied); x86-64 and ARM64; other site unchanged before/during/after; no-HTTP/2 nginx; every undo; host as found. Read run 51377141928's jobs and raw rows; recompute the result's numbers (asks per runner, cores).
3. A mutant: break one page block (e.g. the undo) on a scratch branch and see the workflow fail, if the push of a scratch branch's workflow runs; else say so.
4. Claims inside the fixtures; simpler form looked for; nothing outside the brief changed; line-doc size step on a scratch merge.
Ends: "ready to merge: branch, commit", or fix row + review appended.

## Resume

2026-12-23 16:21 UTC: 16:21 UTC (the three lines below carry guessed times; the heartbeats are the clock's): findings.md, mutant and http2 rows pushed (99e64f5ad); B1 blocker; HOST-BY-HAND-GUIDE-FIX and its review appended. Next: line doc release.md on claude/host-by-hand-review, ledger done.
2026-12-23 16:18 UTC: 17:05 UTC: mutant run 51379312528: link-not-flipped fails (good); step-2-undo-dropped PASSES although the diff shows 13 leftover paths: B1, by-hand.yml's 'diff ... && echo' cannot fail under bash -e; listen-http2 hit the setup's nginx restart flake, job 158744566566 rerun. Next: read the rerun, write findings.md, append fix row + review.
2026-12-23 16:16 UTC: 16:45 UTC: mutants pushed on claude/host-by-hand-review 9be6e8517, run 51379312528 (none, step-2-undo-dropped, listen-http2, link-not-flipped; expect only none green). Next: read its jobs (gh api repos/dary-dc/wt-pacs/actions/runs/51379312528/jobs), then the rest of the review: line-doc size on a scratch merge, findings.md, done.
2026-12-23 16:15 UTC: 16:35 UTC: read BY-HAND.md, by-hand.yml, server-alone.md §Run by hand; run 51377141928's rows recomputed (175-203 asks, one answer each, host as found, cores) and its job logs (http2 on refused on 1.24.0/no-module; listen..http2 turned other site h1.1->h2 on 1.24.0 and 1.31.11). Next: mutants on claude/host-by-hand-review (new workflow by-hand-mutants.yml, x86 distro: undo dropped, listen http2, link not flipped), read the run.
2026-12-23 16:14 UTC: claimed. Next: the brief.

## Result
