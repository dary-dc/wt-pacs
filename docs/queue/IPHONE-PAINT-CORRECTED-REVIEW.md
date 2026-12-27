state: done
started: 2026-12-27 00:17 UTC
heartbeat: 2026-12-27 00:26 UTC
by: SgZuJf3S
outputs: docs/queue/IPHONE-PAINT-CORRECTED-REVIEW/findings.md (f1eedf367); reviewed claude/iphone-paint-corrected 49077f100, PR 1024, not merged

## Plan

Blind review (wrote none of PR 1024). Decided: the brief's three checks plus §Reviews' measurement questions.
1. Sources: open each quoted source (webkit.org/blog/14445, BCD, WebKit source files and lines, App Store 2.5.6, the EU/Japan entitlement pages, Android WebView/GeckoView docs); quote matches verbatim, claim stays inside it.
2. Check: was the page's §3 pushed before the counted runs (commit times vs run start); download both runs' artifacts, recompute 36/36 exact, |Δ| 0, cine 13-15, 6/6 returns from the raw rows; claim stays inside fixtures (simulator, behaviour only).
3. `git grep` on the branch for the old condition ("real Apple GPU", "WebKit paints", "not known") in docs/.
4. Nothing outside the brief changed (diff vs claude/app-docs-gather); line-doc size step on the merged scratch tree.
Ends "ready to merge: branch, commit" or fix rows (+ their reviews) appended to the queue file.

## Resume

2026-12-27 00:21 UTC: rows, sources, painter lines, grep, workflow checked; next: scratch merge onto claude/app-docs-gather, gate, findings
2026-12-27 00:20 UTC: sources opened and matched (blog 14445, BCD, WebKit main files, 2.5.6, EU/JP pages, Android, GeckoView, bugs); next: painter lines, git grep, diff scope, line-doc size
2026-12-27 00:19 UTC: pre-registration checked (cc77029eb before counted runs, predictions unchanged); both runs' rows equal the artifacts, table.py recomputes table.txt; next: sources, grep, diff scope
2026-12-27 00:18 UTC: plan pushed; reviewing claude/iphone-paint-corrected 49077f100 (PR 1024): pre-registration, rows, sources, grep. Notes go to the scratchpad, findings into docs/queue/IPHONE-PAINT-CORRECTED-REVIEW/findings.md
2026-12-27 00:17 UTC: claimed. Next: the brief.

## Result

Done. Blind review of `claude/iphone-paint-corrected` 49077f100 (draft PR 1024 into `claude/app-docs-gather`): no blocker. **ready to merge: claude/iphone-paint-corrected, 49077f100** (not merged, as the row says).
Pre-registration: §3 and its predictions in cc77029eb before every counted run, unchanged to the tip (git, Actions API).
Rows: both runs' rows byte-equal to the workflow artifacts; table.py reproduces both tables (36/36 check visits exact, read-backs |Δ| 0, cine 13–15 frames, returns 6/6 in run 2). Measured, behaviour only: macos-15's iPhone 16 simulator, iOS 18.6 and 26.2, one 56-frame series, WebSocket through a loopback relay; no phone, no real GPU, no time.
Sources: every quoted source opened 12-27 and matched verbatim (webkit.org blog 14445, MDN BCD, WebKit main's five files, App Store 2.5.6, Apple's EU and Japan pages, Android WebView, GeckoView, WebKit bugs).
git grep: no app page still carries the old condition uncorrected.
Gate on the merge onto the target: --quick --parts lab,native green; product part needs the WASM client build, not made here; CI did not run.
Minors m1–m5 (no fix row, wording only) in docs/queue/IPHONE-PAINT-CORRECTED-REVIEW/findings.md; m1: "a real iPhone would not be spared" says more than the source, which shows only that the same call is made on every Apple device.
Line doc not touched: the review merges nothing; app.md is 37 bytes under its limit.
For the owner, in plain words: the corrected pages are right. The test checks out, every source says what the page quotes, and the iPhone's condition now reads "the viewer uses PR 796's way of handing pictures to the screen, iOS 17 or later, not Lockdown Mode". One sentence overstates things: we know a real iPhone takes the same step that froze on the test Macs, not that it would freeze there too. Speed on a real phone is still untested.
