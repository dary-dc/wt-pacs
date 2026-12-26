state: done
started: 2026-12-26 08:46 UTC
heartbeat: 2026-12-26 09:34 UTC
by: mFaqoq7d
outputs: claude/page-whole-android, 0a1630271, PR 966

## Resume

2026-12-26 09:34 UTC: results pushed; next: ledger done
2026-12-26 09:21 UTC: run 51924264368 at 5633d9d82 in its return step; then fetch artifact page-whole-android, commit rows to lab/page-whole/rows/return-dial-51924264368/, results+verdict, line doc
2026-12-26 09:02 UTC: waiting on run 51924264368 at 5633d9d82 (queued behind an [ios] run); then commit rows, results, verdict, line doc
2026-12-26 08:51 UTC: pushed 72707b992 (pre-registration) and 5633d9d82 [return] (page dials at check; run.sh gaps 0/2 + netpolicy). next: wait for the page-whole-android run on 5633d9d82 (gh api repos/dary-dc/wt-pacs/actions/runs?head_sha=5633d9d82...), commit rows to lab/page-whole/rows/return-dial-<run>/, write Results/verdict in evidence, line doc, PR 966 comment-free
2026-12-26 08:47 UTC: claimed 08:47; next: read why backgrounded pings unanswered (AOSP/dumpsys), pick option, pre-register, [return] run
2026-12-26 08:46 UTC: claimed. Next: the brief.

## Result

Done. Pre-registered at 72707b992 (docs/app/evidence/page-whole-android.md §The return's dial), counted run 51924264368 at 5633d9d82, results and withdrawal at 0a1630271 on claude/page-whole-android (PR 966).
Source (AOSP android-16.0.0_r1, quoted): NetworkPolicyManagerService enables FIREWALL_CHAIN_BACKGROUND at start; a uid at or past PROCESS_STATE_TOP_SLEEPING loses the network after 5 s (20/2 s with the flag), granted back with no delay. Measured on the emulator 12 of 12: at home procState=LAST, effective=APP_BACKGROUND; in front effective=NONE. So (2) relay dials at the loss and (3) kept alive are ruled out without a foreground service.
Option (1), the page dialling at visible, measured interleaved against 2f5a990f4's page, gaps 0 and 2 s, 3 rounds: at 2 s the dial landed before the ask 3 of 3 but the ask was not faster (fix 252-304 ms, parent 151-252 ms); at 0 s no faster (1456-2061 vs 1375-2037 ms) and it sent slice 28 twice on two sessions 3 of 3. Withdrawn (the line and its test taken out; downloader.js equals 2f5a990f4's).
The earlier claim that the return's wait is the new connection is corrected in place: the 1.5 s belongs to an ask sent while the app is coming back, not to the dial. Nothing to be done in the transport: once the app is in front a fresh dial and first frame cost 151-252 ms here; whether a phone's touch can arrive before that is the S23's measurement.
Fixtures: dbts_a1, one API 36 x86_64 emulator, WebView 133.0.6943.137, one ubuntu-24.04 runner; behaviour and order only, no time is a phone's; the 2 s gap is an assumption for a reader's first touch. Gate: scripts/gate.sh could not run here (the WASM client build is missing in this container); the client tests and comment budget ran; CI did not run a gate (PR 966 is not into claude/release-v0).
For the owner, in plain words: when the app goes to the background, Android itself cuts its network after a few seconds, so nothing can be kept ready behind the user's back without a permanent notification. Re-connecting the moment the app comes back made nothing faster, because a fresh connection is already quick (about a quarter of a second) once the app is on screen; the slow case we saw was the app itself waking up. So we removed that change and keep the code as it was. Nothing to decide.
