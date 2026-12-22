state: done
started: 2026-12-22 01:52 UTC
heartbeat: 2026-12-22 01:57 UTC
by: exb7SmQy
outputs: claude/work-ledger 11c055bcb: docs/queue/SHORT-TRANSFER-GAP-REVIEW/findings.md; not ready to merge (PR 610); SHORT-TRANSFER-GAP-FIX appended

## Plan

Blind review of claude/short-transfer-gap at 3f531a58c (PR 610) by §Reviews; this session wrote none of it.
1. Pre-registration: page commit 6d2538a4a (and stage-3 addendum 64db478f5) precede every rows commit (git log order, file contents at those commits).
2. Rows are what the page says: arms, rounds, seeded interleave order, fixture fields; misses reported.
3. Recompute every quoted number (S/W-1, A/A, WI, WP, WIP, WB, frame-0 times, ACK counts) from the rows with read.py and an independent script.
4. Claims inside fixtures: one size, one rig (relay not netem), lossless, one browser; "cause" claim scoped.
5. Arms at their best: W vs S configuration fairness (nginx warm vs ours cold?), patch applied, bbr arm.
6. Code: lab-only, nothing outside the brief changed; mutate build.sh's patch check; simpler form.
Output: findings in docs/queue/SHORT-TRANSFER-GAP-REVIEW/findings.md here; "ready to merge" or fix rows. No rig rerun unless a number cannot be recomputed (no netns tools promised here).

## Resume

2026-12-22 01:57 UTC: findings pushed 11c055bcb (B1 warm S connection; m1, m2; FIX rows appended). Next: done.
2026-12-22 01:52 UTC: claimed. Next: the brief.

## Result

1. Blind review of `claude/short-transfer-gap` `3f531a58c` (PR 610): **not ready to merge**; one blocker, two minor: `docs/queue/SHORT-TRANSFER-GAP-REVIEW/findings.md`.
2. Holds: page `6d2538a4a` and stage-3 addendum `64db478f5` precede their first rows; rows match the page (17 rounds, no void); every Results number recomputes from the rows with `read.py`; build.sh's patch check mutated (old git-style patch in a work tree: grep fails as it should); only lab/ and three docs files change; links (3 pre-existing), comment budget, personal paths, lab-absent pass. No CI run recorded on the commit.
3. **B1**: nginx 1.29.8 starts at 12 000 B, as W does (source quoted, `ngx_event_quic.c:315-317`); S's 16 kB first flight is its connection warmed by the page (net log, derived). The verdict's "first flight 10 kB against nginx's 16 kB ... settings" and the plain words contradict the page's own "no cold S arm" caveat, and the real path's corrected reading had ruled a warm start out there (frame 0 tied; here it does not). Pacing's −4.8 % stands as measured.
4. m1: frame-0 prediction refuted for WB (168 ms) and WP moved 21 ms; m2: the gap's size reproduced, not its shape.
5. Appended SHORT-TRANSFER-GAP-FIX (a cold S arm, pre-registered; verdict corrected in place) and its review.
6. Fixtures of the review: the work's committed rows and traces; nginx 1.29.8 source from nginx.org; nothing rerun on a rig. The transport line doc is on the work's branch, not pushed by a review.

**For the owner, in plain words**: the numbers are right, but the explanation is not yet. nginx starts with the same 12 kB window as our server; it sent 16 kB first here only because the test let nginx's connection warm up on the page before the timed download, while ours started cold. So about half the gap is the test's setup, not a setting of ours. Pacing (about 40 ms) is a real cost of ours on this rig. A fix row re-runs with a cold nginx connection before any initial-window decision (T2) leans on this result.
