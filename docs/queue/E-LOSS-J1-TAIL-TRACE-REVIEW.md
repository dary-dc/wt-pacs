state: done
started: 2026-12-24 12:32 UTC
heartbeat: 2026-12-24 12:37 UTC
by: Puam4uEU
outputs: findings at claude/work-ledger 72d88884d (docs/queue/E-LOSS-J1-TAIL-TRACE-REVIEW/); reviewed claude/one-downloader-trial c355f10b1, PR 771; fix rows appended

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

Done, one blocker. Not ready to merge: `claude/one-downloader-trial` `c355f10b1` (PR 771). Fix row E-LOSS-J1-TAIL-TRACE-FIX and its review were appended. Not merged.
Findings: `docs/queue/E-LOSS-J1-TAIL-TRACE-REVIEW/findings.md`, with `press.py` and `press.txt`. Nothing was rerun; every figure was derived from the committed rows.
Order: each of the three protocols was committed before its first visit (02:15:55/02:16:04, 02:20:06/02:20:15, 02:24:38/02:24:59). None of the three runs is counted.
`tail.py` reproduces the three `.txt` files byte for byte. Every figure on the page checks against them. No product code changed. The line doc is 12 282 bytes on the tree merged onto `claude/one-connection-trial` (one line-doc conflict); the comment budget passes.
B1: the correction the brief carried from 02:11 was not applied. The page and §For the owner still say "a third at 1.4-1.8 s" and "no later on the lossy one". The rows give E 19 of 48 at 1.23-2.23 s and PRS 0 of 48 over 1.2 s.
M1: the page says the exact frame's 2 MB built the cwnd. It did not: the cwnd was already 0.44-0.98 MB at the exact frame's write. PRS's view connection reaches 0.49-1.11 MB without carrying that frame. So the controller's overshoot comes first and E sends the 2 MB into it. The verdict stands.
M2: PRS's loss counts are for its view connection only. Its exact connection lost at most 40 packets over the jump.
m1: the heading names the row. n1: ES's burst rate is not resolved at 12 visits.
Line doc not touched: the branch is not this row's.
Fixtures: one 4-vCPU container, headless Chromium, software decode, the link relay's LOSS form, `dbts_b1`, 12 uncounted visits per arm. These are this container's times, never a reader's wait.
For the owner: the trace's conclusion holds. One downloader's slow jumps on the lossy link come from today's congestion controller, not from how one downloader was built. With the loss bound on, the slow jumps disappear. Two things in the write-up are wrong, though. First, the page you read still gives the old size of the slow tail: it is 4 in 10 jumps, up to 2.2 s. Second, the connection was already sending too much before the lossless frame started. A fix row corrects the page.
