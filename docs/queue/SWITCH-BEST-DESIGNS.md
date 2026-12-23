state: done
started: 2026-12-23 05:08 UTC
heartbeat: 2026-12-23 05:18 UTC
by: qE5J8ywU
outputs: claude/switch-best-designs 5c03cf15b, draft PR 712

## Resume

2026-12-23 05:17 UTC: page pushed c2cdd4e1b on claude/switch-best-designs (docs/transport/evidence/switch-designs.md, design.md line); next: append the first-ask statistic fix row + review to the queue file, line doc, gate, draft PR, done
2026-12-23 05:08 UTC: claimed; reading sources on claude/switch-best-designs (from release-v0 d38be878b); next: write docs/transport/evidence/switch-best-designs.md
2026-12-23 05:08 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: theory on the numbers on file, nothing run. Page `docs/transport/evidence/switch-designs.md` on claude/switch-best-designs (c2cdd4e1b, line doc after it), draft PR 712 into claude/release-v0; design.md §Open (a handover) one line.
The six designs (reconnect or move x after the loss, on the signal, before), each at its best with round trips, resends, server work and what a browser, an Android app and an Apple app can do; moving's benefits in full, each with its worth and the reconnect design that buys the same (an ask by offset, a standby, a resumable session).
Best reconnect against best move, by switch: within about +-0.25 s on every switch with numbers (derived); the large term is who hears the loss: the phone's own switch under 0.2 s (measured 12-22), the browser's noticing and re-dial 1.3-2.6 s (derived).
Found: the emulated "move 190 ms, re-dial 108 ms" is a statistic's artefact; on the committed rows both arms land the frame 690-693 ms after a 500 ms switch at 0 % loss (derived). emulated_rows.py times from the last ask, hiding D1's dial and S_b; SWITCH-WAIT-FIRST-ASK and its review appended (ledger fef1ee5a7).
Sitting 3: fill-1 decides move against reconnect (predicted: a native reconnect suffices at dbts_a1's frame size); four changes named (time from the first ask; read persist.netmon.linger; log f/F; a standby arm if built); the smallest emulator run first: one runner cell at the full frame sizes.
Gate: stopped at prerequisites (no WASM build in this container); check_links (no new unresolved), personal paths and line-doc size run directly and pass.
Fixtures: one phone, one carrier, two evenings, svc wifi switches; emulated rows on 4-vCPU runners, behaviour only.
Owner: whether a standby arm (a connection kept open on mobile) is built into the switch client for sitting 3.
