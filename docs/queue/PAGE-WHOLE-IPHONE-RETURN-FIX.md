state: done
started: 2026-12-26 09:03 UTC
heartbeat: 2026-12-26 09:49 UTC
by: RdGEpRyt
outputs: claude/page-whole-iphone, 956fa267d, PR 974

## Resume

2026-12-26 09:35 UTC: 09:35 UTC: run 51925707577 at 918cf6a20 still in its return step. Next: as below.
2026-12-26 09:16 UTC: 09:16 UTC: counted [return] run 51925707577 at 918cf6a20 running; gate here stops at prerequisites (no WASM build), cargo test -p loopback-relay and comment budget green. Next: wait (gh api repos/dary-dc/wt-pacs/actions/runs/51925707577), download artifact page-whole-iphone, rows under lab/page-whole/rows/ios-return-51925707577/, results into §The return's fix, line doc, PR 974 body.
2026-12-26 09:05 UTC: 09:05 UTC: pre-registered at 523c4c5f8 (page-whole-iphone.md §The return's fix); counted [return] run 51925707577 at 918cf6a20 queued; the merge's full run 51925595033 cancelled (not counted). Next: wait (gh api repos/dary-dc/wt-pacs/actions/runs/51925707577), download artifact page-whole-iphone, commit out/return-*/ under lab/page-whole/rows/ios-return-51925707577/, results into §The return's fix, line doc, PR 974 body.
2026-12-26 09:03 UTC: 09:03 UTC: option (1): merged Android's fix 80a7ca331 into claude/page-whole-iphone at ecd9ff8bb, nothing of iOS changed. Next: pre-register the return check in page-whole-iphone.md, then a counted [return] run, parent (fix rule removed by sed) and fix interleaved, 3 rounds.
2026-12-26 09:03 UTC: claimed. Next: the brief.

## Result

Done: `claude/page-whole-iphone` 956fa267d, commits on draft PR 974; `docs/app/evidence/page-whole-iphone.md` §The return's fix.
Option (1), the simplest: Android's fix 80a7ca331 merged at ecd9ff8bb (the shared relay's `over_quic` ends the page's session when QUIC is lost); nothing of iOS changed. Option (2) (`didBecomeActive` telling the relay) not needed.
Pre-registered at 523c4c5f8; the workflow's `[return]` run at 918cf6a20 builds the parent (the loss arm taken out by sed: the mutant) beside the fix, 3 rounds, seeded order.
Measured (run 51925707577; one iPhone 16 simulator, iOS 26.2, Xcode 16.4, one macos-15 arm64 runner; behaviour only, no iPhone time): F1 holds 3 of 3: the loss read before the return's ask (twice at the thaw, once 30.7 s into the background), the ask once on a new session. Parent: the ask into the dead session, then a re-dial, in rounds 1 and 2; in round 3 no loss at all (the process ran while away).
F2 holds: fix 515/520/630 ms (median 520) against parent 633/789/436 (median 633); the ask still waits on a fresh dial, as Android's withdrawn dial-at-visible found nothing to gain there.
Same-day action: none to add: the remaining wait is the new connection, already measured and closed on Android (PAGE-WHOLE-RETURN-READY withdrawn its change).
Limits: one simulator; why the simulator suspends in some visits and not others not read. Gate: scripts/gate.sh stops at prerequisites here (no WASM client build); cargo test -p loopback-relay and the comment budget green; CI's gate did not run (PR 974 is not into claude/release-v0). Full runs 51925595033 and 51930331526 cancelled, not counted. Merging into claude/page-whole-android conflicts in docs/lines/app.md only; line docs within size.
Plain words: on iPhone, coming back to the app after a minute away used to send the first request into a connection that had died, then retry. The fix made for Android, in the Rust part both apps share, already cures it on iPhone with no iPhone code changed: the first request now goes once, on a fresh connection, about half a second on the simulator. A real iPhone's time is still owed. Nothing to decide.
