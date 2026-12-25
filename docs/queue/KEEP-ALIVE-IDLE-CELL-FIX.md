state: done
started: 2026-12-25 21:23 UTC
heartbeat: 2026-12-25 21:58 UTC
by: RRmNxJbL
outputs: claude/keep-alive-idle-cell bbac7615d, draft PR 917

## Resume

2026-12-25 21:42 UTC: 22:45 all pushed (bbac7615d), PR 917 retitled and body rewritten, NATIVE-IDLE-PHONE-TOOLS appended. Next: CI on bbac7615d, then ledger.py done.
2026-12-25 21:39 UTC: 22:25 Chromium hold run (container, 45 s x3, 180 s x2 alive, control dead), page re-scoped and ADR section pushed (8d0ac0de4); CHOICES page corrected on the ledger. Next: gate, PR 917 body, line doc, done.
2026-12-25 21:26 UTC: 21:50 inputs read (B1, the ADR, quiche main 211fce416 ping source, idle-session-redial.md). Next: Chromium 30 s hold (container or runner), re-scope keep-alive-on-a-phone.md onto the native client, CHOICES page §10/§17/plain words on the ledger.
2026-12-25 21:23 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: the keep-alive phone cell re-scoped before any run, on `claude/keep-alive-idle-cell` bbac7615d, draft PR 917 into `claude/release-v0` (CI green: gate lab, gate product, deploy, parts, gate-passed).
(1) Which clients ping: Chromium every 15 s while a stream is open (*source*, QUICHE `211fce416` `quic_ping_manager.cc` "Clients send 15s PINGs to avoid NATs from timing out.", `ShouldKeepConnectionAlive()` = active streams > 0; a WebTransport session holds its CONNECT stream, so for its life, *derived*); Chrome on Android by that source only; the native client does not (`transport.rs`, quinn's default; it redials, idle-session-redial.md); Safari not known.
(2) *Measured*, behaviour only (one cloud container, not a runner: headless Chromium 159, loopback, no server flag, quinn's 30 s, `us_cine_smoke`): alive after 45 s 3 of 3 and 180 s 2 of 2; a 5 s-timeout control died. `lab/scripts/idle_hold.mjs`; the ADR §At the deployed 30 s; raw rows committed.
(3) The native client's lever is its own `keep_alive_interval` (one line), named with its cost (a radio wake every 10 s, 30–63 s of 60 active on mobile, *derived*).
(4) `keep-alive-on-a-phone.md` rewritten in place: the decision is now the native client's b (keep-alive) against a (redial on the next ask); the server's flag stays unset (moot for Chromium); the Compose app's idle visit on the phone, about 50 min, about 35 MB. Cell K and `hS` removed from `lab/phone/`. CHOICES-OWED-A-MEASUREMENT/page.md table, §10, §17 and plain words corrected in place, dated (ledger a315ac21e).
Action: the cell owes three tools (the server's address in `idle.sh`, the wait read finer than a 50 ms poll, the radio read): NATIVE-IDLE-PHONE-TOOLS and its review appended.
Gate: local stops at the WASM prerequisite; comment budget, settings, personal paths, links (3 unresolved, same on release-v0), lab/phone tests and line-doc size on the merged tree run by hand.
Minor: the server's `--keep-alive-interval-ms` help says "A browser has no such knob, so this is the only lever", too strong given Chromium's ping; left for the minors' row.
For the owner, in plain words: Chrome keeps a quiet connection alive by itself, so the server's keep-alive would change nothing for Chrome readers and stays off. Our native client is the one that lets a quiet connection go; whether it should keep its own alive, at the cost of the phone's radio, is now the phone cell, once three small tools land.
