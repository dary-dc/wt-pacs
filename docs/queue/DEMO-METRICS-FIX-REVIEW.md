state: done
started: 2026-12-02 19:26 UTC
heartbeat: 2026-12-02 19:54 UTC
by: pxZmfqNW
outputs: PR 470 body §Re-review (DEMO-METRICS-FIX-REVIEW), copy docs/queue/DEMO-METRICS-FIX-REVIEW/findings.md; gate.txt; mut-review.sh; fill-review-*.tsv and *.summary.txt; rows DEMO-METRICS-FIX-2 and -FIX-2-REVIEW appended. PR 470 not merged.
## Resume
Done. Nothing more is owed by this row. DEMO-METRICS-FIX-2 resolves B3. It also owes the line-doc entry: this session was refused a push to claude/demo-metrics, so docs/lines/client.md there does not yet record this re-review. Text for it: "Re-reviewed (DEMO-METRICS-FIX-REVIEW): B1, B2, M1 and m1 closed; mutants 9 of 9, plus 4 of 5 more (the fifth equivalent); gate green on the tree as of 23367a270; timed against it, no slowdown; not merged, because PR 466 removed the page view meanwhile and five files conflict (B3)."
## Result
* Not merged. One blocker (B3): PR 466 merged into claude/eval-release (f939a78bf) during this review, so 5 files now conflict (controller.js, view.js, check.mjs, client/README.md, docs/lines/client.md). The page View that carried metrics() is gone. These conflicts are structural, so the author resolves them (DEMO-METRICS-FIX-2).
* Earlier findings B1, B2, M1 and m1 are closed. The 914ebb386 merge of 23367a270 was pushed after the fix with no ledger claim; it was read and is correct.
* Mutants (measured): mut.sh killed 9 of 9. Of the review's own 5, 4 were killed; the fifth (cache reads timed as wire) is equivalent.
* Gate (measured): the full gate is green on 23367a270 merged with the PR. Docker Hub answered 429 for the decoders' base, so the same sha256 was pulled from mirror.gcr.io, and the rebuild matched the committed bytes. The absence checks were run by hand: OK. The usual steps were skipped by name. This does not cover f939a78bf.
* Timed (measured), interleaved against 23367a270: no slowdown on any cell. Worker fill: panel off +11 [-12, +27], on +4 [-6, +24] (48 rounds; floor +4 [-8, +19]). The page view's +12 ms first picture from the fix's timing does not reappear (-2 [-6, +5]).
* Fixtures and limits: one synthetic 200-frame HTJ2K grey-16 series over loopback; headless Chromium on SwiftShader; a 4-core cloud container shared by server and browser; v0's keep part never runs; no getStats, phone, real link or Firefox.
* For the owner: the panel is correct and costs nothing measurable. It missed the merge only because the old page view was removed under it while it was being checked. A short follow-up moves its few page-view lines onto the remaining view; then it is re-checked and merged.
* Owner decisions: none.
