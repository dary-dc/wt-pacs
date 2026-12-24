state: done
started: 2026-12-24 20:49 UTC
heartbeat: 2026-12-24 21:18 UTC
by: HwWrCrs3
outputs: reviewed claude/readers-devices f10a295e8 (PR 825), ready to merge; CI gate run 51665032227 green on claude/release-readers-devices-review; docs/queue/READERS-DEVICES-REVIEW/findings.md

## Plan

Blind review of claude/readers-devices f10a295e8 (PR 825) against READERS-DEVICES's brief and §Reviews. Decides: ready to merge, or fix rows.
1. Brief coverage: physicians / radiologists / people at large kept apart; several regions; workstations; iOS versions; what no source covers; two or three plain sentences at the top with 30/50/70 %.
2. Sources: re-fetch each quoted address where reachable; quotes verbatim, dates, country, sample; numbers recomputed (regional shares).
3. Code: deploy/visit_devices.py and its test rerun; the 4 mutants redone; the visit-report fields it reads exist in client/viewer/telemetry.js; the simpler form looked for; gate step wording.
4. Nothing outside the brief changed; no customer, place or person name; comment budget; line-doc size on the merged tree.
5. Ends "ready to merge: branch, commit" or appends fix rows and their reviews.

## Resume

2026-12-24 21:03 UTC: 2026-12-24 21:03 UTC: waiting on CI gate run 51665032227 (claude/release-readers-devices-review = f10a295e8); findings 87ad7963e; next: its conclusion, then ledger.py done
2026-12-24 20:52 UTC: 2026-12-24 21:20 UTC: findings.md pushed 87ad7963e (no blocker, m1-m5, n1); next: CI gate run on claude/release-readers-devices-review (gh api actions/runs?branch=...), then ledger.py done ready to merge
2026-12-24 20:52 UTC: 2026-12-24 21:15 UTC: sources re-fetched (all figures match; denominators China 113, Iran 62 not stated; Turkey table unlabelled), gate --quick stops at missing WASM pkg (container), visit_devices test run; pushed claude/release-readers-devices-review = f10a295e8 for CI's gate; next: read that run, write findings.md, done ready to merge
2026-12-24 20:50 UTC: 2026-12-24 21:00 UTC: plan pushed a200ea3f5; code read: tests pass, 8 mutants killed, release tip ancestor, line docs within size; next: gate --quick --no-browser, sources re-fetched, findings.md
2026-12-24 20:49 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: claude/readers-devices, f10a295e8 (draft PR 825 into claude/release-v0).
CI's gate on that commit, pushed as claude/release-readers-devices-review: run 51665032227, every job green (product, lab, native, deploy). This container's gate --quick stops at its prerequisites (no WASM pkg); the new test step was run directly and passes.
Sources re-read today: every figure the page quotes from StatCounter (4 pages), the three PMC papers, WebKit, the Safari 26 notes, Apple's App Store page and one workstation sheet matches. The four other StatCounter pages, one PDF and two pages that refuse automated readers were not re-read.
Code: 8 mutants of deploy/visit_devices.py, each fails its test. The fields it reads are what the page sends, and every send is a full report. Nothing outside the brief changed, and the merged tree equals the branch.
Minors, doc wording only, no fix row (findings.md): m1 the China and Iran shares are of 113 and 62 phone owners, not of 125 and 65; m2 the Turkish table's Android 69 and iOS 61 are not named; m3 docs/app/ has no design.md, and the result sits in a line doc; m4 vendors' names appear in two source addresses; m5 the count covers only readers who chose Send. n1: a report without a device would count as "computer".
In plain words: the page reports public figures correctly and marks them honestly as old and small. Its count command works and is tested. The two known miscounts, iPads counted as Macs and iOS 26 counted as iOS 18, already have their fix row.
For the owner: m3 and m4 are yours. Which design should own "which phone first"? And may a source's address carry a vendor's name?
