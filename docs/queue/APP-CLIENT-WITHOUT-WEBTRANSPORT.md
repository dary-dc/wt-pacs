state: done
started: 2026-12-26 08:18 UTC
heartbeat: 2026-12-26 09:47 UTC
by: zuPnPPeY
outputs: claude/app-client-without-webtransport c97fdedb3, PR 977

## Resume

2026-12-26 09:31 UTC: run 51926435707: ios job in progress. Next unchanged.
2026-12-26 09:11 UTC: c2fe91544 pushed: evidence §Rerun 2026-12-26 in docs/native/evidence/viewer-without-socket.md, rows, page-whole-android.yml builds app-session.js, line doc. The push re-ran the workflow: run 51926435707 (a second round, same arm) shows whether the server loss repeats. Next: read it, add it to §Rerun, append the server-loss fix row + review to queue-measure-2026-12-22.md, done.
2026-12-26 09:01 UTC: run 51921662678 done: client app in all 6 visits; iOS 18.6 first+again 56/56 exact; from 18.6's return on the relay's server dial is refused (server gone, server.log empty). Waiting on the parent's run 51919220334 (b8a3152c9, client=app in links) to see whether the server loss is the same there. Next: evidence section, line doc, done.
2026-12-26 08:59 UTC: 09:55 run 51921662678 ios still in its visits step (timeout 120 min). Next unchanged.
2026-12-26 08:40 UTC: 09:35 run 51921662678: series green, ios in its visits step. Next unchanged: read rows, evidence section, line doc, done.
2026-12-26 08:30 UTC: 09:20 draft PR 977 into claude/page-whole-android; gate log pushed (prerequisites stop: no wasm-pack; steps by hand pass). Waiting on run 51921662678 (macOS); next: read its rows, evidence section in docs/app/evidence/page-whole-android.md, line doc, done.
2026-12-26 08:27 UTC: 09:00 7dfce4bb3: workflow app-client-without-webtransport.yml, run 51921662678 in progress (75734726e's run failed: duplicated steps key, fixed). Next: gate --brief to the ledger work tree, read the run's rows, then evidence section, line doc, draft PR into claude/page-whole-android.
2026-12-26 08:25 UTC: 08:45 8c703b804 pushed on claude/app-client-without-webtransport (head.js obeys a file's app; crafted.mjs case fails on parent and two mutants; run.sh/lean.sh client=app removed; CLIENTS.md line). Next: a macOS workflow on this branch running LINK=scheme ios/run.sh, then gate, PR.
2026-12-26 08:19 UTC: 08:30 claimed. Base deviates from the brief: claude/release-v0 (2c2fc1849) has no app client (no CLIENTS.app, no app-session), so the fix is made on claude/page-whole-android (152c8c9a3, PR 966), which holds the app client and both iOS scripts' client=app; draft PR into it. Next: head.js fix + crafted.mjs case, then a macOS workflow on this branch.
2026-12-26 08:18 UTC: claimed. Next: the brief.

## Result

Fixed, and holding in both iOS simulator runs: without WebTransport, `viewer/head.js` now follows a transport file that names the `app` client. The lab's `client=app` is gone from `ios/run.sh` and `ios/lean.sh`. `crafted.mjs` adds a case that fails on the parent and on two mutants. `docs/CLIENTS.md` §Choosing the client gets one sentence.
Based on `claude/page-whole-android`, not `claude/release-v0` as the brief said: the release has no app client, so this fix has nowhere to go there. Draft PR 977 goes into `claude/page-whole-android`.
macOS runs 51921662678 and 51926435707 (Xcode 16.4, iPhone 16 simulator, iOS 18.6 and 26.2, dbts_a1, one round each): client `app` on 12 of 12 visits. Every frame exact was not met. Only 2 and 1 of 6 visits had all 56 frames exact, because from 18.6's return visit on the series' server stops answering the relay, the same way in both runs. Cause unknown. IOS-SHELL-SERVER-LOST and its review are appended.
The parent's own iOS run built without `app-session.js` (`--product`). It is fixed in `page-whole-android.yml` here.
The gate stopped at its prerequisites here because wasm-pack is not installed. I ran the build, the unit tests, the comment budget, `crafted.mjs` and `stale-port.mjs` by hand, and all passed. CI's gate did not run on this PR.
In plain words: inside the iPhone app the page now picks the app's own link by itself, but the lab's test server stops answering partway through the test, so not every image arrived. That needs its own look.
