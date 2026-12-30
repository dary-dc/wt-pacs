state: done
started: 2026-12-30 21:33 UTC
heartbeat: 2026-12-30 21:41 UTC
by: Qgf7gisJ
outputs: docs/queue/LIST-UNDER-WAY-LIMIT-REVIEW/findings.md (ledger c46369971); fix rows ad0f471cb, bedb39c97, c46369971; PR 1103 reviewed, not merged

## Plan

Blind review (§Reviews of queue-measure-2026-12-22.md; this row wrote none of LIST-UNDER-WAY-LIMIT). Read against its brief and plan:
1. Predictions pushed before the first counted run: 0cef06e49 precedes every jsonl commit; rows are what the page says.
2. Model code (lab/want-message/model): each limit implemented as the page says; the drop/rtt/loss conditions right; a mutant of each limit changes the rows.
3. Recompute the page's headline figures from under-way.jsonl (rerun under_way.py; regenerate a few cells with run.mjs).
4. Claims inside the fixtures (model only, links up to 103 Mbit/s); every candidate at its best (no arm losing to its build); sources quoted verbatim.
5. Rules: figures labelled, earlier figures greped, line doc within size.
Ends "holds" or fix rows (+ their reviews) appended to docs/queue-list-2026-12-30.md. Findings in docs/queue/LIST-UNDER-WAY-LIMIT-REVIEW/findings.md on the ledger. Not merged.

## Resume

2026-12-30 21:37 UTC: 22:00 UTC: rows reproduced byte for byte (2842/2842), under-way.txt and -cells.txt recomputed identical, P3/P7 counts checked, mutants of the window and 1 MB limits change the rows. Found: window size not scanned; at a=0 1 MB ties or beats 2 MB, at a=25 ms 1 MB idles 16 cells (c725 rtt x3), 2 MB none. Next: findings.md, fix rows
2026-12-30 21:34 UTC: 21:45 UTC: plan pushed; read page, model diff; predictions precede rows (0cef06e49 < 98a30f45b < ee3bf954e), §1-2 unchanged since. Next: recompute under_way.py, regenerate cells with run.mjs, a 1 MB window arm, then findings.md
2026-12-30 21:33 UTC: claimed. Next: the brief.

## Result

Ends with fix rows (B1, B2, m1–m3): LIST-UNDER-WAY-LIMIT-FIX and LIST-UNDER-WAY-LIMIT-FIX-REVIEW appended; ORDERED-LIST-LIMITS-BUILD now also needs the fix's review. Findings: `docs/queue/LIST-UNDER-WAY-LIMIT-REVIEW/findings.md`, with `size-scan.md` and `quinn-count.patch`.
Reviewed blind: `claude/list-under-way-limit` `fd01909a5` (PR 1103, not merged) and the ledger page. Predictions (`0cef06e49`, 21:18) came before the arms' code (21:20) and the rows (21:23), and §1–§2 are unchanged since.
Rerun at the tip: `under-way.jsonl`'s 2 842 rows came back byte for byte, `under-way.txt` and `-cells.txt` are identical, and the behind, idle and prediction counts match. Mutants (the window ignored, the 1 MB clause removed) are killed by the rows.
* B1: quinn-proto 0.11.19, the product's version, counts the send window as storage retained, acknowledged bytes included, until a written segment is acknowledged whole. The server writes a frame as one segment (`link.rs:305`). The page's "byte-exact" reading is wrong, and its doc quote is not in 0.11.19. With the model counting that way, S+w2MB idles the link in 136 of 252 cells (up to 1.08 s), and S+w4MB in 29.
* B2: the window's size was never scanned, and the grid has no acknowledgement delay. At a = 0, 1 MB ties or beats 2 MB. At a = 25 ms, 1 MB idles 16 cells and 2 MB none, so the stated reason for 2 MB is not what the rows show.
* m1: the measured +17.8 % CPU per MB of a 768 KB window is not weighed. m2: "quinn's 8 MB" is the model's fitted window (quinn's own is 10 MB). m3: the grep of earlier figures is not reported.
Scope: a deterministic model at one visit per cell, so reproducing it shows the rows come from the code, not that the model is right. The quinn count was rerun approximately: no loss holes, loss not run. quinn sources were read from the crates.io tarballs. No gate was owed: nothing was pushed to a code branch.
**For the owner:** the page's numbers reproduce, but its model of the library's cap frees room faster than the library the server ships does. Modelled as the shipped library behaves, the 2 MB cap idles the connection in about half the cases. Writing each image in smaller pieces is the likely remedy, and the fix row simulates it before the spec's step is fixed.
