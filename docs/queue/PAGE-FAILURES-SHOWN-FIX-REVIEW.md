state: started
started: 2026-12-25 19:07 UTC
heartbeat: 2026-12-25 19:19 UTC
by: EdxWdeCa
outputs: (none yet)

## Plan

Blind review of PR 903 (`claude/page-failures-shown-fix` 44df77d45) against PAGE-FAILURES-SHOWN-FIX's brief, fixes (1)-(8).
1. Read the diff from `claude/page-failures-shown` and from `claude/release-v0`: nothing outside the brief, each fix the
   simplest form at the place the text is made, what each removes.
2. Rerun the claims: `client/viewer/failure-check.mjs` at 412 px touch and 800 px on the fix (green) and on
   `claude/page-failures-shown`'s tip (red); the series and level checks; `downloader.test.mjs` 20x under load.
3. Redo mutants: at least one per fix, my own, each must fail a test.
4. The five readings on the page: a screenshot of the status line (and the slice mark) for each, read as a reader.
5. CI: read PR 903's runs; run `scripts/gate.sh --quick --brief` here, naming what it cannot run.
Ends "ready to merge: branch, commit" or appends fix rows + review. Not merged (row's table line).

## Resume

2026-12-25 19:19 UTC: 19:45 UTC: failure-check green on 44df77d45 (both widths), 20 asserts red on claude/page-failures-shown 0a6d99cc0; screenshots of the five readings at 412 touch/800/1920 in /tmp/claude-0/shots. Next: own mutants, one per fix; downloader test 20x under load; findings
2026-12-25 19:09 UTC: 19:25 UTC: diff read (eb4a213ea vs claude/page-failures-shown, merge 44df77d45's resolution); release build of series-server/pack-series running in /tmp/claude-0/fix (CARGO_TARGET_DIR=/tmp/claude-0/target). Next: failure-check on fix and on old tip, mutants, screenshots
2026-12-25 19:07 UTC: claimed. Next: the brief.

## Result
