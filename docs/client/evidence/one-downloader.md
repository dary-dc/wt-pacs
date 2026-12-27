# One downloader instead of two: why there are two, and what one would cost

Written 2026-12-22 from `claude/release-v0` at `524e57ed0`, at the owner's question "can there be one downloader instead of
two, and what would it cost?". **Options and theory only: nothing built, nothing run.** Labels: **measured** (a row timed it,
named), **read** (code or a document read at `524e57ed0` unless another commit is named), **derived** (computed here from
measured or read inputs, the arithmetic shown), **theory** (argued, untested), **source** (quoted verbatim; the external ones
through [`docs/design/exact-behind-fill.md`](../../design/exact-behind-fill.md) §6 as at `050087d5b`, which fetched them 2026-12-12 and
checked them word for word; not re-fetched here). Words are the [glossary](../../glossary.md)'s.

**What it decides.** Whether to build a client with one downloader for an optimal-quality series and its exact series.
Outcomes: *no* (keep two, tune them: `exact-behind-fill.md`'s P, B, R); *one worker only* (a); *one session* (b);
*the second opened late* (c). Each leads to the trial in §5 or to nothing.

```
today (d)                                         (b) one session
page ─ downloader (view)  ══ session 1 ══╗        page ─ downloader (both series) ══ one session ══ server
     └ downloader (exact) ══ session 2 ══╣                one controller, the exact stream ranked first
            two controllers, one queue ══╝ the bottleneck ══ server(s)
```

## 1 · Why two exist, reason by reason

| reason | holds? | traced to |
| --- | --- | --- |
| **One series a session** | **holds**: the reason the second *session* exists | read: the URL names the series (`docs/WIRE.md` §Naming the series: "a session's URL is `https://host:port/<Study>/<Series>`"); no FoD message names one (§FoD messages, the table); the envelope carries only `display_index`, and "A frame is identified by its index, never by the stream it came on" (§The envelope) |
| **Two server addresses** | **does not hold as a reason**: a consequence of the deploy's `pair` profile | read: `deploy/README.md` serves the exact series "by a second server on 4434 under the `pair` profile"; with `EVERY_SERIES=1` one `--root` server serves every series (`deploy/server-start.sh:22-28`), so both series are one origin, two URL paths, still two sessions |
| **A decoder and a cache each** | **holds for decoders and caches; does not need a second worker** | read: the cache is keyed by the series' URL (`client/viewer/dial-link.js` `cacheOf`), the decoders are nested workers spawned per downloader (`ARCHITECTURE.md` §The client above the transport, the diagram). What makes the second *worker* is `client/transport/downloader.js` holding one series in module state (51 top-level `let`/`const`, lines 9-97: `session`, `records`, `queue`, `cache`, `decoders`). No document gives a reason for the worker beyond reuse: "An optimal-quality series' exact series, on a second downloader linked the same way" (`client/view/view.js`, `connectExact`'s comment) |
| **An exact ask not waiting behind a fill** | **the opposite is measured**: two sessions make the exact ask wait behind the fill | measured, the link ceiling (`claude/link-ceiling` `708615b98`) as quoted by `exact-behind-fill.md` §1: an exact frame asked during the window's fill waits "×2.3-2.8" its floor on LOSS and DEEP18 (2 624 and 2 318 ms against 931 and 1 001), ×1.3-1.45 with no fill. Theory, its §2: one FIFO at the bottleneck (cause 1), two controllers sharing it (cause 2), the exact connection's idle start (cause 3). Inside one downloader an ask already ranks above the fill (`downloader.js:67`, `queue = { ask: [], fill: [] }`), and on one connection the server ranks "Every frame asked by name … above every frame a fill recites" (`docs/WIRE.md` §Media streams) |
| **The exact path chosen deliberately (A over C)** | **holds, its loss half unknown under BBR** | read: `docs/design/api-v0.md` §6, D4, "keep A (two downloaders) for V0", on C's +28 to +61 % under 1 % random loss; that run was under Cubic, and "the lossy cost is not known to stand under BBR" (`exact-behind-fill.md` §3, C's row, M1) |
| **Survival independent** | **no document names it**; a shared bucket already couples them | read: Chromium's dial throttle is one bucket a page, "so the exact series' failures delay the view's dials too" (`ARCHITECTURE.md` §Re-dial and re-issue, quoting `web_transport_throttle_context.cc`) |

So one reason holds as a design fact (the wire names one series a session), one as a decision (D4), and the rest are the
code's shape or the deploy's. Nothing written requires a second **worker**.

## 2 · The options at their best, simplest first

| | (a) one worker, two sessions | (b) one session naming the series | (c) one session until the first exact ask | (d) today |
| --- | --- | --- | --- | --- |
| **what changes** | `downloader.js`'s module state becomes one object a series; one worker holds both | (a), plus a series field on the wire and a server session holding two stores | (d), with the exact series' worker and session started at the first press, not at the pair's check | — |
| **lines and message kinds** (read, estimated) | most of `downloader.js`'s 963 lines touched; `View.connectExact` (9 lines) folds into `link`; every message to and from the downloader gains a series, or a port a series (kinds unchanged) | (a)'s, plus: an FoD field (`request_frame`, `stream_frames`), an envelope field or a per-series stream mark (`common/frame-envelope`, `wire.ts`, the WASM and native clients, the WebSocket mapping), the server's session over two `FrameStore`s and two admissions (`series_tree.rs`), the planner ranking exact asks first | `viewer.js` `connectExact` moved from the pair's check to the press, about 10 lines; the button shown before `exactConnected` | — |
| **workers** | one fewer (the downloader); decoders unchanged | one fewer | one fewer until the first press, then as today | 2 downloaders + their decoders |
| **memory** | one worker's own heap less: **not measured** by any row | the same as (a) | until the press: the exact worker, its session and its decoder, which today starts at the dial (read: `decodersAtStart` occurs nowhere in `client/` at `524e57ed0`). The decoder's share is measured, 4.3 MB on `dbts_a1` (`claude/idle-decoders` `823a5b45f`, a lab setting there, "proposed as the default, not made"); the worker's and the session's are **not measured**. *Corrected 2026-12-22:* this said the decoder was already lazy | — |
| **what the exact ask waits for** | **unchanged**: two connections, causes 1-3 as today (theory) | **one controller**: cause 2 and 3 gone; the exact stream ranked above the fill's buffered bytes (S6), so what the server holds unsent goes after it; the standing queue in the network (cause 1) still drains first (theory). Measured as lab C under Cubic: −39 to −50 % on a first press during a download, clean links; **+28 % / +32 % under 1 % random loss** (`api-v0.md` §6) | **more**: a dial before the ask. Theory: a QUIC handshake and the WebTransport CONNECT, about 2 round trips, each behind the fill's standing queue when pressed during a fill: on DEEP18 (46 ms, 800 ms buffer) 2 × (46 + 27…294) ≈ 0.15-0.68 s with BBR's measured standing queue of 27-294 ms (`exact-behind-fill.md` §2, cause 1), up to 2 × (46 + 800) ≈ 1.7 s with the buffer full; on CLEAN (2 ms) 2 × (2 + 27…40) ≈ 0.06-0.08 s (derived; the forms from the predictions' inputs; the dial's round trips not measured here), plus the worker's start and module load | causes 1-3 |
| **share or fight for the link** | fight: two controllers | share: one controller, the server's ranks decide | fight once the second opens | fight |
| **survival of a drop** | two sessions re-dial, in one worker | one session re-dials | one until the press, then two | two re-dial, one throttle bucket |
| **the cache** | two keys, one worker: unchanged | two keys in one downloader: unchanged | unchanged | one a series |
| **the WebSocket fallback** | unchanged: two sockets | **unchanged**: nothing forces one socket; the WebSocket's URL names the series today (`https://h:p/` dials `wss://h:p/`, `docs/WIRE.md` §The WebSocket mapping), so the fallback keeps a socket a series. Putting both on one socket would be worse: it is "one ordered stream", so the exact frame would wait behind every fill byte written to it (theory). *Corrected 2026-12-22:* this said worse, as if one socket were forced | unchanged | two sockets |
| **server admission** | 2 sessions a page | 1 a page: `--max-sessions-per-address` 16 admits 16 pages behind one address, not 8 (read, WIRE §How many sessions) | 1 a page until the press | 2 a page |
| **rules it meets** | a structural change for no reader-visible gain | structural (the wire, the server, the client); the owner's goal names "no structural change to the modules without a strong reason" (`docs/lines/client.md` §Goal) | none broken | — |

## 3 · Each option, in a paragraph

**(a)** One worker holding two sessions removes a thread and its heap, which no row has measured, and nothing the reader
sees: the two connections and their two controllers stay, so the press waits as it does now. Its cost is the downloader's
largest file restructured. **Not worth building.**

**(b)** The only option that changes what the reader waits for. One connection has one controller (S2: QUIC "begins every
connection in slow start", so two connections start two windows), and inside it the server's priority reaches the exact
stream (S6: "Locally buffered data from streams with higher priority will be transmitted before data from streams with
lower priority"), which it cannot across today's two sessions: they are two connections, and S6's priority reaches only data
"buffered on that connection; nothing else" (`exact-behind-fill.md` §6's note on S6). J, pooling, is closed in Chromium
whatever the certificate: Chrome Platform Status's WebTransport entry, "The API does not use cookies, HTTP authentication or
socket pooling" (`docs/transport/evidence/connection-migration.md` §2, at `524e57ed0`). *Corrected 2026-12-22:* this cited S5,
which is about signalling inside one session, for the first, and for J only `serverCertificateHashes` "cannot be used with
allowPooling" (S3), which binds a hash-pinned certificate, not a trusted one under one origin. It costs the wire, the server and the client together; over the WebSocket it keeps a socket a series, as today.
Its one measurement, under Cubic, lost under random loss; whether it still loses under BBR, the release's controller since
12-11, is the open question (`exact-behind-fill.md` §3, C's row). **Worth a trial only if the two-session levers leave the
press slow** (§4).

**(c)** Saves the reader who never presses an idle worker, its session and, today, its decoder (4.3 MB on `dbts_a1`,
measured on `claude/idle-decoders`), at the price of a dial on the first press, and the dial's packets queue behind the fill
exactly when the press is slowest (theory). The lazy exact decoder's run took the decoder's share at no measurable cost
(+6.5 ms paired median, not beyond noise, one DBT volume, loopback) because a decoder's start is local; a dial's is not. So
the measured part of (c)'s saving is the lazy decoder's to take without a dial, if it is made the default, and what is left to
(c) alone is a worker and a session, not measured, against a dial on the press. **Not worth building** while the press
during a fill is the cost being fought. *Corrected 2026-12-22:* this said the decoder was already lazy.

*Its variant* (added 2026-12-22): open the exact session at the earlier of the view's fill ending and the first press. A
press after the fill then pays no dial, or only what is left of one begun at the fill's end; a reader who leaves during the
fill is spared the worker, the session and the decoder; one who stays and never presses is spared them only for the fill's
length; a press during the fill pays the dial behind the fill's queue exactly as in (c) (theory). **Dropped** on the same
reasoning: its dial falls on the press during the fill, the cost being fought, and its saving shrinks to the fill's length,
whose measured part the lazy decoder takes without a dial.

**(d)** Today: the press's excess behind the fill is the cost of two, and the pause measurement (`claude/exact-pauses-fill`,
running) measures P, B and R, which shrink causes 1 and 2 without changing the count.

## 4 · How it builds on the pause measurement and the lazy exact decoder

The lazy exact decoder (`claude/idle-decoders` `823a5b45f`) would take the part of what (c) offers that is cheap, the idle
decoder, if made the default, and leave the worker and the session; it is a lab setting there, not the product's (*corrected
2026-12-22:* this said it already took it). The pause measurement attacks the
wait that (b) would attack, keeping two sessions. Its predictions, written by a session that runs none of it (`claude/work-ledger`
at `ecc286040`), give P alone a small gain once the fill's buffered bytes reach the frame's size ("zero once D ≥ F", theory
there) and leave R and B to take the rest. Option (b) takes the same part by ranking instead of by pausing, and also removes the
share (cause 2) for the frame's whole transfer, which P, B and R remove only while the fill is stopped (theory). So the order is:
the pause measurement's verdict first; (b) is tried only against its winner.

## 5 · Verdict, the smallest trial, and what refutes it

**Verdict (theory, provisional on the pause measurement):** one downloader is not worth building for its own sake: (a) costs code
and gives the reader nothing; (c) and its variant spare a reader who never presses an idle worker, session and decoder, at a
dial on the press during the fill, and the decoder, the only measured part, is the lazy decoder's to take without one. One
*session*, (b), is the only one with a gain in the press's wait, and its cost is structural. *Restated 2026-12-22* after the
correction to (c): the verdict stands, its reason for (c) now the dial, not "nothing".

**The smallest trial.** No product build: the lab's C exists (`claude/exact-race-run` `6941f78f6`, `lab/exact-race/`: a relay
that carries both series on one connection, the exact streams at a quinn priority above the view's). Re-run its `C` arm
against A and against A with the pause measurement's adopted arm, under BBR, interleaved, on the relay's LOSS, DEEP18, LTE and CLEAN
forms, press during the window's fill; readings as `exact-behind-fill.md` §5. Two things the run needs that the branch
does not give (read, added 2026-12-22): C is on neither `claude/release-v0` nor `claude/exact-pauses-fill` (`f4faf35c4`), so
`lab/exact-race/` is ported onto the pause measurement's tree to run beside its adopted arm; and the relay's own connection to
the browser takes the server's `TransportTuning`, whose default at `6941f78f6` is `cubic-restart`, so the relay runs with
`--congestion bbr` beside the servers' or C is timed under another controller. It is a stand-in: the relay adds a loopback hop and
the exact downloader is a guest over a `BroadcastChannel` (its README, "What a product C would be and this is not"), so its
number is the mechanism's, never the reader's wait.

**Predictions (theory).** C's press during the fill at or under A-with-the-winner's on LOSS and DEEP18, since it removes cause 2
for the whole transfer; on CLEAN a tie (the excess there is ≤ 170 ms, mostly the decode, the predictions' inputs). Under 1 %
random loss, BBR's window is not cut per loss (theory), so C's Cubic-era loss should not repeat.

**What refutes building (b):** C not faster than A-with-the-winner beyond its interval on at least two of LOSS, DEEP18, LTE; or
C slower beyond its interval on any cell, the lossy one included; or the view's first picture or a jump slower under C. Any of
these and two downloaders stay, tuned by P, B or R.

**For the owner, in plain words.** There are two downloaders because the wire names one series per connection, so the exact
series needs its own connection, and the code put each connection in its own worker. Merging the workers alone saves a thread
and changes nothing you see. Opening the exact connection only when Lossless is first pressed saves an idle connection, its worker and its decoder
(the decoder can be made lazy on its own, without the rest) but adds a connection setup to that press, which is slowest exactly while the view is still downloading. The only version that could
make Lossless faster is one connection carrying both series, with the exact frame first in line: it stops the two downloads
fighting each other for the link. That is a change to the wire, the server and the client, it lost on lossy links when last
measured under the old congestion controller, and the fix being measured now (pausing the view's download) may make it
unnecessary. So: nothing to build now; after the pause measurement, one lab re-run of the existing one-connection prototype
under the current controller decides whether it is worth the change. It serves the value statement by aiming at the lossless
picture's wait on a busy link, and only if a measurement shows a gain there.

**Fixtures and limits.** None run. Every number is quoted from a named run: the link ceiling (`claude/link-ceiling` `708615b98`; relay forms, one cloud host,
headless Chromium), the one-connection race (`claude/exact-race-run` `6941f78f6`; `dbts_b1`, Cubic, relay, one host), the lazy
exact decoder (`claude/idle-decoders` `823a5b45f`; `dbts_a1`, loopback, SwiftShader); none on a
phone or a radio. The dial's round trips in (c) and a worker's memory in (a) are theory, not measured.

## Sources

Through [`docs/design/exact-behind-fill.md`](../../design/exact-behind-fill.md) §6 (as at `050087d5b`), each quoted there word for word:
S2, RFC 9002 §7.2; S3, W3C WebTransport Editor's Draft of 4 December 2026, `serverCertificateHashes`; S5,
draft-ietf-webtrans-http3, as quoted there from an earlier page (not re-fetched); S6, quinn 0.11.11 `src/send_stream.rs`, `set_priority`.
Chrome Platform Status's WebTransport entry, through `docs/transport/evidence/connection-migration.md` §2 at `524e57ed0`
(added 2026-12-22, not re-fetched here).
