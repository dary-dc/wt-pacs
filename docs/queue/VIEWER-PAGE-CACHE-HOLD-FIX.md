state: done
started: 2026-12-27 06:05 UTC
heartbeat: 2026-12-27 07:00 UTC
by: LdfLWXmD
outputs: claude/viewer-page-cache-hold-fix 82a68ffc00, PR 1065

## Resume

2026-12-27 06:51 UTC: waiting on CI gate for PR 1065 at 82a68ffc00; next: ledger done
2026-12-27 06:30 UTC: fix measured (run 52066942528: fix 0/30 refused, unchanged 20/30), rows and result pushed, draft PR 1065 at 82a68ffc00; next: read CI gate on PR 1065, then ledger done
2026-12-27 06:20 UTC: waiting on run 52066942528 (page-cache-hold-fix, dea04a9074); local gate cannot run (WASM pkg missing, its build downloads tools); next: artifact page-cache-hold-fix-rows -> lab/page-cache-hold/rows-52066942528.tsv, result in admission.md, draft PR into claude/release-v0, read CI gate
2026-12-27 06:09 UTC: fix da2e3de60c, workflow dea04a9074 pushed; next: wait page-cache-hold-fix run, download artifact page-cache-hold-fix-rows, commit as lab/page-cache-hold/rows-<run>.tsv, write result in admission.md
2026-12-27 06:08 UTC: design and protocol pushed at e7d4ca85be (admission.md §2026-12-27 ending a left page's sessions); next: fix commit (viewer.js beforeunload close + reopen, View.close idempotent), workflow page-cache-hold-fix.yml, interleave.sh with viewer.js
2026-12-27 06:05 UTC: claimed. Next: the brief.

## Result

Design first: docs/transport/evidence/admission.md §2026-12-27 "ending a left page's sessions before Chromium 141 checks it", pushed at e7d4ca85be before the counted run. It weighs four candidates against quoted sources. visibilitychange fires after pagehide (HTML standard, unload step 10.3), so it is ruled out. A synchronous wait in pagehide needs cross-origin isolation the product lacks, so it is ruled out. A main-thread session undoes the downloader-in-a-worker design, so it is ruled out. That left closing on beforeunload, or doing nothing.
Chosen: viewer.js also calls view.close() on beforeunload. View.close() is now a no-op the second time. A navigation that unloads nothing (204, download) reloads the page at the reader's next touch or key. Fix da2e3de60c.
Measured: run 52066942528, Chromium 141.0.7390.37 (playwright 1.56.1), ubuntu-24.04, interleave.sh 30 against 30, seed 20261227, with viewer.js added to the files it swaps. Unchanged page (the fix's mutant): refused 1 s after the leave in 20 of 30, restored 9. Fix: refused 0 of 30, restored 30 of 30. Other ways of leaving: 0 refused in either arm. Rows: lab/page-cache-hold/rows-52066942528.tsv.
Scope: loopback, one page at a time, --max-sessions-per-address 1, a leave by goto about:blank. Not measured: a leave that fires no beforeunload, the touch-reload path (no test), Chromium 159 under the real cache with the change, other engines. Behaviour only.
Gate: not run in the container (the WASM package is missing and its build downloads tools); CI on PR 1065 at 82a68ffc00 is green: gate native, lab, product (the --leave stand-in), deploy.
Line doc within size on the tree merged onto claude/release-v0 (12 283 bytes).
For the owner, in plain words: the page now hangs up as the reader starts to leave, not when the old page is put away. On the older Chrome, the reader's place came back in 30 of 30 tries, against 10 of 30 before.
