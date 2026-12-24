state: done
started: 2026-12-24 01:10 UTC
heartbeat: 2026-12-24 01:19 UTC
by: L5dtfqND
outputs: review of claude/release-gather-4 407396ba9 (PR 782): ready to merge; findings docs/queue/RELEASE-GATHER-4-REVIEW/findings.md

## Plan

Decided: whether `claude/release-gather-4` (PR 782) is ready to merge into `claude/release-v0`. Blind (this session wrote none of it).
1. For each merge commit on the branch, each parent's diff against the merge: the gather-3 side must show only the fix branch's own diff
   plus conflict answers; the fix side only gather-3's changes plus conflict answers. Recompute with `git diff <parent> <merge>` and
   compare against `git diff <merge-base> <fix tip>`; any hunk in neither is "added", any fix hunk missing is "lost".
2. 773's merge and revert: the tree after the revert equals the tree before 773's merge, apart from later commits' own changes.
3. Post-merge commits (line-doc trim, WIRE.md citations, line doc date): docs only, as claimed.
4. Claims rerun where this container can: server tests (cargo), client node tests, the 774/switch and 779 mutants redone.
   CI's runs at the head read (gate product/lab/deploy, native on the run branch).
5. Simpler form looked for in the conflict answers. Ends "ready to merge: branch, commit" or fix rows; not merged (the owner's word).

## Resume

2026-12-24 01:13 UTC: 01:35 UTC: CI green at 407396ba9 (gate product, deploy) and fceb14a2f (lab); rows recomputed (keepalive arm 11.5-13.1 s idle, 29.8-30.5 mid-fill; direct 29.4-31.0); run branch's tree differs from the gather (lab server code). Next: cargo test + node downloader test + mutants in /tmp/claude-0/rg4
2026-12-24 01:12 UTC: 01:25 UTC: merges' parents are the named commits; remerge-diff: conflict answers only (docs + downloader test summary), nothing lost or added; 773's revert complete; post-merge commits docs only. Next: CI at 407396ba9 and the run branch, then local tests and mutants
2026-12-24 01:10 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/release-gather-4` at `407396ba9` (PR 782). No blocker. Ready to merge: `claude/release-gather-4`, `407396ba9`. Not merged: that is the owner's word.
Each of the five merges has the parents the brief names. `git show --remerge-diff` shows changes only where the files conflicted. Per file, each side's diff matches the merge's (patch-id). Nothing is lost and nothing is added besides the conflict answers. 773's revert is complete, and every later commit changes `docs/` only.
Rerun here at `407396ba9`: `cargo test` green, `downloader.test.mjs` green. Mutants redone, each red: 779's (no `TCP_USER_TIMEOUT` on the listener) and 774's three (the old trigger, `owes` dropped, `owed` dropped). 774 with the switch fix (theory, read from the code): a retired epoch's frames are dropped.
CI read: product and deploy green at `407396ba9`, lab at `fceb14a2f`, native at `df8b681a9` (no native path changes after it).
Rows recomputed (CI runner, 16 readers, 2 rounds, nginx 1.24.0, measured): the shipped keep-alive arm frees idle readers in 11.5–13.1 s and mid-fill readers in 29.8–30.5 s. Direct, 29.4–31.0 s.
A scratch merge onto `claude/release-v0` is clean, and the line docs are within size.
Not rerun: 772's receiver and its mutant. They need nginx, which this container does not have.
m1: PR 782 says gate (native) is green on the run branch "with the same server code". That branch also carries lab server code and `send_timeout`, so the native check to cite is `df8b681a9`. The numbers stand. m2: nothing in the tree reads `so_keepalive` back (pre-existing in 781).
Findings: `docs/queue/RELEASE-GATHER-4-REVIEW/findings.md`.
For the owner: the gathered branch is what its four reviewed fixes say, and nothing more. No conflict answer dropped or invented anything. The tests and the deliberately broken versions behave as claimed, and the timing rows give the numbers quoted. One sentence in the PR cites the wrong CI run for the native check; the right one is also green. Your decision is whether PR 770, then PR 782, merges for the deploy.
