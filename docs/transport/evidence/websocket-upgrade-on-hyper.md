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

## Run 1, 2026-12-24 (protocol at `49dd6477d`; rows `lab/reports-in-server/rows/ws-timed-1224.tsv`)

54 runs, none VOID. **Measured**, ms, median (interquartile range):

| arm | fill | first exact picture |
| --- | --- | --- |
| A, the parent | 261.5 (227–310) | 223.5 (214–229) |
| A2, the parent again | 246.5 (219–295) | 215.0 (206–228) |
| B, on hyper | 289.5 (231–302) | 209.0 (203–218) |

**Verdict by the rule as written: over on the fill, within on the first picture.** The floor is 15 ms on the fill (A against A2) and
8.5 ms on the first picture; B's fill median exceeds A's by 28 ms, past 15 + 10; B's first picture is 14.5 ms faster than A's.
**What the rows show besides (measured):** every arm's fill falls in two modes, 205–246 ms and 270–362 ms, with two of A2's between,
247 and 252 ms (rounds 2 and 17; *corrected 2026-12-24*: was "with nothing between"); B had 13 of its 18 runs in the slower mode, A 9
and A2 8, its 252 ms counted slower (7 over run 2's 260 ms cut, which gives p ≈ 0.08, *derived*). The medians sit on the split between the modes, so they move with the mix: a
Fisher exact test of 13/18 against 17/36 gives p ≈ 0.15 (*derived*), not a difference this run can tell from chance. Theory names
no cost of hyper's on the fill that would not also reach the first picture, which B reached sooner. **Scope:** loopback, tiny frames,
this container; nothing past it.

## Run 2, pre-registered 2026-12-24 before it ran, after run 1's two modes

**Why:** run 1's rule read the medians of a two-mode quantity; this run asks whether B lands in the slower mode more often.
**Primary read:** the share of each arm's fills over 260 ms (the gap run 1 showed), B against A and A2 together, by Fisher's exact test,
two-sided. **Over** if p < 0.05 with B the slower *and* run 1's median rule also reads over; **within** otherwise. The first picture by
run 1's rule. Everything else as run 1: the same binaries, script, fixture and host, **60 rounds**, rows
`lab/reports-in-server/rows/ws-timed-1224-run2.tsv`.
**The first attempt at run 2 stalled** at round 18 (53 rows, `ws-timed-1224-run2-stalled.tsv`, not read): B's server could not bind
its TCP port, taken although its UDP one was free, and the script waited for it without end. The script now picks a port free for
both and starts a server that exits again; run 2 was then run whole from round 1, nothing else changed.

## Run 2, 2026-12-24 (at `47737e5ae`; rows `lab/reports-in-server/rows/ws-timed-1224-run2.tsv`)

180 runs, none VOID. **Measured**, ms, median (interquartile range), and the fills over 260 ms:

| arm | fill | over 260 ms | first exact picture |
| --- | --- | --- | --- |
| A, the parent | 274.0 (236–316) | 34 of 60 | 234.0 (216–255) |
| A2, the parent again | 288.0 (250–321) | 40 of 60 | 235.5 (224–249) |
| B, on hyper | 269.5 (243–314) | 33 of 60 | 234.0 (220–252) |

**Verdict: within, on both.** B's share of slow fills, 33 of 60, against 74 of 120 for the parent's two arms: Fisher's exact test
p = 0.42 (*derived* from the rows); B's fill median 4.5 ms under A's, its first picture equal to A's, inside the floors (14 ms on
the fill, 1.5 ms on the first picture). The two modes of run 1 are less clean here (fills 194–386 ms, spread through). Run 1's median rule, applied to run 2, also reads within (B 269.5 against A 274.0, *derived*), so the
rule added after run 1 did not decide it. **The listener on hyper ships.** Run 1's over on the fill was its medians reading the mix of two modes; its rows stay as they are.
**Scope:** the WebSocket over loopback in this container, a 60-frame series of tiny frames, headless Chromium on SwiftShader, one
page at a time; a real link's RTT, a phone, many readers at once and nginx's tunnel are not measured.
