state: done
started: 2026-12-27 15:24 UTC
heartbeat: 2026-12-27 15:26 UTC
by: eXAJo4iY
outputs: claude/work-ledger docs/queue/FEATURES-APPLE-QUIC-MOVES-REVIEW/findings.md; reviewed claude/features-apple-quic-moves 5a13826999, PR 1068

## Plan

Blind review of PR 1068 (`claude/features-apple-quic-moves` at `5a13826999`, base `claude/app-docs-gather` `90916d34fe`), text only.
Decided: what the four claims say against their sources. (1) WWDC22 10078's page and transcript: the quoted sentence and the
sample's title and code. (2) Android `HttpEngine.Builder` `addQuicHint`: the quoted note, verbatim. (3) MDN browser-compat-data
`api/WebTransport.json`: `webview_ios` and `safari_ios` "mirror", `safari` 26.4. (4) crates.io `web-transport-ffi`: 0.4.1's date.
Check: `git grep` over `docs/app` for the old claim ("not for QUIC", "no move", "not documented" beside `.handover`); the diff
touches nothing outside the brief; the line doc's size. Blocker: a quote not in its source, or a page still saying Apple's QUIC
move is undocumented. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-27 15:24 UTC: claimed. Next: the brief.

## Result

Done: no blocker. Ready to merge: `claude/features-apple-quic-moves`, `5a13826999` (PR 1068, into `claude/app-docs-gather`, a fast-forward); not merged.
Sources opened 2026-12-27, each quote matched verbatim: WWDC22 10078's "To opt in, set the multipathServiceType property to .handover on your URLSession configuration, or on your NWParameters." and its 6:29 sample "Enable connection migration on NWParameters for QUIC"; HttpEngine.Builder `addQuicHint`'s "Note that enableHttpCache ( HTTP_CACHE_DISK ) is needed to take advantage of 0-RTT connection establishment between sessions."; BCD `api/WebTransport.json` `webview_ios` and `safari_ios` "mirror", `safari` 26.4; crates.io 0.4.1 of 2026-12-27.
`git grep` over `docs/app` at the tip: the old claim ("not for QUIC", "not said to apply to QUIC") is left only inside the two correction notes. The untouched pages already give `.handover` as documented and untried. The diff touches only `docs/app` and the line doc.
Links: the same 3 unresolved as the base, none in `docs/app`. `app.md` is 12 284 bytes. CI did not run; the rest of the gate was not run (text only).
Minors m1 to m3 (BCD's `webview_android` is a mirror too; HttpEngine's "not our server" unlabelled as derived; the line doc's trim) are in `docs/queue/FEATURES-APPLE-QUIC-MOVES-REVIEW/findings.md`. No fix row.
Line doc not updated: the reviewed branch is not this row's, and `app.md` has 4 bytes left.
Fixtures and limits: Apple's, Android's, MDN's and crates.io's pages as served 2026-12-27. No device, simulator or emulator.
For the owner, in plain words: the correction is right. Apple's 2022 talk shows that one setting lets an app's own QUIC connection move from Wi-Fi to mobile data. The pages now say so everywhere, and they still say nobody here has tried it. The three smaller fixes (Android's reconnect shortcut, where the iOS 26.4 number comes from, the library's version) match their sources.
