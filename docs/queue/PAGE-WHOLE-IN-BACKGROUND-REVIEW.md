state: done
started: 2026-12-26 07:46 UTC
heartbeat: 2026-12-26 07:51 UTC
by: ThepbRiX
outputs: claude/work-ledger, docs/queue/PAGE-WHOLE-IN-BACKGROUND-REVIEW/findings.md; reviewed PR 970 at b8c21e354

## Plan

Decided: whether PR 970 (§8 of page-kept-whole.md, run 51904392537) is ready to merge into claude/page-kept-whole.
1. Pre-registration: cdb3a8ef1 (§8 protocol) precedes the counted run's commit and start time; setup run and run 51903007511 not counted.
2. Every quoted line in §8 checked at its source (URL or source path at the tag named), verbatim.
3. Rows: rows.jsonl and the logs say what §8 says; the counts (12/12 painted, WS kept, QUIC timed out after >=60 s, adj values) recomputed by command.
4. Claims stay inside the fixtures (one API 36 emulator, behaviour only; iOS theory); any arm below its best.
5. Code: run.sh and the workflow diff read; nothing outside the brief changed; line-doc size on the merged tree; comment budget.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-26 07:48 UTC: 2026-12-26 07:48 UTC: pre-registration (cdb3a8ef1 05:27:58 before run 51904392537 05:41:37, protocol unchanged), order, rows and P1-P4 recomputed: match. Code refs and quinn quotes verified. Found: the device listener on B7FC is adbd's (uid 2000), not the app's, so 'listener ... measured' overclaims. Next: Android, AOSP, Chromium, Apple, WebKit quotes at source; findings in docs/queue/PAGE-WHOLE-IN-BACKGROUND-REVIEW/findings.md.
2026-12-26 07:46 UTC: claimed. Next: the brief.

## Result

Done: blind review of PR 970 (`claude/page-whole-background` b8c21e354 into `claude/page-kept-whole`); findings in docs/queue/PAGE-WHOLE-IN-BACKGROUND-REVIEW/findings.md.
Held: §8 pre-registered at cdb3a8ef1 (05:27:58) before counted run 51904392537 (05:41:37), protocol unchanged between; seeded order recomputed; P1 refuted as worded and P2-P4 held, recomputed from rows.jsonl, the away files and the relay logs (one API 36 emulator, WebView 133, relay on the runner, behaviour only).
Every quoted line found verbatim at its source and tag: Android and AOSP Connectivity 2519a7873152, Chromium 153.0.8010.0, Apple (UIKit, WebKit delegate, TN2277), WebKit-7625.2.8.18.3, quinn 0.11.11 and quinn-proto 0.11.19, the lab's code lines.
Counts add up (theory, as labelled). Only lab files, the page and its rows changed; workflow within the CI rules; comment budget, bash -n, YAML green; clean merge, line docs under size. Gate not run here (no wasm-pack); CI's gate does not run on a PR into this base.
Minors, for the gathering row, decision unchanged: m1 the device listener is adbd's (uid 2000), so only the app's end of the loopback WebSocket is measured, the listener is source; m2 no non-loopback socket as a positive control, so the exemption as cause rests on A3; m3 TN2277's reclaim recipe is three steps together, "likeliest reclaim" is derived; m4 name WebView 133 in §8's fixture.
Ready to merge: claude/page-whole-background, b8c21e354 (not merged by this row).
Plain words: the work says what its sources say and its numbers come from its rows. Four labels overstate slightly: the emulator showed that the page's socket inside the app survived ten frozen minutes, not that the app's own listening socket did, which rests on Android's code. None changes the answer.
