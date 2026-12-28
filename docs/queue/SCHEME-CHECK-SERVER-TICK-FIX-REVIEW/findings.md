# SCHEME-CHECK-SERVER-TICK-FIX-REVIEW: findings (2026-12-28)

Reviewed blind: SCHEME-CHECK-SERVER-TICK-FIX's four commits on `claude/iphone-scheme-check-stall` (PR 1084, draft, into
`claude/iphone-named-buffer-link`): `be7d8c4c3d` (code, test, gate step), `0520fe6ba9` (page, app line), `d009886664`,
`3213a078b5` (app line). `40c5f73fcf`, `50517b66eb`, `bd8c3db96f` on the same branch are SCHEME-CHECK-RUNTIME-BUSY's, not
reviewed here. Fixtures as the work's: run 52218094606, `dbts_a1`, iOS 27.2 simulator, one `xcode-27` runner (3 cores),
loopback relay, 9 visits; behaviour only, no iPhone's time. Scripts beside this file: `python3 -I <script>
<run>/host lab/viewer-shell/ios`; `bash mutate.sh lab/viewer-shell/ios`.

## What holds

* **The new share recomputed (*derived*, `recheck.py`: a 1 ms bitmap of the time not in a 50 ms sleep, no import of
  `tick_windows.py`).** Thread past due or outside its sleep 95.4, 89.5, 87.3, 77.9 (path 12, on time), 96.8, 99.0,
  92.6 % of the seven longest gaps (3137, 3821, 1180, 453, 6133, 4932, 3374 ms, from `path.jsonl`); 80.6 % of the 798 s
  run, 3 100 wakes. As `tick_windows.py` prints and the page quotes (95, 90, 87, 78, 97, 99, 93 %; 81 %). Past due alone
  reproduces the rule's 37, 73, 54, 78, 43, 97, 45 %.
* **The pre-registered reading untouched.** `be7d8c4c3d` adds `busy` and `PERIOD_MS` and two print clauses; `verdict`,
  `run_verdict`, `stalled`'s use and the thresholds are unchanged; the run still prints "unsettled (runner 3, server on
  time 1, unsettled 3)". The page's protocol section (§The server's own tickers (protocol)) is not touched; the results'
  verdict reads "Unsettled by the rule fixed before the run" as before.
* **The retraction in place, not dropped.** Both claims struck with `~~`, each dated "retracted 2026-12-28, the
  tickers' review, B1" beside the corrected text; the struck next-row sentence kept, replaced by a pointer to §The
  runtime's busy time. The spans' figures hold (*derived*, `spans.py`): median 0.2 ms, 61 over 100 ms, longest
  2 248 ms; in 7 of the 8 longest (667 to 2 248 ms) the task woke inside, up to 1 414 ms late.
* **The test bites.** `tick_windows_test.py` passes; seven mutants of `busy` (outside-sleep span dropped, past-due span
  dropped, period not subtracted, lateness ignored, no union, no clip, the union's end not advanced) each fail it.
* **Nothing in `server/` changed by the fix.** The four commits touch `lab/viewer-shell/ios/tick_windows*.py`,
  `scripts/gate.sh`, the page and `docs/lines/app.md` only (`server/` changes on the branch are `50517b66eb`,
  `bd8c3db96f`, the next row's).
* **Old choices.** `docs/app`, `docs/native`, `docs/client`, `docs/lines` grepped for the runtime reading: only the struck
  text and the app line, which now reads "unsettled; a thread held".
* **Merge.** `3213a078b5` merges clean onto `claude/iphone-named-buffer-link` (scratch tree); every line doc within
  12 288 bytes (`docs/lines/app.md` 12 276); comment budget ok.
* **Not run.** `scripts/gate.sh --quick` stops at its prerequisites (no WASM build in this container); CI's gate does not
  run on a PR into that branch.

## Minors (for the gathering row; none blocks)

* **m1:** the page's "1 840, 2 249 and 1 540 ms of the three unsettled gaps" (carried from the earlier review's
  `unaccounted.py`) sums the spans whose ending wake falls in the gap, unclipped; the time inside the gaps is 1 840,
  3 284 and 1 614 ms (`spans.py`). Path 13 is understated by a second; the shares (from `busy`) are right.
* **m2:** the new share is the time the thread is not in its 50 ms sleep, so it does not depend on the lateness column
  (zeroed: 95, 90, 87, 72, 97, 99, 94 %; `recheck.py ... on-time`) and cannot by itself split a late wake from a long
  write. Its background is high: over the 250 3 s spans outside the windows a median 80 %, all 250 at or over the rule's
  50 %, 42 at or over 87 %. So "by the rule's thresholds on this share every late window would read runner" holds for
  every span of the run, and path 5's 87 % is matched by a sixth of the background. The retraction stands (the three
  unsettled windows, 93 to 97 %, are above the background, not below it as the struck claim said); the page could say
  the thresholds do not discriminate on this share.

**Ready to merge: `claude/iphone-scheme-check-stall`, `3213a078b5`** (the fix's commits; not merged by this row).
