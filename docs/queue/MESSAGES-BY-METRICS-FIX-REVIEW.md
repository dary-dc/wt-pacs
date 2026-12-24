state: done
started: 2026-12-24 22:11 UTC
heartbeat: 2026-12-24 22:16 UTC
by: 2wDMGes3
outputs: claude/work-ledger, 1efc8ffbd, findings for PR 826

## Plan

Decides: whether PR 826 at 26fc4090f closes B1–B3 of the review's findings with no blocker left; not merged (row).
(1) B1 first: read quinn 0.11.x `SendStream::stopped()` and `link.rs` `Media::send`; does "open" = finished and unacknowledged leave no frame lost when the page lets a frame go (acknowledged, not yet read by the page) and names it again; the server's skip rule read against that case.
(2) Whether the recommendation moved with the evidence: the first push, the reviewed version, and now; the plain words and the table against B2's slowest steps.
(3) B2, B3: every changed number recomputed (the rows for metric 2; `wantOrder` counts by a script in scratch).
(4) m1–m5 taken or said; nothing outside the page and its line doc changed (diff 7efe36686..26fc4090f); line-doc size on the merged tree.
Ends "ready to merge: branch, commit" or fix rows appended. Nothing run beyond counts.

## Resume

2026-12-24 22:14 UTC: 2026-12-24 22:35 UTC: rows' slowest steps, sums, K/T table, wantOrder counts (1 998, 1 026, 2/3 lists) recomputed: hold; quinn 0.11.11 stopped() quote verbatim; found: the skip-as-open rescue is the stall path, which moves to WebSocket (downloader.js lost); recommendation's theory claim contradicts §3.2; next: line-doc size on merged tree, findings, fix rows
2026-12-24 22:12 UTC: 2026-12-24 22:20 UTC: read the findings, the page at 26fc4090f; next: quinn stopped() and link.rs, downloader stallMs/again, the rows' slowest steps, wantOrder counts by a scratch script
2026-12-24 22:11 UTC: claimed. Next: the brief.

## Result

Blind review of `docs/design/protocol-metrics.md` at `26fc4090f` (PR 826 into `claude/ideal-protocol`), not merged; findings in `docs/queue/MESSAGES-BY-METRICS-FIX-REVIEW/findings.md` (1efc8ffbd on the ledger). Nothing measured.
Holds: only the page and its line doc changed; scratch merge onto `claude/ideal-protocol` 68db0d66a clean, line docs within size; the quinn 0.11.11 `stopped()` quote verbatim (source); every slowest step, sum and ratio recomputed from `lab/want-message/rows/best.jsonl` by its `summary.py`, the 18 K/T cells, and the whole-series ranges by the product's `wantOrder` (1 998 at 2 000, largest fit 1 026, 2 or 3 lists) (derived). The first review's B2 and B3 are closed.
B1 (stopped(), attack first): no frame is lost for good, but the rescue the page names for a frame let go and named again while still unacknowledged is the 3 s stall, which in the product moves the session to the WebSocket on an unmoved network (`downloader.js` `watch`/`lost`, `fallback` set for the `ts` client, read); a still reader whose last owed frame is the one let go sends no next want under §6's loop (theory).
B2 (the recommendation): rescored by the slowest step, the measured best on r150 is A held (A+, 1.2 s against 2.7–3.1 s unheld), yet the page keeps A unheld without saying why; and its claim that theory gives the unbuilt list the held step contradicts its own §3.2 (the slow unheld steps unexplained).
Minors n1–n3 in the findings. Fix rows appended: MESSAGES-BY-METRICS-FIX-2 and its review. MESSAGES-LIST-OR-RANGES unaffected.
For the owner: the corrections hold up and the arithmetic checks. Your list still loses no image for good, but in one rare case (an image thrown away and asked again within a round trip) the page as it works today would wait three seconds and then switch the whole session to the slower WebSocket connection. And by the page's own new yardstick, the longest single wait, today's messages with the server held back did best on the slow link; the page should say why it still keeps them unheld.
