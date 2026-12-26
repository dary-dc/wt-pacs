state: done
started: 2026-12-26 13:07 UTC
heartbeat: 2026-12-26 13:11 UTC
by: u1LhpASZ
outputs: claude/work-ledger b804c591f (findings; fix row appended); reviewed claude/frame-buffer-reuse 20734025a, PR 987, not merged

## Plan

Decided: a blind review of `claude/frame-buffer-reuse` 20734025a (PR 987, docs only), not merged (the row's line).
1. Sources: each quoted Chromium, WebKit and man-page line as the page gives it; the client lines it cites at the branch.
2. Numbers: recompute the fixture table, the 1.385/1.271 factors from PR 931's second-clause rows, every gesture cell.
3. Advocate for reuse: where the page's gestures or links under-count a gain (links past p50, other let-go paths, WebCodecs).
4. Advocate for leaving it: where the 11.4 % over-counts what a hand-back saves; the hand-back's races and its cost.
5. The brief's rule applied as written; design.md, design.html and the line doc agree with the page.
Ends "ready to merge: branch, commit" or a fix row and its review appended to the queue file. Checked by: the findings file
on the ledger, every number labelled.

## Resume

2026-12-26 13:07 UTC: claimed. Next: the brief.

## Result

Not ready to merge: one blocker, B1, on `claude/frame-buffer-reuse` 20734025a (PR 987, docs only); not merged, as the row's line says.
Rechecked: every Chromium, WebKit and man-page quote verbatim at the tags named; the client lines cited at the branch; the fixture table, the 1.385/1.271 factors (PR 931's second-clause rows) and every gesture cell recompute (derived).
B1 (advocate for reuse): the page says the first pass past the window is always paced by the link, from cellular p50-p90 only. On link-conditions.md's fast Wi-Fi (world p90 468, US median 387 and up) and US cellular p90, `dbts_b1`'s 2.15 MB frame arrives in 28-44 ms against 36-50 ms of decode, so the decoder sets the pace there: a more common gesture than the one case the page keeps.
m1-m7: WebCodecs' fresh buffer; frames replaced or dropped and not only evicted; the 1.205 ms an upper bound (warm kept buffer); no cache copy on a re-scroll (1.340/1.226); the reopening cell should name Chromium on Android, with WebKit untraced; a frame queued for its first paint; battery and memory left out of the plain words.
Appended: FRAME-BUFFER-REUSE-THEORY-FIX and its review. The findings: docs/queue/FRAME-BUFFER-REUSE-THEORY-REVIEW/findings.md. Nothing run; no gate (no merge, docs only). The client line doc is the fix's to update, on its own branch.
In plain words: the analysis is careful and its sources and sums hold. But it assumed the network is always slower than decoding when a reader scrolls into a big series for the first time. On a fast Wi-Fi it is not, so the case where reusing memory could help is more common than the page says. The page needs that corrected before anyone relies on its "no change". The conclusion may well stay the same.
Owner's decision: none.
