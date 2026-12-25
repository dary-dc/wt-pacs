state: done
started: 2026-12-25 19:07 UTC
heartbeat: 2026-12-25 19:36 UTC
by: EdxWdeCa
outputs: review of claude/page-failures-shown-fix 44df77d45, PR 903; findings in docs/queue/PAGE-FAILURES-SHOWN-FIX-REVIEW/; PAGE-FAILURES-SHOWN-FIX-2 appended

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

2026-12-25 19:28 UTC: 20:05 UTC: found: PR 903's CI gate (product) red at check_links (2 paths in the evidence page, from PR 883); own mutants 15, one survived (controller #progress whole-withheld arm); downloader.test.mjs fails under heavy load on 44df77d45 (a 10 s decoder deadline, PR 893's guard). Next: interleave downloader test fix vs claude/release-v0 under 8 busy loops, then findings
2026-12-25 19:19 UTC: 19:45 UTC: failure-check green on 44df77d45 (both widths), 20 asserts red on claude/page-failures-shown 0a6d99cc0; screenshots of the five readings at 412 touch/800/1920 in /tmp/claude-0/shots. Next: own mutants, one per fix; downloader test 20x under load; findings
2026-12-25 19:09 UTC: 19:25 UTC: diff read (eb4a213ea vs claude/page-failures-shown, merge 44df77d45's resolution); release build of series-server/pack-series running in /tmp/claude-0/fix (CARGO_TARGET_DIR=/tmp/claude-0/target). Next: failure-check on fix and on old tip, mutants, screenshots
2026-12-25 19:07 UTC: claimed. Next: the brief.

## Result

Done: review of `claude/page-failures-shown-fix` 44df77d45, draft PR 903; not ready to merge. Findings: `docs/queue/PAGE-FAILURES-SHOWN-FIX-REVIEW/findings.md`.
B1: CI's gate (run 51822733032) is red on PR 903's head at `check_links.py`. Two paths in the evidence page, carried from PR 883, name files on other branches without a commit. The rest of the product gate never ran, but the fix's Result says CI did not run.
M1 (measured, 8 busy loops on 4 cores): `downloader.test.mjs` failed 20 of 20 runs on the head. Interleaved, 5 runs each: the head failed 5 of 5, `claude/release-v0` 9c7399ff8 failed 5 of 5, and eb4a213ea passed 5 of 5. A release-side world leaves a decoder owing a frame, so (8)'s "20 of 20" holds before the merge only.
m1: 15 mutants of my own, and 14 fail a test. The survivor is `#progress`'s arm for a level series' refused whole. m2: (5) names the series only inside a URL with "404", so its wording is added to PAGE-REFUSAL-SEEN's brief.
Rerun green: failure-check at 412 px touch and 800 px (its 20 asserts fail on 0a6d99cc0); level, early-key, finger and series checks; the gate's 42 node test files. The gate itself was not run here (no transport WASM). Fixtures: headless Chromium, SwiftShader, the check's 3-frame series; behaviour only, no phone.
The five readings on the page (screenshots in the folder): (1) to (4) read right; (5) is right but technical, and on a phone the page is black (already queued).
Appended: PAGE-FAILURES-SHOWN-FIX-2 (B1, M1, m1 on PR 903's branch) and its review.
For the owner: the fixes do what they promise. A failed picture now says why, over the picture, on a phone too. Frame numbers match, the fill ends, and a graphics error clears. Two things stop the merge. The automatic checks on the pull request fail on two references in its notes. One test of the release branch fails when the machine is busy. Both are queued to be fixed.
