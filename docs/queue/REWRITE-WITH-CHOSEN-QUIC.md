state: done
started: 2026-12-26 17:16 UTC
heartbeat: 2026-12-26 17:32 UTC
by: CL9NomFW
outputs: claude/rewrite-with-chosen-quic, b9daee6d2, PR 1008

## Resume

2026-12-26 17:30 UTC: page pushed 609bafa0f; next: README §C one line, docs/lines/app.md, append two trial rows and reviews, gate, draft PR into claude/app-docs-gather
2026-12-26 17:28 UTC: all three source sets gathered (scratchpad); writing docs/app/evidence/rewrite-with-chosen-quic.md
2026-12-26 17:25 UTC: two of three source sets in scratchpad (toolkits, other libs); waiting on C libs; next: write docs/app/evidence/rewrite-with-chosen-quic.md
2026-12-26 17:24 UTC: toolkits and other-libs sources gathered (scratchpad); C-libs agent still running; next: write the evidence page
2026-12-26 17:24 UTC: toolkits sources gathered (scratchpad, not in repo); two library agents still running; next: write the evidence page
2026-12-26 17:17 UTC: branch pushed at 863b412e6 (base); three source-gathering subagents running (C libs, other libs, toolkits) into scratchpad; next: write docs/app/evidence/rewrite-with-chosen-quic.md
2026-12-26 17:16 UTC: claimed; branch claude/rewrite-with-chosen-quic from claude/app-docs-gather 863b412e6 (local, not pushed yet); next: read docs/native/quic.md, then sources per library
2026-12-26 17:16 UTC: claimed. Next: the brief.

## Result

`docs/app/evidence/rewrite-with-chosen-quic.md` (b9daee6d2, draft PR 1008 into `claude/app-docs-gather`); read only, sources 2026-12-26 at pinned commits, nothing built or run; no library documents its size.
Source: quiche (iOS and Android build sections, CI builds) and LSQUIC ("tested on … iOS - ARM", "Android - ARM") document phones, MsQuic "best-effort … no support guarantee"; none has a WebTransport client, so each reaches us over `wt-pacs/1` (`--raw-quic`, off today).
Source: `web-transport-ffi` 0.4.0 (quinn under UniFFI) is the one library documented on both phones (Swift iOS 16, Kotlin minSdk 24) that speaks WebTransport to the server unchanged, hash pin included; it exposes no socket, no move, no 0-RTT, and caps unread data at 10 MB.
Source: Apple documents no WebTransport API; Network.framework is raw QUIC with no controller, move or 0-RTT option. Cronet/HttpEngine: HTTP only, no iOS. Google QUICHE, ngtcp2, picoquic: no phone documented.
Derived: every toolkit calls C; only Swift and Kotlin get a ready binding; Flutter, React Native and .NET need our binding; React Native copies at least once into JS.
Appended: CHOSEN-QUIC-WEBTRANSPORT-TRIAL (Swift and Kotlin over web-transport-ffi) and CHOSEN-QUIC-RAW-TRIAL (Network.framework beside quiche on `wt-pacs/1`), each with its review.
Gate: stops at prerequisites here (wasm-pack absent); the docs steps run alone, green but for pre-existing hits; CI did not run.
In plain words: the "everything rewritten" option looked worse than it is because only each phone's own networking was read. A library we pick removes that: a young one gives our exact WebTransport on both phones with no server change, but hides the socket, so a network change means reconnecting; older C libraries give plain QUIC, which our server speaks behind a switch that is off today. Two emulator and simulator trials, queued, would settle which works.
