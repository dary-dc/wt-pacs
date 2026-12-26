state: done
started: 2026-12-26 07:12 UTC
heartbeat: 2026-12-26 11:18 UTC
by: QWMaEZPD
outputs: claude/page-whole-android 40e64284f, PR 966; queue: APP-CLIENT-WITHOUT-WEBTRANSPORT appended

## Resume

2026-12-26 11:12 UTC: 40e64284f: B1 shown closed (run 51932889018), page section and line doc pushed. Next: scratch merge onto claude/page-kept-whole + line-doc size, gate log, ledger done.
2026-12-26 11:11 UTC: 301cc59e1: run 51932889018 ([ios]) in its visits. Next: read it, page section, line doc, gate, done.
2026-12-26 10:51 UTC: 301cc59e1: run 51932889018 ([ios]) running. Next: read it, page section, line doc, gate, done.
2026-12-26 10:31 UTC: 301cc59e1: run 51932889018 ([ios]) queued behind 51928922757. Next: read it, page section, line doc, gate, done.
2026-12-26 10:11 UTC: 301cc59e1: run 51925820851: B1 closed at the relay's door (sessions open with the key; mutant 403 x18, nothing drawn) but nothing drawn: first QUIC dial >1 s on macOS, TCP remembered, lab server without --websocket; serve.sh now always --websocket [ios]. Next: that push's run, page section, line doc, gate, done.
2026-12-26 09:56 UTC: ae6f62956: run 51925820851 (da39348bd [ios]) in its visits. Next: read it (artifact page-whole-ios), rows to docs/app/evidence/page-whole-android/ios-51925820851/, page section, line doc, gate, done.
2026-12-26 09:26 UTC: ae6f62956: run 51925820851 (da39348bd [ios]) queued behind 51924264368 (PAGE-WHOLE-RETURN-FIX). Next: read it (artifact page-whole-ios), rows to docs/app/evidence/page-whole-android/ios-<run>/, page section, line doc, gate, done.
2026-12-26 09:06 UTC: ae6f62956: run 51919220334 drew nothing: app-session.js not built by build.sh --product; da39348bd builds it [ios]. Next: wait on that push's run, read it, page section, line doc, gate, done.
2026-12-26 08:55 UTC: 152c8c9a3: run 51919220334 (b8a3152c9, [ios]) running its visits. Next: its artifact page-whole-ios, rows to docs/app/evidence/page-whole-android/ios-51919220334/, page section, line doc, gate, ledger done.
2026-12-26 08:25 UTC: 152c8c9a3: waiting on run 51919220334 (b8a3152c9, [ios]) queued behind PAGE-WHOLE-RETURN-FIX's 51915619804 (android in progress). Next: its artifact page-whole-ios, rows to docs/app/evidence/page-whole-android/ios-51919220334/, page section, line doc, gate, ledger done.
2026-12-26 08:05 UTC: 152c8c9a3: rows of 51915220881 committed; APP-CLIENT-WITHOUT-WEBTRANSPORT and its review appended (245db0ffb on the ledger). Waiting on run 51919220334 (b8a3152c9, [ios]) queued behind 51915619804. Next: its artifact page-whole-ios, rows to docs/app/evidence/page-whole-android/ios-51919220334/, page section, README check, line doc, gate, ledger done.
2026-12-26 08:03 UTC: b8a3152c9: run 51915220881 drew nothing on both runtimes, key or not: the page chose ws over the file's app without WebTransport (head.js, e2c770ce7), so run.sh now names client=app. Rows of 51915220881 to commit under docs/app/evidence/page-whole-android/ios-51915220881/. Next: wait for this push's ios run (queued behind 51915619804, PAGE-WHOLE-RETURN-FIX's), read it; append the product fix row (head.js: the file's app ignored without WebTransport) and its review.
2026-12-26 07:37 UTC: aaa2e37f0: run 51915220881's ios job running. Next: its artifact page-whole-ios, verdict.py, rows under docs/app/evidence/page-whole-android/, page section, line doc.
2026-12-26 07:25 UTC: aaa2e37f0: waiting on run 51915220881 (ios job). The branch is shared with PAGE-WHOLE-RETURN-FIX: a non-docs push queues a run that cancels a pending one, so this row's rows go under docs/app/evidence/page-whole-android/ (paths-ignore). Next: artifact page-whole-ios of 51915220881, verdict.py, page section, line doc.
2026-12-26 07:24 UTC: aaa2e37f0: run 51914104130's iOS job failed to compile (run.sh built Shell.swift without Channels.swift, pre-existing); fixed and pushed [ios]. Next: wait on that push's page-whole-android ios job, read rows (artifact page-whole-ios), commit rows, page section, line doc.
2026-12-26 07:20 UTC: b5df6ef45: relay_checks rerun 9/9 and its no-keep-alive mutant 9 rows (only quiet-session-held fails). Waiting on run 51914104130's ios job (d77f849d8). Next: download artifact page-whole-ios, commit rows, evidence page section, line doc, gate.
2026-12-26 07:14 UTC: d77f849d8 on claude/page-whole-android: B1 (serve.sh scheme query), M1 README, m1 page wording, m2 relay_checks fill(); iOS job pushed [ios]. Next: read the page-whole-android workflow's ios job run at d77f849d8 (gh api repos/dary-dc/wt-pacs/actions/runs?head_sha=d77f849d8...), rerun relay_checks here, then the evidence page's iOS section, line doc, gate.
2026-12-26 07:12 UTC: claimed. Next: the brief.

## Result

B1 closed: `serve.sh`'s scheme link is `viewer://app/carrier?key=…` (the printed `ws_url`'s query), which `Carrier` forwards; *measured*, run 51932889018 at `301cc59e1` (`page-whole-android.yml`'s new `[ios]` job, one `macos-15`, iOS 18.6 and 26.2 simulators, `dbts_a1`): 56 of 56 exact on both visits, return painted, QUIC throughout; mutant (key left out) 403 ×18, nothing drawn. Behaviour only.
Four runs failed before it, each on a lab defect now fixed: `ios/run.sh` built `Shell.swift` without `Channels.swift`; the page took `ws` over the file's `app` without WebTransport (`run.sh` names `client=app`, as `lean.sh` does); `build.sh --product` writes no `app-session.js`; one first QUIC dial over 1 s left the relay on TCP to a server with no WebSocket (`serve.sh` now always `--websocket`). Rows of all five under `docs/app/evidence/page-whole-android/`.
Appended APP-CLIENT-WITHOUT-WEBTRANSPORT and its review: `head.js` ignores a transport file's `app` where WebTransport is absent (the product's page, out of this row's scope).
M1: `docs/app/README.md`'s line moved to the trial's counts and its UDP-dropped result, linked. m1: the page says QUIC rests on the 40-line tail's absence of `no QUIC answer`. m2: `relay_checks.sh`'s `fill` keeps going; rerun here 9 of 9, its no-keep-alive mutant 9 rows, only `quiet-session-held` failing.
Gate: `scripts/gate.sh --quick --no-browser --parts lab,native` green (product part not run, its WASM client unbuilt here); CI's gate did not run on PR 966. Line doc within size after a scratch merge onto `claude/page-kept-whole`.
Shared branch: this row's pushes queued behind PAGE-WHOLE-RETURN-FIX's runs; one of mine (b5df6ef45, no tag) I cancelled, and a pending run of theirs (42014eb85, uncounted) was superseded.
In plain words: the iPhone test app can again reach the relay now that the relay needs its secret: the app passes the secret along with the page's own request, and the pictures arrive exact; without the secret the relay refuses. On the way four small faults in the iPhone test kit were fixed, and one in the viewer page itself is queued: on iPhones without the newest network feature the page ignores the app's own link unless told.
