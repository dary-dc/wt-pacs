# Does the WebSocket's upgrade on hyper cost the reader its first picture or its fill?

**Protocol pre-registered 2026-12-24 by the build of the visit reports in the server, before its first counted run.** The upgrade's
code moved (`server/src/transport/websocket.rs`: hyper's HTTP/1.1 parser in place of tungstenite's handshake, so one listener takes a
visit report's `POST` too; `docs/adr/telemetry-in-production.md` §10.4 step 1 asks this timing).

## Decision

* **Within the floor:** the listener on hyper ships with the visit reports.
* **Over it:** the upgrade goes back to tungstenite's own handshake and the report's `POST` is told apart before it (§10.2's two
  paths), as a fix row of its own.

## Theory

One HTTP/1.1 request and its 101 either way, the same TLS, the same socket options: hyper adds a parse of microseconds and no round
trip. **Predicts** B's medians within the A–A2 floor of A's. **Refuted** if B's median first picture or fill exceeds A's by more than
the floor plus 10 ms.

## Protocol

* **Arms:** A and A2 the parent's `series-server` (`claude/release-v0` `8d8f81d40`, release build), A2 the noise floor; B this
  branch's (release build). The same page, this checkout's, `?client=ws`, the TypeScript downloader on the WebSocket; the same
  certificate, trusted by its key (a WebSocket cannot pin a hash).
* **Order:** `lab/order.mjs`'s Williams order of the three arms, by round; each run its own server process on a fresh port and its
  own Chromium (`client/viewer/check.mjs --url … --client ws`).
* **Fixture:** 60 copies of the contract's grey frame (`client/contract/frames/grey-16.j2c`), one series, every frame exact.
* **Host:** this cloud container, loopback, Playwright's headless Chromium on SwiftShader; times compared only between these arms.
* **Read:** each run's fill and first exact picture, ms, as `check.mjs` prints them; a run with any `FAIL` (its page off the WebSocket
  included) is VOID and reported. 18 rounds.
* **Command:** `lab/reports-in-server/ws-timed.sh <parent series-server> 60 18`; rows in `lab/reports-in-server/rows/`.
* **Not measured:** a real link (loopback has no RTT to speak of), a phone, a host under load, TLS through nginx's tunnel.
