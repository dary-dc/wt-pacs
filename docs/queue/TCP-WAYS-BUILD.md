state: done
started: 2026-12-10 19:07 UTC
heartbeat: 2026-12-10 19:22 UTC
by: WzyFT8my
outputs: claude/tcp-ways 56282f589 (from claude/h3-ask-fill 67806d92f): docs/transport/delivery-prior-art.md §8.2 *The TCP ways* (protocol 8f75dd0c7, before any code; Built notes), lab/net-client/{h3.mjs, h3-cells.mjs, h3/index.html, h3_read.py, check.sh, h3.test.mjs, h3_read_test.py}, lab/host/h3.py (kernel TCP settings printed), docs/lines/transport.md; docs/queue/TCP-WAYS-BUILD/{mutants.txt, loopback.txt}. No PR (none asked); nothing merged; nothing run against the host.
## Resume
2026-12-10 19:07 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; HOST-OUTAGE running (heartbeat 18:58); RANKED-DEEP-CAUSE-FIX-REVIEW's input claude/ranked-deep-cause and H3-ASK-FILL-RUN's input claude/h3-ask-fill moved under 20 minutes ago; this row next in table order, its input claude/h3-host-build unmoved since 17:18).
2026-12-10 19:13 UTC: protocol, cells, tests pushed (the 19:43 heartbeat written then was a typo for 19:13).
2026-12-10 19:22 UTC: done. Nothing to resume. Next: TCP-WAYS-BUILD-REVIEW.
## Result
1. **Built**, on `claude/tcp-ways` from `claude/h3-ask-fill` (the brief names `claude/h3-host-build`; the arms plan and the
   C3/C4 harness live on h3-ask-fill, a descendant, so both first-group builds share one harness). The plan's item 2 as cells
   **T0, T1, T2** (§8.1's C0, C1, C2; T2 adds frame 40 again 5 s after the 1 s ask, C2a5) with arms W, W′, **WS** (the
   product's `client/transport/ts/ws-session.ts` in the harness page, read at W's boundary: m3 closed) and **H2** (S's `fetch()`
   from a second Chromium with `--disable-quic`, quoted at 141.0.7390.37; void unless every request reads `h2`).
2. **Protocol first** (§8.2, `8f75dd0c7`): predictions re-derived for this path's 117-178 ms (fills ×0.95-1.10; C2a
   ×1.00-1.40, the plan's relay ×0.95-1.05 not carried; C2a5 ×1.8-2.8 against the plan's ×1.2-1.7; a tie if the host has
   `tcp_slow_start_after_idle` 0); the host's TCP sysctls and the runner's `tcp_rmem` printed.
3. **Tests**: H2's protocol rule, the cells' arms, WS and H2 against W per reading, C2a5's and C1f's floors; 11 mutants
   killed (one survivor first, the test fixed). The gate's lab, budget and link steps pass; the whole gate not run (no WASM
   toolchain here). Product untouched (no diff under `server/`, `client/`, `deploy/`).
4. **Loopback, a function check, no number** (Chromium 158, `series-server --websocket` built here, a Node HTTP/2 stand-in
   for S, a synthetic 48-frame series of random bytes): T0 and T2, 21 checks, none void, every frame on its hash, every H2
   request `h2`; WS fails only when `ws_url` points at a closed port. W and WS ran through a scratch copy whose page
   Playwright served (no HTTP/3 server could run here); T1, nginx's 443 tunnel and Chromium 141 not exercised.
5. **For the run**: WS through nginx's 443 needs the deploy in `published` mode, which also publishes W from Docker's bridge
   (named in §8.2); about 24 host minutes and 2.6 GB a run (derived), more than the plan's 15 min by W′ and the 5 s ask.
6. **For the owner, in plain prose.** Nothing was measured yet: this row built the test that will compare our WebTransport
   with the two ways a browser falls back when UDP is blocked, our WebSocket and ordinary HTTP/2 downloads. Both run over TCP,
   and TCP has one known cost our transport avoids: after a pause of more than a fraction of a second, the server's operating
   system shrinks how fast it may send, and after about five seconds it starts again from the beginning. So the test asks for
   an image one second and five seconds after a download, besides the big download and the cold first image. The prediction,
   written before any result, is that the big downloads tie, the one-second ask costs a little and the five-second ask about
   twice as long over TCP. Running it needs the server switched for an hour to the mode where the WebSocket goes through the
   web server on port 443, as a real deployment does. Nothing to decide now.
