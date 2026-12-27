state: done
started: 2026-12-27 02:28 UTC
heartbeat: 2026-12-27 04:21 UTC
by: NfQm73tL
outputs: claude/viewer-page-cache-test 562a1f7e45, draft PR 1049 into claude/release-v0; ledger rows docs/queue/VIEWER-PAGE-CACHE-TEST/

## Resume

2026-12-27 04:20 UTC: 562a1f7e45 (final) gate (product) still running on CI; next: done
2026-12-27 04:14 UTC: 562a1f7e45 (final, reverts + docs) on CI; next: done
2026-12-27 04:04 UTC: C15 678e6021f4 red on CI at all three ways; reverted + docs at 562a1f7e45 on CI; rows on ledger 697cab856e; fix row appended; next: CI read, line doc, done
2026-12-27 03:53 UTC: f19bdf0092 green on CI; C14 64dca31961 red at its assertion; C15 planted 678e6021f4 on CI; docs in stash; next: revert + docs push, fix row
2026-12-27 03:35 UTC: f19bdf0092 (events stand-in) on CI; docs written, not pushed (would cancel the run); next: C14, C15 pushes
2026-12-27 03:22 UTC: real cache flaky on CI 141 (1 of 2 unmutated runs not restored); test now sends the events, local 159 base 6/6 green, C14 6/6 red, C15 6/6 red; f19bdf0092 on CI; next: C14, C15 pushes, evidence in admission.md
2026-12-27 03:03 UTC: C14 at 6b322ff4e6 red on CI, but red at the place-back step too (possible race at the cache's freeze); building locally (TS client) to repeat; next: revert C14, C15, repeats
2026-12-27 02:52 UTC: unmutated 9294846345 gate green; C14 planted at 6b322ff4e6, reading the gate; next: revert, C15
2026-12-27 02:43 UTC: waiting on CI's gate (product) for 9294846345, PR 1049; next: C14 and C15 pushes
2026-12-27 02:32 UTC: test pushed 9294846345, draft PR 1049; reading CI's gate on it, then C14 and C15 pushes
2026-12-27 02:29 UTC: branch claude/viewer-page-cache-test pushed from test-gaps-2 41966600f; next: --leave third way in check.mjs
2026-12-27 02:28 UTC: claimed. Next: the brief.

## Result

Done 12-27: `client/viewer/check.mjs --leave` gains a third way that reaches viewer.js's pagehide close (C15) and pageshow reload (C14); tests and their evidence only, no product change.
Real cache first: Playwright launches Chromium with --disable-back-forward-cache (source, playwright-core 1.63.0); without it the full binary restores pages. Chromium 159 here restored the viewer 8/8, but CI's Chromium 141 only 1 of 3 runs (one also held its place past 1 s), so the gate can't use it.
Stand-in, named: a persisted pagehide, then 1 s later a fresh page must fill (one place per address); then a persisted pageshow, after which a new page must fill within 15 s. It lacks the browser's own keep/restore choice and the freezing of the workers.
CI's gate (Chromium 141), one run per push: unmutated f19bdf0092 green; C14 64dca31961 red at the new assertion; C15 678e6021f4 red at all three ways; final 562a1f7e45 green. Here (159), interleaved, 18 runs: base 6/6 green, C14 6/6 red, C15 6/6 red. On 159 the two older ways miss C15 (the browser ends the sessions itself); on 141 they catch it (answers the review's m1).
Evidence: docs/transport/evidence/admission.md §2026-12-27, with the 12-22 "no page restored" claim corrected in place; raw rows in the ledger at docs/queue/VIEWER-PAGE-CACHE-TEST/ (697cab856e).
Action: VIEWER-PAGE-CACHE-HOLD and its review were appended. They count, on CI's 141 with the real cache, how often a left page holds its place, and fix it only if the counts show a need.
Fixtures: 4-core container, loopback, the gate's 3-frame grey-16 series, TS client, no GPU, no phone. Gate here: comment budget ok, line docs within size on the tree merged onto release-v0; the full gate is CI's (no WASM build here).
For the owner: when a reader goes back to a page, the page hangs up on leaving and reloads on return. Nothing tested those two steps before; now the gate does. The browser's own page cache was too unreliable on the gate's older Chrome to test with, so the gate sends the page the browser's two signals instead. Once, that older Chrome held a reader's place a little too long; a follow-up row counts how often. No decision asked.
