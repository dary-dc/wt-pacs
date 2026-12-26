state: done
started: 2026-12-26 12:08 UTC
heartbeat: 2026-12-26 12:16 UTC
by: JmbRnfBE
outputs: ready to merge: claude/app-client-without-webtransport c97fdedb3, PR 977; findings on claude/work-ledger

## Plan

Decided: a blind review of PR 977 (`claude/app-client-without-webtransport` at `c97fdedb3`, into `claude/page-whole-android`), no code of its own.
1. Diff against its base: only `client/viewer/head.js`, `crafted.mjs`, the two iOS scripts, `docs/CLIENTS.md`, the workflow, evidence and line doc change.
2. Rerun `crafted.mjs` on the fix (passes) and on the parent's `head.js` (the new case fails).
3. Redo a mutant of the fix (fails the case).
4. Read macOS runs 51921662678 and 51926435707's rows against the Result's claims (client `app` 12/12; frames short from the server loss).
5. Look for a simpler form; the base deviation (page-whole-android, not release-v0) judged.
6. Gate on the merged tree in a scratch tree, line-doc size step.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 12:14 UTC: 12:35 rows read: client app 12/12 visits, 56/56 exact on 2 and 1 of 6, as the Result says. Scratch merge onto page-whole-android 40e64284f: two conflicts (workflow build step made the same way on both, line doc bullets), resolved by hand. Next: gate --brief on the merged tree in /tmp/rv.
2026-12-26 12:13 UTC: 12:25 crafted.mjs at c97fdedb3: passes; parent head.js (152c8c9a3): the app case fails alone; mutants (any file client kept; app -> ts) fail 3 each. Next: read rows of runs 51921662678/51926435707, merge onto page-whole-android tip 40e64284f, gate.
2026-12-26 12:08 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge: claude/app-client-without-webtransport, c97fdedb3 (PR 977, into claude/page-whole-android). Not merged.
crafted.mjs passes at c97fdedb3; with the parent's head.js (152c8c9a3) the new app case alone fails; two mutants of my own fail it (any file's client obeyed: 3 cases; app forced to ts: the app case).
Rows of runs 51921662678 and 51926435707 read (macOS, iOS 18.6 and 26.2 simulators, dbts_a1, one round, behaviour only): client app on 12 of 12 visits; 56 of 56 exact on 2 and 1 of 6, as the Result says.
Nothing else changed beyond the brief but the workflow's build step, stated and made the same way on the base.
Scratch merge onto the base's tip 40e64284f: two conflicts, no result in them (a step's name, two line-doc bullets). Gate stops at prerequisites (no WASM client here); by hand passing; line docs within size; CI's gate did not run on PR 977.
m1 for APP-STUDIES-GATHER: lab/viewer-shell/serve.sh on the base (301cc59e1, not this PR) is over the comment budget, 11 to 43.
For IOS-SHELL-SERVER-LOST (derived from the relay logs): the loss starts with "no QUIC answer in 1s ... goes over TCP" then every dial refused: the server had no WebSocket. The base's 301cc59e1 serves it and its run drew 56 of 56; that row should run on the merged tree first.
Findings: docs/queue/APP-CLIENT-WITHOUT-WEBTRANSPORT-REVIEW/findings.md.
In plain words: the fix is right and small. Inside the iPhone app the page now uses the app's own connection by itself, and the test that guards it fails on the old code. The pictures that went missing in its test runs look like a test-setup gap that the branch underneath has since closed; the next row should confirm that with one run.
