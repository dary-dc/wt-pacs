# When should the viewer carry its session over the WebSocket?

A design page: options and one recommendation, nothing built. Written 2026-12-22 from `claude/release-v0` `aa8e4958e`
by reading the code, and from results already measured here; nothing was run for it. The owner chooses.
Labels: **measured**, **derived** (from code or from measured counts), **theory**, **source** (quoted verbatim).

## Why now

Three findings meet:

* **Safari on macOS 15 stops every WebTransport session after 7 frames**, whatever their size; the WebSocket delivers
  all 40 frames exact (**measured**, Safari 27.2 on GitHub's `macos-15` runner, loopback, 3 + 3 rounds a frame size;
  `claude/safari-session:docs/transport/evidence/safari-session.md`, PR 607). On `macos-26` one session in three
  stopped after 23 MiB (**measured**, one stall).
* **A network that swallows UDP** leaves a QUIC dial pending for Chromium's handshake timeout, **4 004 ms**
  (**measured**, headless Chromium, `lab/scripts/udp_reject_time.mjs`, [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md)
  §The TCP fallback). By report 3–5 % of networks impair UDP (**source**, 2016; [`../design.md`](../design.md) T6).
* **The race of both transports** (`client/transport/ts/race-session.ts`) is built and reached by no page: 40 product
  lines and 136 of contract checks (`claude/work-ledger:docs/queue/COMPLEXITY-SUMMARY/page.md` item 8).

The server side is not in question: the deployed server runs with `--websocket` (`deploy/compose.yml`), and the
published deploy fronts it on 443 with `ws_url` ([`../../../deploy/README.md`](../../../deploy/README.md) §The WebSocket on 443).

## What the product does today (read from the code)

The page loads one client: `?client=`, else the transport file's `client`, else `"ts"`, the WebTransport client
(`client/viewer/head.js`; [`../../CLIENTS.md`](../../CLIENTS.md) §Choosing the client). Nothing switches it after load.

| case | what the reader sees today | label |
| --- | --- | --- |
| a good network, Chromium or Firefox | WebTransport, nothing changes | — |
| a network that swallows UDP | 4 s of blank viewer, then the page fails: Chromium rejects `ready` at 4 s, before the downloader's 5 s `dialMs`, so the error is not a `DialTimeoutError` and `firstDial` throws it at once (`client/transport/downloader.js`, `firstDial`) | 4 s **measured**; the failure **derived** from code |
| a browser without WebTransport | the page fails at once: `new WebTransport` throws, not a deadline, so no retry | **derived** from code |
| Safari 27.2 on macOS 15 | 7 frames, then silence; the stall watch re-dials after 3 s, and its wait doubles at every firing and is reset only at the downloader's start, so a fill waits 3, 6, 12, 24 … s, one stall per 7 frames: about 381 s of waiting for 50 frames, and a 200-frame series never fills. An asked frame's own 15 s timeout bounds a jump's wait to about 15 s a stall | 7 frames **measured**; the waits **derived** from `downloader.js` (`watch`, `quietMs`) |
| Safari 27.2 on macOS 26 | mostly whole; once in three a session stalled at 23 MiB, then 3 s and a re-dial | one stall **measured** |
| Safari on iOS | not run: WebKit bug 319818 reports a stall after 16 MB; `recycleAtBytes` is off by default | **source** (the bug), not reproduced |

## What the WebSocket costs a reader

* **Independent streams.** One TCP stream carries every frame, so a lost packet holds every frame behind it
  ([`../../adr/stream-shape.md`](../../adr/stream-shape.md)). Measured against WebTransport, 11 rounds a profile: at
  90 Mbit/s, 2 ms the fill and scroll tie, the first picture not conclusive; at 20 Mbit/s, 40 ms, 1 % loss the first
  picture ties, the fill not conclusive (**measured**, [`../../design/wire.md`](../../design/wire.md) §1; [`../design.md`](../design.md) T6).
  No phone link measured.
* **A round trip more to open** (**theory**): TCP + TLS + upgrade is three round trips against QUIC's 2.1
  ([`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §What was built); the opening ask on the upgrade's URL takes one
  back (−1.03 to −1.09 round trips to the first frame, **measured**, same section).
* **No pinned certificate**: a WebSocket needs a certificate the browser trusts. The deploy has one; the dev host's
  hash-pinned certificate refuses it ([`../../CLIENTS.md`](../../CLIENTS.md) §Choosing the client).
* What QUIC's session survival was measured for (handover, idle radio) was measured for QUIC only
  ([`../design.md`](../design.md) T8).

## The options, simplest first

### A. A fixed rule by browser

The page picks `ws` when `typeof WebTransport !== "function"`, or the user agent is Safari's.

* **Waits.** No-WebTransport browsers and Safari: no wait, no stall. A network that swallows UDP: unchanged, 4 s then
  failure, for every other browser.
* **Sent to the WebSocket for no reason.** Every Safari that would have worked: macOS 26 (2 of 3 rounds whole), and
  whichever later macOS fixes the stall. **The user agent cannot tell macOS 15 from 26**: both runners reported the same
  string, `Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/27.2
  Safari/605.1.15`, in all 24 rows (**measured**, `claude/safari-session:lab/safari-session/rows/`). So a rule by
  browser is all of Safari or none of it, and must stay true by hand as Safari changes.
* **Code.** About +4 lines in `client/viewer/head.js` and a page-check case; the race (40 + 136 lines) removed.

### B. The WebSocket after a failed dial, remembered for the host

The downloader dials WebTransport as today. When that dial fails or misses its deadline, and the series was not
refused, it dials the WebSocket; when that succeeds it is kept, and the host is remembered (`localStorage`, one key a
transport host, a day) so later opens dial the WebSocket first. Both failing is a server down: nothing is remembered.

* **Waits.** A network that swallows UDP: the first open of the day 4 s + the WebSocket's three round trips, then none.
  A browser without WebTransport: no wait (its dial throws at once). macOS 15 Safari: unchanged (its dial succeeds).
* **Sent for no reason.** A reader whose QUIC dial failed once for a reason that passed (a server restarting, a
  moment's loss of the network while TCP came back first) stays on the WebSocket for the day; a reader who leaves a
  UDP-blocking network for one that passes it, likewise (**theory**; no rate known). A day is a choice, not a measure.
* **Code.** About +20 lines in `downloader.js` (`openSession`: the second module imported on demand, the key read
  and written), two contract clauses (a failed dial then the WebSocket; a remembered host dials the WebSocket first);
  the race removed.
* **Variant, a head start** in place of the 4 s: dial the WebSocket when QUIC is not ready after *D* ms and keep
  whichever is first, the shape of RFC 8305 (**source**: "A simple implementation can have a fixed delay for how long
  to wait before starting the next connection attempt. This delay is referred to as the "Connection Attempt Delay".
  One recommended value for a default delay is 250 milliseconds." RFC 8305 §5, read 2026-12-22). It saves up to 4 s
  once a day a host, at the price of a second connection for every reader whose handshake takes longer than *D*:
  at *D* = 1 s, QUIC's 2.1 round trips miss it above about 475 ms of round trip (**theory**). It would reuse
  `race-session.ts` with a delay. Not recommended until a field rate says the 4 s once a day matters.

### C. The WebSocket after a stalled session

On top of B: when the stall watch proves a WebTransport session silent with frames owed (`lost(true)` in
`downloader.js`), the re-dial goes over the WebSocket for the rest of the page. Not remembered for the host.

* **Waits.** macOS 15 Safari: 7 frames, one 3 s stall, then the WebSocket for the rest of the page: the 50-frame fill
  above waits 3 s, not about 381 s (**derived**). Any network that passes the handshake but starves UDP afterwards:
  one 3 s stall.
* **Sent for no reason.** A reader whose QUIC session went silent for 3 s for a passing reason (a handover, a screen
  lock, an outage) finishes that page on the WebSocket, without QUIC's measured survival (**theory**; how often is
  not known). Not remembering limits it to the page.
* **Code.** About +10 lines in `downloader.js` (one flag the stall sets, read by `openSession`), one contract clause
  (a stalled session re-dials over the WebSocket).

### D. The race

Every open dials both and keeps the first ready (`race-session.ts`, built).

* **Waits.** A network that swallows UDP and a browser without WebTransport: no wait. macOS 15 Safari: unchanged,
  when QUIC wins.
* **Sent for no reason.** On loopback the WebSocket won 57–58 of 60 dials (**measured**, headless Chromium,
  [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §What was built); on a link QUIC should win by about one round trip
  (**theory**, not measured), so on short links many readers would lose QUIC's streams for nothing. Every open and
  every re-dial costs the server a second handshake.
* **Code.** About +5 lines to make it the page's client; the 40 and 136 lines stay.

## Recommendation

**B, then C; remove the race.** B is the only option that turns the two failures readers meet today — a network that
swallows UDP, a browser without WebTransport — into a working viewer, and it sends to the WebSocket only readers whose
QUIC dial has just failed. C is the only option that keeps macOS 15 Safari usable without a rule by user agent, which
cannot tell macOS 15 from 26 (measured). Together about +30 product lines against −40 (the race) and −136 of its
checks. A is rejected because the user agent cannot carry the distinction it needs; D because on short links it
gives away QUIC for nothing (measured on loopback), to save a wait that B's memory already limits to once a day.

**What would change it.** A field rate of failed QUIC dials, from the server's or the page's own counts, decides
whether B's head start pays; a rate of C's switches among readers not on macOS 15 decides whether C sends too many to
the WebSocket; Apple fixing the stall would make C rarely fire, not wrong. The WebSocket on a phone's real link
(T6's *decides it*) is still owed, and would say what B and C cost the readers they move.

## Scope

Reading of `claude/release-v0` `aa8e4958e`; measurements quoted from their pages with their fixtures: Safari on two
GitHub-hosted macOS runners, loopback, one Safari version (27.2); the UDP timeout in headless Chromium; the transport
comparison on the relay's shaped profiles, 11 rounds each. Nothing on a phone, an iPhone or a real network. Line
counts are estimates (**theory**) until built.

## In plain words

Our viewer talks to the server over WebTransport, which rides UDP. When that cannot work, there is a slower backup
over an ordinary WebSocket (TCP), and the server already offers it — but the viewer never uses it on its own. Today that
means: on a network that blocks UDP the viewer stays blank 4 seconds and then gives up; on a browser without
WebTransport it gives up at once; and on Safari on macOS 15 it gets 7 pictures, then waits longer and longer between
each next 7 (3, 6, 12, 24 seconds…), so a big study never finishes. The recommendation is two small rules. First: if
the WebTransport connection cannot be opened, open the WebSocket instead, and remember that for that server for a day
so the 4-second wait happens at most once a day. Second: if an open WebTransport connection goes silent while pictures
are owed, reconnect over the WebSocket for the rest of that page; that turns Safari's endless stalls into one 3-second
pause. We cannot instead pick by browser, because Safari on macOS 15 and on macOS 26 announce themselves identically
(seen in the test logs). Racing both connections every time, the code already written for this, would be removed: on
a short link the WebSocket wins the race and readers lose WebTransport's advantage (separate lanes per picture) for
no reason. The cost of the backup is that one slow picture holds up the ones behind it; on the links we measured the
fill tied. Nothing has been built; the choice is yours.
