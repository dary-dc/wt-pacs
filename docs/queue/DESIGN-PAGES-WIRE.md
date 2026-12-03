state: done
started: 2026-12-02 08:07 UTC
heartbeat: 2026-12-02 08:11 UTC
by: dGYpjGzf
outputs: claude/design-pages 686dd95d2 (docs/design/wire.md; docs/lines/release.md), draft PR 469 into claude/eval-release (delivery.md, client.md, wire.md)

## Resume

Done. Next: DESIGN-PAGES-REVIEW reviews PR 469 with PR 465 and merges both by the week's rule; on merge, delivery.md's
and wire.md's permalinks to the map become the relative README.md (the PR body says so).

## Result

1. docs/design/wire.md, four decisions one screen each, a Mermaid diagram and a reader's question each:
   (1) WebTransport the one wire: ready in 2.12 round trips (measured) against the WebSocket's 3 (derived); one shared
   stream, so a loss ties TCP (frame gap p99 1 368 ms QUIC, 1 522 TCP at 1 %, measured); ~2x TCP's CPU a byte and
   throughput ties below ~500-600 Mbit/s (source); no migration, no 0-RTT in Chrome (source; 0 PSKs in 216 dials,
   measured); UDP blocked on 3-5 % of networks (source, 2016) is the WebSocket's reason, reach not speed.
   (2) Asks before the bulk: the useful frames in 0.30-0.68 of a sequential fill for two round trips (measured); the
   URL's ask -1.06 round trips (measured); the drain 6 MiB / G + one RTT: 2.8 s at 18 Mbit/s, 0.49 at 103 (derived).
   (3) The links: profiles quoted from link-profiles.md (claude/link-profiles-map, not in the release); the carrier
   predicted to decide no delivery below ~500 Mbit/s; P7 the carrier's pre-registered test.
   (4) The read path: a cached frame 60.9 us against 152.3 (measured); a cold fill's misses 59-66 % to 0.7-1.1 %;
   a dbts_b1 exact session 1.544 s server CPU, 291.87 MB, +11.32 MB peak (measured 11-24, before PRs 453 and 458).
2. Checks: check_links 0 unresolved; all ten Mermaid diagrams of the three pages rendered (mermaid 11.4.1, headless
   Chromium), one of wire.md's fixed to parse; gate not run (docs only). Nothing measured.
3. Fixtures and limits (the page's §5): three timed DBT volumes, largest dbts_b1 107 MB; 4-core GPU-less cloud hosts,
   headless Chromium 141 and 158, loopback or the userspace relay; one phone on one home Wi-Fi link; link profiles
   from published measurements, none of a hospital reader; no Safari, 5G, handover, timed WebSocket fill or server at
   scale.

*For the owner:* this page explains how the bytes travel. Every frame goes over one WebTransport connection on one
shared stream; QUIC's usual advantages (a lost packet holding only its own stream, surviving a Wi-Fi to cellular
switch) do not apply to us, so a plain TCP WebSocket is expected to tie it on ordinary links and lose only one round
trip at the start; that is why the WebSocket is a URL switch to measure later, and the fallback where UDP is
blocked. The browser alone decides the order: what the reader asks for jumps ahead of the background download, and
the one price is that a jump waits for what is already in flight, about half a second at a typical cellular rate
(derived). The server reads a cached frame in about 60 microseconds and uses io_uring only on a miss; serving
the largest volume exact cost about 1.5 s of server CPU a session (measured before the cache). Owner decisions: none.
