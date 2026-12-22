state: done
started: 2026-12-22 18:09 UTC
heartbeat: 2026-12-22 18:13 UTC
by: ejavcHuM
outputs: findings docs/queue/JUMP-WAIT-SCROLL-COST-REVIEW/findings.md on claude/work-ledger; PR 654 not merged; fix rows appended

## Plan

Decides whether PR 654 (`claude/jump-wait-scroll-cost` at b93481620) is ready to merge into `claude/jump-wait`.
1. Page §7 commit 296b14d65 on the remote before run 51127097771 started (commit and run times).
2. The cause recomputed from the committed net-log table and rows with `netlog_streams.py`: per WT1 visit, stop of frame 0,
   a sixth frame read, frame 1 sent twice; WT's head stop; WT0's twice-sent frame 1.
3. The §6 numbers quoted (0.28 s, ×1.00) recomputed from the rows; owner's words match.
4. Diff touches only what the brief allows; no fix, so no mutant; gate --quick; comment budget.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-22 18:12 UTC: 18:12 findings pushed (B1 WT shows the same double crossing on frame 2; m1-m3). Next: gate --quick, append FIX rows, done blocked-free as done with fix rows
2026-12-22 18:09 UTC: claimed. Next: the brief.

## Result

Not ready to merge: PR 654 (`claude/jump-wait-scroll-cost` at b93481620) has one blocker; fix rows appended (JUMP-WAIT-SCROLL-COST-FIX and its review).
Held: §7's protocol 296b14d65 is an ancestor of run 51127097771's commit 603bf1af0; the 18 rows and server fill counts are as the table says; no stop fell on a wanted frame (outcome R ruled out); WT1's ask copy of frame 1 crosses whole after the fill's copy in 4 of 4 stopped visits; §6's numbers quoted correctly; CI rules kept; no product code, so no mutant owed.
B1 (measured, streams.tsv): WT's four stopped visits show the same mechanism the page names as WT1's cost: the fill moves on to a sixth frame and frame 2's ask copy crosses whole after the fill's copy landed (rounds 2–4).
Ask-copy bytes after the frame was held (derived, uniform rate): WT1 2.1–4.2 MB a visit, WT ~2.4 MB (0.35 in one), WT0 0–0.7 MB. The arms differ by degree. The slowed visits cannot tie that difference to the 0.28 s.
So "WT removes most of it" and the owner's "the second commit removes that" give WT a mechanism its own logs contradict. WT's measured scroll tie (§6) stands.
m1: frame 0's stop comes before its last byte at the client in 9 of 9 visits, not after it. m2: six rounds were run against the protocol's four, and the change is not named. m3: the "WT0 receives the same bytes" refutation clause is not evaluated.
Recomputation: docs/queue/JUMP-WAIT-SCROLL-COST-REVIEW/after_held.py; findings.md beside it.
Fixtures and limits: dbts_b1 frames 0–15; c40 only; one ubuntu-24.04 runner; Chrome 158; 18 net-log visits slowed (11 overflowed); a stream's frame read from its size; behaviour only.
Gate --quick stops at prerequisites (no WASM pkg in this container); comment budget ok. Line doc untouched: it is on the PR's branch, which belongs to the fix row.
For the owner: the claim that the stop costs a slow scroll about 0.3 s is still measured and true. So is the claim that the second commit's scroll ties today's. What is not yet shown is why. The download logs give the second commit the same double download of an image, only somewhat smaller. The page and the PR must stop saying the second commit removes it, until a run shows that.
