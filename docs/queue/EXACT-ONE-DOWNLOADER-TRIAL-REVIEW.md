state: done
started: 2026-12-23 19:24 UTC
heartbeat: 2026-12-23 19:33 UTC
by: cuLA6ko9
outputs: findings.md at 527b0cfa6; rows EXACT-ONE-DOWNLOADER-J1-TRACE(+REVIEW) appended

## Plan

Blind review (§Reviews; this session wrote none of the trial) of `claude/one-downloader-trial` at `2f051f131`, PR 771, against
its brief and U:§5 at `b3c5bd4cd`. Not merged. Checks, in order:
1. The page (`9fa61714c`) and pilot findings (`b7e59c657`) precede the first counted row (`11bc7147d`): git dates and the rows' times.
2. The rows are what the page says: arms, cells, forms, rounds, seeded interleave, voids and misses reported.
3. The numbers recomputed from `count-1223.jsonl` by an independent script (not `rule.py`): J1 medians and intervals per form, the rule's decision, bytes sent for each byte needed.
4. The claim stays inside the fixtures; no arm below its best (E's build, PR's, REL's); the post-count commit `8a40b0340` does not change what was counted.
5. Code: the 7 mutants redone, tests rerun (server both feature sets, client unit), nothing outside the brief changed, the simpler form looked for.
6. The two appended rows match what the rows show.
Ends with findings in `docs/queue/EXACT-ONE-DOWNLOADER-TRIAL-REVIEW/findings.md`: blockers with their fix rows appended, or no blocker.

## Resume

2026-12-23 19:27 UTC: 19:27 UTC: plan pushed; checks 1-3 done (page and pilot precede the first counted row by commit time; rows as the page says; J1/press/first picture recomputed independently, match). Candidate blocker: J1's +772 ms not explained by E's own serial rows (J1 asks written in 1 ms, cwnd ~372 KB) and the loser not re-checked for losing to its build. Next: tests and mutants in /tmp/rev (worktree of 2f051f131), then findings.
2026-12-23 19:24 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/one-downloader-trial` `2f051f131` (draft PR 771), not merged: `docs/queue/EXACT-ONE-DOWNLOADER-TRIAL-REVIEW/findings.md`.
* Holds: page and pilot pushed before the first counted row (commit 17:48:27, first row 17:48:38); the 936 rows are what the page says; every ruled figure and the bytes recomputed by an independent script and matching; server and client tests green; 7 of 8 mutants killed; the post-count commit leaves what was counted unchanged; the relay is one shared queue, so PR gets no second link.
* **B1 (blocker)**: E's J1 loss (+0.77 s on DEEP18) is not explained by E's own rows. At the exact ask the window is 0.38 MB, about 0.17 s at 18 Mbit/s (derived), and J1's asks are written within 3 ms in the higher band. The loser was not re-checked once for losing to its build (CLAUDE.md §Measurement). Fix row appended: EXACT-ONE-DOWNLOADER-J1-TRACE and its review.
* Minors: m1, the exact band's call site is untested (mutant survives); m2, PR 771 conflicts on `docs/lines/transport.md` and the merged line doc is 12 478 B, over 12 288; m3, pre-registration 11 s ahead of the count by commit time.
* Fixtures: the trial's (one 4-vCPU container, headless Chromium, software decode, the link relay, `dbts_b1`); the review reran no visit.
For the owner: the trial was run as agreed and its numbers check out. But the reason the one-connection design lost, a jump arriving later, is not explained by its own server readings, so one short trace comes before "two downloaders stay" is final.
