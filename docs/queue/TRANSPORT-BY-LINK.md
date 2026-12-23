state: done
started: 2026-12-23 01:37 UTC
heartbeat: 2026-12-23 01:43 UTC
by: UoPkfTXV
outputs: claude/transport-by-link 2c04503b3, PR 697

## Resume

2026-12-23 01:42 UTC: page pushed b132db87f on claude/transport-by-link (docs/transport/evidence/transport-by-link.md, design.md T6, lines/transport); next: draft PR into claude/fast-link-run, then done
2026-12-23 01:40 UTC: sources read (netinfo spec, MDN BCD 8.1.14, Android, Apple NWPath json, Windows, NetworkManager); writing docs/transport/evidence/transport-by-link.md on claude/transport-by-link (from fast-link-run 2d42a6871); next: page, design.md T6 line, lines/transport.md, draft PR into claude/fast-link-run
2026-12-23 01:37 UTC: claimed; branch claude/transport-by-link from claude/fast-link-run 2d42a6871 (reviewed); next: read transport design + fast-link evidence, write docs/transport/evidence/transport-by-link.md
2026-12-23 01:37 UTC: claimed. Next: the brief.

## Result

Done: `docs/transport/evidence/transport-by-link.md` on `claude/transport-by-link` at `2c04503b3`, draft PR 697 into `claude/fast-link-run`; theory on the rows on file, no run; design.md T6 and lines/transport updated.
(1) WS leads WT by more than the 5 % bar on F in one clean cell only, 300 Mbit/s · 40 ms (×0.88, measured, one run), made by WT's ~300 ms slow start in 9 of 10 visits; at 1 Gbit/s · 40 ms WS trails (×1.27), at 5 and 150 ms they tie or WT leads. Under loss the sign follows the senders (WS ×0.96 with both on Cubic, ×1.01–1.14 with both on bbr). WS's jump lead is WT's release, fixed in JUMP-WAIT. WS costs the server ×0.145 of WT's CPU a GB (measured, stacks.md): a capacity point, not a per-link one.
(2) A page cannot tell wired: `navigator.connection.type` is ChromeOS-only on desktop Chrome, absent in Edge, Firefox, Safari (MDN BCD 8.1.14, verbatim); Chromium caps `downlink` at 10 Mbit/s.
(3) Rules: always WT with fallback; by type; by a first-second measurement remembered per host; the server's choice. Switching inside a visit costs ~3 RTT (120 ms at 40 ms, derived) against ≤94 ms to win; a remembered choice learns a per-visit start, not the link.
(4) Native: Android, Apple (NWPath; linkQuality from 26), Windows, NetworkManager all report the first hop (their words, verbatim); Android needs ACCESS_NETWORK_STATE (normal). Good for re-dial on change and for the asking policy (metered), not for choosing the transport.
Verdict: no rule earns its code, page or app; provisional at 40 ms. Smallest test: WT-START-MODE's after-arm with WS interleaved at 300·40 and 1000·40; only WS > 5 % ahead there reopens a rule (the server's choice).
Problems found already have actions (WT-START-MODE for the slow start, JUMP-WAIT for the jump, the field UDP-failure rate for the fallback), so no row appended.
Fixtures: one CI runner model, Chrome 158 headless (clean, one run); the relay's 20 Mbit/s model (lossy); one series; no phone, real Wi-Fi, Safari or Firefox.
In plain words: the WebSocket beat our connection on only one clean link, and only because our connection sometimes starts late, which varies load to load and is being fixed. A web page cannot even tell if a desktop is wired, and an app sees only its first cable or radio, not a slow line behind it. So no rule is worth writing now; the WebSocket stays the fallback for networks that block UDP.
