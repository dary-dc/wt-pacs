# One connection for both series: can the exact downloader go?

Row ONE-CONNECTION-TRIAL (`claude/work-ledger:docs/queue-measure-2026-12-22.md`), 2026-12-23, branch
`claude/one-connection-trial` from `claude/exact-pauses-fill` at `c79063c68`. It runs the smallest trial that
`docs/client/evidence/one-downloader.md` (`claude/one-downloader` `e5015c2c8`, PR 672; cited *O:§*) names, as written.
Labels: **measured** (this run's rows), **read** (code at `c79063c68` unless another commit is named), **derived**
(computed here, the arithmetic shown), **theory** (argued, untested). Words are the [glossary](../../glossary.md)'s.

**This page down to §Results is pushed before the first counted visit**; the commit is cited in §Results.

## The decision

Whether the exact series' downloader can go: one connection carrying the view and the exact frames, the exact frame
first in line (O:§2's option (b)). The pause measurement ([`exact-frame-behind-the-fill.md`](exact-frame-behind-the-fill.md),
same branch) left *P with R* (the fill paused and its owed streams stopped, the lab key `pause: stop`) as the owner's
choice; O:§4 orders (b) to be tried only against that winner.

| outcome (by O:§5's rule, below) | leads to |
| --- | --- |
| C passes: faster than P with R beyond its interval on two of LOSS, DEEP18, LTE, slower nowhere | a product design of one session naming the series, proposed to the owner before any build (a structural change: wire, server and client) |
| C ties P with R, or passes against the release only | two downloaders stay; P with R stays the owner's choice, now with C's bytes and CPU beside it |
| C slower beyond its interval on any cell, or the first picture or a jump slower | two downloaders stay, tuned by P, B or R (O:§5) |

## 1 · Theory, before any run

### What goes away, and what does not (read)

| part | today | one connection |
| --- | --- | --- |
| **a worker** | two downloader workers a pair: the view's, and the exact's from `View.connectExact` (`client/view/view.js:83-90`, `new Worker(…downloader.js)`) | one; its heap is not measured by any row (O:§2) |
| **a session** | two WebTransport sessions, two QUIC connections, each with its own handshake, controller and idle timer; the exact one dialled at the pair's check (`client/viewer/viewer.js:111`) | one; no second dial, no second slow start |
| **a decoder** | the exact downloader's one OpenJPH decoder (`viewer.js:367`, `decoders: 1`) | **does not go**: the exact series is HTJ2K, the view AV1, so one downloader holding both still needs it. Making it lazy is a separate setting (`claude/idle-decoders` `823a5b45f`, O:§3 (c)) |
| **an admission place** | 2 a page against `--max-sessions-per-address` 16 (`server/src/transport/admission.rs:9`): 8 pages behind one address | 1 a page: 16 pages |
| **code removed** | `viewer.js` `connectExact` (19 lines, 360-378), `View.connectExact` (8), `view-worker.js` `connectExact` (3): 30 lines | replaced by a series in every message to and from the downloader, so the net is an addition (theory) |

**What it adds** (theory; the lab's stand-in is no measure of it): on the **wire**, a series named in `request_frame` and
`stream_frames` and on each media stream (the lab: one leading byte, `lab/exact-race/src/main.rs`); in the **server**, one
session over two `FrameStore`s, the planner ranking the exact series' asks above the view's fill (today it ranks asks above
fills inside one series: `docs/WIRE.md` §Media streams), one admission; in the **client**, `downloader.js`'s module state
(989 lines, one series a module) made one state a series, and the cache's two keys in one worker. The URL naming one
series a session (`docs/WIRE.md` §Naming the series) is the design fact that made two sessions; it would change.

### What changes on the wire, in the server, in the client (theory)

One connection has one congestion controller, so the exact frame no longer competes with the fill as a second flow
(O:§1's cause 2) nor starts its own window cold (cause 3). Inside the connection quinn sends "Locally buffered data from
streams with higher priority will be transmitted before data from streams with lower priority" (quinn 0.11 `set_priority`, as quoted in O:§3),
so the fill's bytes still in the server's buffer go after the exact frame, as P with R gets by stopping them. What one
connection cannot move is the fill's bytes already in flight and in the bottleneck's queue (cause 1): the exact frame waits
for them as it does under P with R. So the gain over P with R is bounded by what cause 2 and 3 still cost P with R once its
fill is stopped (theory): small where the stop already empties the link, larger where the second connection's slow start
is the wait. Against the release, C should gain about what P with R gains.

### Over the WebSocket: one ordered stream (theory, read)

The WebSocket carries a session's frames as "one ordered stream" (`docs/WIRE.md` §The WebSocket mapping, the table), each
frame's 64 KiB messages in send order. Both series on one socket would put the exact frame behind every fill byte the server
has already written to it and behind TCP's own retransmissions (head of line): worse than two sockets, where the exact socket
waits only on the shared link. So one connection over QUIC keeps, on the fallback, a socket a series as today (O:§2's
correction); the WebSocket path gains nothing and loses nothing, but carries the two-series code beside it.

### Bytes sent twice at a press (theory)

By design **none**: C stops no stream and re-asks no frame; the fill goes on at the lower rank. P with R sent 4.2-4.6 MB
twice a press on LOSS and DEEP18 (measured, the pause page), the frames of the stopped streams asked again. That is what
C is predicted to save in bytes, beside the press.

## 2 · The trial (O:§5, as written)

* **Arms**, interleaved in a Williams order (`lab/order.mjs`) inside each cell: **REL** the release (two connections, no
  pause); **PR** P with R (`opts={"pause":"stop"}`); **C** the lab's one connection (`lab/exact-race`, ported here from
  `claude/exact-race-run` `6941f78f6`): a relay the page dials once, carrying both series, the exact series' streams at
  quinn priority 1 over the view's 0; the page's session module replaced by `lab/exact-race/one-session.ts`, the exact
  downloader a guest over a `BroadcastChannel`; no pause.
* **BBR on every leg**: both servers at the release's default (`--congestion` default `bbr`, `server/src/transport/tuning.rs`);
  the relay's browser-facing connection with `--congestion bbr` (O:§5: its default at `6941f78f6` was `cubic-restart`);
  the relay's connections to the servers send only FoD messages, server to relay is the servers' BBR on loopback.
* **Forms** on the link relay (`lab/scripts/link_impair.py`), the pause run's: CLEAN 90 Mbit/s, 1 ms, 300 packets; LTE 50,
  19 ms, 3 300 packets, 0.1 % loss; LOSS 20, 20 ms, 200 packets, Gilbert-Elliott mean 1 %; DEEP18 18, 23 ms, 800 ms queue.
  Under C the link carries one UDP flow, under REL and PR two; C's relay sits behind the link, on loopback to the servers.
* **Cells**: nearby **X** (the press 1 s after frame 0 shown, during the window's fill: O:§5's cell) and nearby **XJ** (the
  press, then J1 to the last frame 100 ms later: O:§5's "a jump slower"). The wider preset is left out: O:§5 names the
  window's fill only.
* **Readings**, the pause run's: the press to *✓ Lossless*; J1; the first picture; the refill end; bytes the view server
  wrote twice (`lab/ranked-deep-cause/log.patch`). Added, as the brief asks: **bytes on the link** (the relay's tally of
  server-to-page bytes on every UDP port of the visit), **bytes sent twice** as above (C's relay re-sends nothing: it
  forwards each server stream once, read), and **the servers' CPU** (user + system time of both server processes over
  the visit, from `/proc`; under C also the relay's, reported apart: a product C has no relay).
* **Rounds**: 10 of each cell, form and arm; a visit with an error or a void link relay is dropped and counted.
* **The interval**: each arm's Δ against REL and against PR, round-paired, median and 95 % bootstrap interval over rounds
  (`lab/exact-pauses/summary.py`, `REF=PR` for the second); "beyond" means the interval excludes zero.

### Predictions (O:§5, quoted) and what refutes building (b)

> C's press during the fill at or under A-with-the-winner's on LOSS and DEEP18, since it removes cause 2 for the whole
> transfer; on CLEAN a tie (the excess there is ≤ 170 ms, mostly the decode, the predictions' inputs). Under 1 % random
> loss, BBR's window is not cut per loss (theory), so C's Cubic-era loss should not repeat.

> **What refutes building (b):** C not faster than A-with-the-winner beyond its interval on at least two of LOSS, DEEP18,
> LTE; or C slower beyond its interval on any cell, the lossy one included; or the view's first picture or a jump slower
> under C. Any of these and two downloaders stay, tuned by P, B or R.

*A-with-the-winner* is PR here. Added by this row before the run (theory): bytes sent twice under C 0 on every cell;
bytes on the link under C under PR's by about PR's twice-sent 4.2-4.6 MB on LOSS and DEEP18; the servers' CPU within noise
of REL's (the same frames sent once).

## Fixtures and limits

* `dbts_b1-q8-g8` (50 frames, 2560 × 3328, 10-bit) and its exact series `dbts_b1`, coded by `scripts/demo-series.sh`
  here; one series.
* Headless Chromium (Playwright's), software decode, one 4-vCPU cloud container: browser and servers on CPUs 0-2, the link
  relay on CPU 3 at FIFO priority, C's relay on CPUs 0-2. Times are this container's, between arms interleaved on it.
* **A stand-in**: C adds a loopback hop (the relay terminates the page's QUIC and re-sends each stream) and a
  `BroadcastChannel` hop to the guest downloader (`lab/exact-race/README.md`, "What a product C would be and this is not").
  Its number is the mechanism's, never a reader's wait. No phone, no radio, no lab host.
