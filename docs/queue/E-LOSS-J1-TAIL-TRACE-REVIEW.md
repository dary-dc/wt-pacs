state: started
started: 2026-12-24 12:32 UTC
heartbeat: 2026-12-24 12:36 UTC
by: Puam4uEU
outputs: (none yet)

## Plan
Decided: whether E-LOSS-J1-TAIL-TRACE's verdict (E's LOSS J1 tail is one connection's, made by `bbr`'s overshoot; nothing in E to fix) stands on its rows. Blind, §Reviews, on `claude/one-downloader-trial` `c355f10b1` (PR 771).
1. Each protocol (`896618566`, `dd481e4c2`, `9aed86c99`) pushed before its rows' first visit: commit times against the rows' stamps.
2. The rows are what the page says (arms, cells, visits, voids, tree `3c720971d` + patches); the numbers recomputed from the rows (`tail.py` and an independent read): the >1.2 s split, cwnd, losses, ES 4/12 vs E 7/12 vs PRS 0/12, the bound's medians.
3. Does the inference hold: ES keeping the tail rules out send order and rank only if ES stopped the exact frame early enough (the stop times against the jump); is "the controller" the only cause left (theory vs measured labelled).
4. The claim inside the fixtures (one container, relay LOSS, dbts_b1, not counted); is any arm below its best.
5. The brief's correction (ONE-DOWNLOADER-RECOUNT-REVIEW M1, M2) applied in place on the page.
6. Nothing outside the brief changed (no product code); line-doc size on the merged tree; comment budget.
Output: `docs/queue/E-LOSS-J1-TAIL-TRACE-REVIEW/findings.md`, ending "ready to merge: branch, commit" or fix rows appended. Not merged (row: "not merged").

## Resume

2026-12-24 12:36 UTC: rows recomputed (tail.py byte for byte), order ok; found B1 (brief's M1/M2 correction not applied), M1 (cwnd built before the press, not by the exact frame), M2 (PRS losses are its view connection's). Next: findings.md + press.py in docs/queue/E-LOSS-J1-TAIL-TRACE-REVIEW/, fix rows appended, done
2026-12-24 12:32 UTC: claimed. Next: the brief.

## Result
