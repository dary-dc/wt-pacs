state: done
started: 2026-12-27 04:55 UTC
heartbeat: 2026-12-27 06:14 UTC
by: z9XxB1M2
outputs: claude/viewer-page-cache-hold 732267ac4b, draft PR 1061 into claude/release-v0; rows lab/page-cache-hold/; fix row VIEWER-PAGE-CACHE-HOLD-FIX appended

## Resume

2026-12-27 05:55 UTC: 732267ac4b: fix reverted (ff015584a9), rows + verdict + line doc pushed; fix row and review appended (ledger 56495c89b8); next: CI gate on PR 1061 at 732267ac4b, then done
2026-12-27 05:42 UTC: waiting on fix-arm run 52061465239 (60 runs) and CI gate on PR 1061; then rows, verdict, done
2026-12-27 05:23 UTC: draft PR 1061 open; replication 52061154655: 18/30 refused, all not restored (rows in /tmp only so far); local gate cannot run (no WASM client build here: prerequisites stop it); next: fix-arm run on 5bf1c3f61c, CI gate on PR 1061, commit both rows
2026-12-27 05:14 UTC: 5bf1c3f61c: fix (View.close terminates its workers) + interleave.sh 30/arm seed 20261227 pushed; CI run of page-cache-hold on it is the counted fix run; replication 52061154655 (66f9e247e4) also running; next: read both, rows to lab/page-cache-hold/, verdict, gate, draft PR into claude/release-v0
2026-12-27 05:11 UTC: rows of run 52060040182 committed (lab/page-cache-hold/rows.tsv): 17/30 refused, every one in a run not restored; restored 9/9 filled; next: read viewer.js/View.close(), plan the fix arm
2026-12-27 05:00 UTC: 1af1acb729 pushed: workflow page-cache-hold runs 30 counted runs on CI; next: read the run, commit rows to docs/queue/VIEWER-PAGE-CACHE-HOLD/ on the ledger, verdict in admission.md; fix arm only if refusals
2026-12-27 04:57 UTC: protocol 06867edfcd pushed on claude/viewer-page-cache-hold; next: local smoke of lab/page-cache-hold/repeat.sh, then push it with .github/workflows/page-cache-hold.yml (30 counted runs on CI)
2026-12-27 04:55 UTC: claimed. Next: the brief.

## Result

Measured (behaviour only; GitHub ubuntu-24.04 runner, playwright 1.56.1's Chromium 141, loopback, the gate's 3-frame grey-16 series, TS client, --max-sessions-per-address 1; protocol pushed first at 06867edfcd, the fix's arm at b0ef3ea650):
- Unchanged page, 90 runs over three workflow runs (52060040182, 52061154655, 52061465239): the next page was refused 1 s after a leave into the real cache in 56 runs. Every refusal came in a run whose page was not kept (56 of 64). Kept pages gave the place back 26 of 26. Without the cache: 90 of 90 fine.
- The prediction (refusals only when the page is kept) was refuted the other way round.
- Fix tried, View.close() terminating the workers at once (5bf1c3f61c), 30 against 30 interleaved (seed 20261227): refused 30 of 30, at every way of leaving. The gate's --leave on CI was red too (run 52062347360). Reverted at ff015584a9: on 141 a terminated worker's session is not closed.
- Outputs: claude/viewer-page-cache-hold 732267ac4b, draft PR 1061 into claude/release-v0. Rows: lab/page-cache-hold/rows-*.tsv. Evidence: docs/transport/evidence/admission.md §2026-12-27.
- Appended VIEWER-PAGE-CACHE-HOLD-FIX (a design first: an earlier close signal, a wait in pagehide, or a session the page can close itself) and its review.
- Local gate could not run: this container has no WASM client build, so prerequisites stop it. CI's gate on the PR: green at 732267ac4b (run 52065531021, every part).
For the owner: on the gate's older Chrome, when a reader leaves a page and the browser does not keep it, the connection often drops without a goodbye, and the server holds the reader's place for a while (more than half of the tries). That turns a reader away only if their address is already at its limit on a busy server. The quick fix, shutting the page's workers at once, made every leave hold a place, so it was taken back. A proper fix needs a design choice, and it is queued.
