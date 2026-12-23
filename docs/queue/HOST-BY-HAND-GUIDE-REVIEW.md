state: done
started: 2026-12-23 16:14 UTC
heartbeat: 2026-12-23 16:22 UTC
by: WjN2GXWX
outputs: claude/host-by-hand-review 5daf0443c (mutants, line doc); findings on claude/work-ledger; no PR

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

Done, with one blocker: PR 758 (`claude/host-by-hand` d60d39fc6) is not ready to merge. Findings: `docs/queue/HOST-BY-HAND-GUIDE-REVIEW/findings.md`.
B1 (measured): `by-hand.yml`'s `diff before after && echo` cannot fail a job under bash's `-e`. The mutant with step 2's undo dropped left 13 paths behind and stayed green on both attempts (run 51379312528, `claude/host-by-hand-review` 9be6e8517). So the workflow does not check "the host left as found".
Two other mutants went red: the update's link not flipped, and the old `listen … http2` fallback restored (step 8's diff saw the default server turn HTTP/2).
The recorded run stands, recomputed from its rows: 203, 184 and 175 answers, one answer each; before and after identical on all three runners; the cores as stated. The `http2` finding is confirmed from the jobs' logs and is now kept as a row here.
Minors m1 to m6, none blocking: the page calls the measured `listen … http2` effect theory; the "what lands" list leaves out `site-<commit>.conf`; `COMMIT` after `keep`; undo during an update; nginx 1.24's "duplicate js" warning; the setup's nginx restart flake.
HOST-BY-HAND-GUIDE-FIX and its review are appended. On the scratch merge onto `claude/deploy-from-zero`: no conflict, the line doc is 12 277 bytes, links unchanged (3 unresolved, as on the base), comment budget ok. The full gate was not run.
Fixtures: GitHub x86-64 runners only for the mutants, with Ubuntu nginx 1.24.0 and `--cpus 2`.
For the owner, in plain words: the guide is sound and its run really left the machines as found. But the robot that re-checks the guide would not notice if a later edit forgot a clean-up step. A small fix is queued.
