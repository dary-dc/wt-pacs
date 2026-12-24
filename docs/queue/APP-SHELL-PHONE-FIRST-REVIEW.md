state: done
started: 2026-12-24 20:55 UTC
heartbeat: 2026-12-24 20:58 UTC
by: 9gcDVzi7
outputs: claude/work-ledger f59208382 (findings, fix row, TAURI-ARM amended); no PR

## Resume

2026-12-24 20:58 UTC: 2026-12-24 20:59 UTC: findings pushed (ledger f59208382): B1 blocker, m1, m2; APP-SHELL-PHONE-FIRST-FIX and its review appended; APP-SHELL-TAURI-ARM amended. Next: ledger.py done.
2026-12-24 20:55 UTC: 2026-12-24 20:58 UTC: claimed; read the brief, §Reviews and the page (ledger 0abbe678b). Next: check P1-P8 at their URLs and the repo quotes at c5089e005; findings to docs/queue/APP-SHELL-PHONE-FIRST-REVIEW/findings.md on the ledger.
2026-12-24 20:55 UTC: claimed. Next: the brief.

## Result

Findings: docs/queue/APP-SHELL-PHONE-FIRST-REVIEW/findings.md (ledger f59208382). Blind review; nothing built or run.
Quotes: all of P1 to P8 found verbatim at their sources (wry 0.58.2 lines checked in the crate itself). The quotes from AS, VS, IS and Q were found at c5089e005, and the 894,202 B of .wasm was recomputed. None is wrong.
B1 (blocker): the page ranks Tauri 2 below its best on Android. Two Tauri mechanisms the page did not read cover both Android steps. First, tauri-plugin-localhost 2.4.0's on_request hook, verbatim: "add or override headers on the Response". It gives loopback serving plus the Document-Isolation-Policy header. Second, register_uri_scheme_protocol (tauri 2.13.1) returns an http::Response whose headers are our own.
Derived from B1: on reading, the plain WebViews and Tauri are level for phones, and Capacitor stays third. The only remaining difference is that just one of them has been built, which is losing to the build.
Minors: m1, Capacitor's Android serving can be read, and it is shouldInterceptRequest. m2, the isolation measured on the S23 was on the assets origin, not on the viewer's loopback origin.
Appended APP-SHELL-PHONE-FIRST-FIX and its review. Amended APP-SHELL-TAURI-ARM: Tauri's best Android arm uses the localhost plugin with the header from on_request, and the row now waits for the fix.
Scope: docs and source read 2026-12-24; no phone, emulator or simulator run.
In plain words: the page was right that iPhones make no difference between shells. On Android it said Tauri's ready-made pieces can't do the two steps our viewer needs, but one Tauri plugin does both. So on paper the plain web view and Tauri are now even, and the coming Tauri test decides between them.
Owner: no new decision.
