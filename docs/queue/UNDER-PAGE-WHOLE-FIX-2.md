state: done
started: 2026-12-26 00:13 UTC
heartbeat: 2026-12-26 01:10 UTC
by: goHfhcHP
outputs: claude/under-page-whole-fix-2 e94159f0c, draft PR 947, CI 51870236459

## Resume

2026-12-26 01:06 UTC: Results pushed 0b7e59fa1 (evidence, design Open 4, line doc); fix row UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX appended (8fa1e2b85); waiting on CI 51870236459's iOS job, then its line in the result and done
2026-12-26 01:04 UTC: Android rows committed (5d818696b): no ask met the ended session (window ~2 frames, ~100 ms), ended FAILED by its clause, dead-ask SURVIVED; the fill whole after the end 3/3. Next: iOS job's verdict, results section, line doc, the dial-holds-the-view fix row, done
2026-12-26 00:43 UTC: CI 51870236459 android and ios in progress at 00:43; next: when android completes, download under-page-whole-fix-2-android, commit rows, write results
2026-12-26 00:23 UTC: Draft PR 947 (into claude/under-page-whole-fix) at 88fe143dc; CI 51870236459 running; gate stopped at prerequisites (no WASM build here), log committed; next: read the run's android verdict.json, commit rows under docs/native/evidence/under-page-whole/, results, line doc, append the dial-holds-the-view fix row
2026-12-26 00:22 UTC: Fix and visit pushed (a9fccb026 protocol, 88fe143dc code) on claude/under-page-whole-fix-2; next: CI under-page-whole-fix-2 run, read its android verdict; then results, PR, line doc
2026-12-26 00:13 UTC: claimed. Next: the brief.

## Result

B1 fixed, by option (1): in `serve`, a failed `ask` or `fill` drops its session and leaves the frame asked, so the loop's head dials again. The six early returns are gone and no flag was added. The exact series' decoder now lives with its series rather than its session. `claude/under-page-whole-fix-2` e94159f0c, draft PR 947 into `claude/under-page-whole-fix`.
Check (*measured*, CI 51870236459 at 88fe143dc; protocol pushed before it at a9fccb026; one Android 36 emulator, loopback servers, behaviour only): the new `ended` visit ends the view's server in a fill and starts it again. In 3 of 3 rounds the fill ended whole after one redial, nothing failed and the view kept.
But no ask met the ended session in any round: the view read the close one or two frames (50–110 ms) after the end. By the protocol's own clause `ended` FAILED and the `dead-ask` mutant (the `?` put back) SURVIVED. The fix is shown by reading, not by a run. `tokio::select!` picks at random between a waiting ask and the session's end, so a black-box visit cannot make the window certain (*theory*).
`change` 3/3 and `unwired` killed, as before. `whole` and `on-demand` 3/3. `opaque` and `drop` killed. iOS: 12/12 visits passed, 4 mutants killed, no `ended` visit. `ended`'s step counted late `shown`s in rounds 2 and 3, a fault in the visit.
Found (*theory*): a dial in the view's loop holds the view up to quinn's 30 s handshake timeout when the exact series' server is unreachable. UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX and its review were appended. m1 is left for the gathering row.
Gate: stopped at its prerequisites (no WASM client build in this container), log committed. CI's gate did not run on PR 947.
For the owner: if the server's connection dies while the app is sending it a request, the app used to give up on the study; now it reconnects and asks again. The code is fixed, and the study still loads whole when the server drops mid-load. The test could not hit the split-second moment the bug needs, though, and a copy with the bug put back passed too. So the fix rests on reading the code, not on a test. Decision for the owner: accept that, or ask for a code-level test.
