state: done
started: 2026-12-12 14:48 UTC
heartbeat: 2026-12-12 14:53 UTC
by: rsTPAf3B
outputs: claude/exact-behind-fill 3e6ad4243 (docs/design/exact-behind-fill.md; docs/lines/client.md), draft PR 524 into main (the brief names no branch), not merged
## Resume
2026-12-12 14:53 UTC: done. Draft PR 524. Gate --quick --no-browser stops at its prerequisites here (no WASM client build: missing transport_wasm_bg.wasm); comment budget ok; docs only.
2026-12-12 14:52 UTC: page pushed on claude/exact-behind-fill 3e6ad4243 (from claude/release-v0 ec48c80dd). Next: gate --quick --no-browser running; draft PR into main (the brief names no branch); Result; done; DONE.log.
2026-12-12 14:48 UTC: claimed (docs/queue-2026-12-09.md, first due row with its needs met after SLOW-LOAD-CAUSE, taken by another worker at 14:48). Theory only, nothing built, nothing run against the host.

## Result

Fixtures and limits: theory only, nothing built or run. Inputs: LINK-CEILING (as corrected by LINK-CEILING-FIX; relay forms LOSS, DEEP18, LTE, CLEAN, one 4-vCPU container, headless Chromium, software decode; `dbts_b1` view `-q8-g8`, exact frame 2.15 MB), READ-AHEAD-O1 (same relay, `dbts_b1-q8-g8`), EXACT-LEVERS (the 12-03 release, Cubic, before ranked streams; 18 Mbit/s, 20 and 800 ms queues). No phone, no radio, nothing past the host's ~53 Mbit/s. Sources fetched 12-12 and quoted verbatim (§6): RFC 9000, 9002, 6817, the W3C WebTransport draft of 4 Dec 2026, quinn 0.11.11, quinn-proto 0.11.19; two quoted second-hand from EXACT-PATH-OPTIONS (said).
1. **Why** (theory, from measured ratios): the exact frame has its own connection; the fill's bytes already stand in the one bottleneck FIFO in front of it, and the fill's connection shares the rate beside it until its run ends. Quinn's ranks are per connection (S6), so no rank reaches it. The idle start is small under BBR (~240 kB) and the same at rest. The brief's 1.2-1.6 s is LINK-CEILING's first figure; its fix's 1.3-1.7 s, ×2.3-2.8, is used.
2. **Options** (§3): P pause the fill while owed (the owner's Amendment 12; built on `claude/exact-levers`, measured −2.3 s at 800 ms queue on the old release, +0.9 s on the view's refill, never merged; as built it also holds a jump's ask: to change); P′ pause only the keep part; B bound the fill's bytes in flight (lab lever, server default); C the exact frame on the view's session (structural, measured slower under 1 % loss, A stays for V0); S LEDBAT for the fill (slows every page; not in quinn); H browser hints (sender-side only: no effect, by source); J pooling (impossible: two origins, cert hashes).
3. **Next** (§5): P, never pausing a jump, under both presets, with B as a second arm, interleaved against the release on LOSS, DEEP18, LTE, CLEAN and the host; rule written before any row.

**For the owner, in plain words**: pressing *Lossless* while the view still downloads is slow because the exact picture travels on a second connection, and the view's download is already queued in the network ahead of it and keeps competing with it: 1.3-1.7 s extra on slow test links, up to five times the minimum under read-ahead. You already decided the answer in principle (the download pauses while the exact frame is on its way); it was built once in the lab and saved 2.3 s on the slowest link, but never reached the product. The other ideas either cost the wire and server a redesign and lose on lossy links, or do nothing because the browser's priority settings only order what the browser sends. Recommended: bring the pause in, so it never holds back a jump, and time it against today's release before adopting it.
Owner decision: none now; the pause's refill cost will be the owner's to weigh after its measurement.
