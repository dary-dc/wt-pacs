state: done
started: 2026-12-24 20:28 UTC
heartbeat: 2026-12-24 20:35 UTC
by: BYj3qz63
outputs: claude/native-transport-decision 985f1eb9a, PR 823 (draft into claude/app-options)

## Resume

2026-12-24 20:32 UTC: 21:05 sources read (WA, routes-compared, native-migration, connection-migration, candidate-discovery, memory-that-follows, client-cost-emulated, reconnect-0rtt, quic-part-levers; Chromium 159 session files, MDN BCD 8.1.14, QUIC SIGCOMM'17 fetched to scratch). Next: write docs/app/decision.md.
2026-12-24 20:29 UTC: 20:35 branch at 39f62f154 (release-v0 + app-options merged). Next: read the named evidence, write docs/app/decision.md.
2026-12-24 20:28 UTC: claimed. Next: the brief.

## Result

Done: docs/app/decision.md on claude/native-transport-decision 985f1eb9a, draft PR 823 into claude/app-options; README's pointer and Open 5, lines/app in step. Theory and others' evidence only; nothing run.
Per step (recommendation, how sure): 1 native for noticing (Safari and Firefox have no `change` event: MDN BCD 8.1.14), a connection held ready on mobile and the choice of network; migration is not the reason: it adds only the landed part of a half-received frame over an early connection, the window resets on a new address, path validation costs about a handshake (medium). 2 ours: watch the OS, bind, send first (no keep-alive: 78 of 80 emulated fills never finished); Chromium closes idle sessions by a default no source states a reason for (labelled our reading) (high on source). 3 0-RTT not now: 0 to one R on a quiet server, two server changes (high). 4 Android: network only, page kept; iOS only if an iPhone runs the page: its memory limit is undocumented, Safari froze 13-17 s on test Macs; emulator page cost 1.98x memory, 1.73x CPU vs Compose (unreviewed) (Android medium, iOS low). 5 stores, two systems, Kotlin and Swift; computers keep the browser; UDP-blocked (4.4 %, 2016) served by the page's WebSocket inside the app. 6 way back: the part behind the page's carrier, no state of its own.
Skeptic's case for the browser (frames held ahead may hide the switch) and for a full native app included. Owed on a phone, for PHONE-PLAN-NATIVE: its §Owed, five items.
Gate: stops at the missing WASM build in this container (gate.log); links (base's 3) and personal paths pass; docs only.
For the owner: when a phone leaves Wi-Fi no browser keeps our connection, and most of the 1.6-2.7 s measured is the phone switching and the page noticing. An app can be told at once and keep a second connection ready on mobile; moving the old connection buys little more. Keeping our page inside the app keeps all of today's client and the way back to the browser, but on an iPhone its cost is unknown.
Owner decision: whether to build the network part native for Android now and decide iOS after one iPhone sitting runs the page kept (the recommendation, provisional).
