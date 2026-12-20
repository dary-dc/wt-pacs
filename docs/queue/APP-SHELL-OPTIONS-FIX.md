state: done
started: 2026-12-20 19:25 UTC
heartbeat: 2026-12-20 19:29 UTC
by: rhy1xrKy
outputs: claude/app-shell-options, 5e7b8c6dd, PR 575

## Resume

2026-12-20 19:27 UTC: 19:40 UTC: findings read, sources re-fetched (S18 + chromestatus, App Review 2.5.2/4.7, S11 @RequiresFeature, quinn rebind). Next: edits to docs/native/evidence/app-shell-options.md on claude/app-shell-options, check_links + check_personal_paths, push.
2026-12-20 19:25 UTC: claimed. Next: the brief.

## Result

Done 2026-12-20: every finding of APP-SHELL-OPTIONS-REVIEW closed in `docs/native/evidence/app-shell-options.md` on `claude/app-shell-options` (PR 575, draft), commits `2c1ce5b6f`, `5e7b8c6dd`; documents only.
B1: the path named beside `b09888154` on `claude/network-change-theory`; `check_links.py` "3 unresolved", equal to `claude/release-v0`'s 3 (read there 2026-12-20); `check_personal_paths.sh` "no personal path"; `comment_budget.sh` ok. APP-SHELL-OPTIONS's Result line "links ... pass" was untrue at `af59be27a` and is true from `2c1ce5b6f`.
M1: R grows by the app origin answering the metadata, transport-file (re-read before a re-dial) and listing fetches, a transport file naming the loopback `ws_url` and `"client": "ws"`, isolation headers on each, those fetches unmigrated, and the server's `--raw-quic` (cited to WIRE.md §The raw QUIC mapping: README.md does not name it); the client's code still does not change (derived, said so).
M2: §6 quotes App Review 2.5.2, 4.7 and 4.7.2 (no exposing native technologies to such software without Apple's permission) beside 4.2, fetched 2026-12-20 (S21, last updated October 16, 2026): review judgements, none a hard constraint; bundled page code is the safe iOS reading (theory).
M3 answered in part with a source: Capacitor's web is on an official page ("Capacitor fully supports traditional web and Progressive Web Apps", S24, docs/web), so only desktop is written "not found"; the ruled-out cell reads "nothing"; the recommendation says "the only shell found whose official pages name both phones and computers".
m1: S18's 2025-09-29 update reported; the current WebSockets state from Chrome Platform Status (S26, updated 2026-03-24): "Proposed", milestone 147 desktop and Android, none for WebView; shipped or not and WebView's gating: not found.
m2: the allowlist's `@RequiresFeature(... CROSS_ORIGIN_ISOLATED_ALLOWLIST ...)` quoted (S11), `isFeatureSupported` (S25); the probe reports it and the WebView version.
m3: quinn's `rebind` quoted (S23, 0.11.12): it watches nothing, the relay supplies the signal; no iOS CI (quic.md §2), untested on iOS.
Line doc `docs/lines/native.md` updated. Plain words for the owner extended (the app answers the page's few requests; the server's native protocol must be on; Apple's rules favour shipping the page inside the app on iPhones).
Fixtures and limits: documents only, nothing built or run; pages fetched with curl 2026-12-20; chromestatus read through its JSON API.
In plain words: the study now counts the relay's whole job, Apple's update rules and Chrome's coming prompt for local WebSockets; the recommendation (Tauri with a local relay) stands, provisional on the two-phone probe.
Owner: nothing new.
