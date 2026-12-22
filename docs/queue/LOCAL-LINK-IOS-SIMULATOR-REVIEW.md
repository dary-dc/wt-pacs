state: done
started: 2026-12-22 01:45 UTC
heartbeat: 2026-12-22 02:04 UTC
by: PeRbEuf8
outputs: claude/local-link-ios 8d6648d3d (also claude/release-local-link-ios), PR 616 not merged; findings docs/queue/LOCAL-LINK-IOS-SIMULATOR-REVIEW/findings.md

## Resume

2026-12-22 01:58 UTC: findings pushed (docs/queue/LOCAL-LINK-IOS-SIMULATOR-REVIEW/findings.md, no blocker, m1-m4); waiting on CI gate run 50947910482 at 8d6648d3d on claude/release-local-link-ios. Next: read it, ledger.py done.
2026-12-22 01:48 UTC: rows recomputed (artifact = committed, order = seed, table matches), page before counted run, scope clean; local gate --quick stops at WASM prerequisite; 8d6648d3d pushed to claude/release-local-link-ios, CI gate run 50947910482. Next: read that run, write findings.md, ledger.py done.
2026-12-22 01:47 UTC: rows recomputed (artifact = committed, order = seed, table matches), page before counted run, scope clean; local gate --quick stops at WASM prerequisite; pushed 8d6648d3d to claude/release-local-link-ios for CI's gate. Next: read gate run, write findings.md, ledger.py done.
2026-12-22 01:45 UTC: claimed; reading PR 616 (claude/local-link-ios 8d6648d3d) against §Reviews. Next: review page docs/queue/LOCAL-LINK-IOS-SIMULATOR-REVIEW/review.md.
2026-12-22 01:45 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge: claude/local-link-ios, 8d6648d3d (PR 616, into claude/release-v0; not merged by this row).
Page with predictions pushed at 6e92df3bf (00:19:29 UTC), before both pilots and the counted run 50941651719 at d5f5e1215; no prediction, rule or order changed after it.
The run's artifact is byte-identical to the committed rows (54: 2 runtimes x 3 rounds x 9 checks); the seeded order reproduces exactly; verdict.py and an independent regrouping give one result per check across all 6 runs, matching the page's table.
Claims stay inside the fixtures: iPhone 16 simulator, iOS 18.6 and 26.2, one macos-15 runner, behaviour only, the https page served by the runner itself.
Scope: lab/devices/ios-shell-probe/, the evidence page and rows, docs/lines/native.md, a push-only read-only workflow; no product file.
Minor: m1 "either the relay or shared memory, not both" holds for the two page origins tested; an in-app loopback HTTP server origin (http://127.0.0.1) was not tested and theory says it might give both; m2 i4's failure cause is not recorded; m3 the work row skipped the claude/release-* push, made here; m4 why the scheme page is not isolated stays untraced.
Gate: local --quick stops at the WASM transport prerequisite; CI's gate run 50947910482 on claude/release-local-link-ios at 8d6648d3d: success. Findings: docs/queue/LOCAL-LINK-IOS-SIMULATOR-REVIEW/findings.md.
In plain words: the iPhone-simulator test was registered before it ran, its raw results match what the page reports, and its conclusion holds for what was tested: the app-served page can reach the app's network piece but cannot share memory, and a web-served page the reverse. One route nobody tested (the app serving its page from its own local web server) might give both, and it is cheap to check before the owner decides.
Owner: merge PR 616 into claude/release-v0; before deciding to drop the isolation requirement inside an iOS app, whether to run that one-check follow-up first.
