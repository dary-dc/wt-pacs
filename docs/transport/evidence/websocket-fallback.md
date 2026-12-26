# When should the viewer carry its session over the WebSocket?

Written 2026-12-22 from `claude/release-v0` `aa8e4958e` by reading the code, and from results already measured here;
nothing was run for it. Reviewed blind 2026-12-22, no blocker; its minor findings are corrected in place below.
**Decided 2026-12-22, the owner: B, then C, the race removed; built (§Built).**
Labels: **measured**, **derived** (from code or from measured counts), **theory**, **source** (quoted verbatim).

## Why now

Three findings meet:

* **Safari on macOS 15 stops every WebTransport session after 7 frames**, whatever their size; the WebSocket delivers
  all 40 frames exact (**measured**, Safari 27.2 on GitHub's `macos-15` runner, loopback, 3 + 3 rounds a frame size;
  `claude/safari-session:docs/transport/evidence/safari-session.md`, PR 607). On `macos-26` one WebTransport session
  in six stopped, after 23 MiB (**measured**, one stall; *corrected 2026-12-22, was "one in three", which held for the
  1 MiB rows only*).
* **A network that swallows UDP** leaves a QUIC dial pending for Chromium's handshake timeout, **4 004 ms**
  (**measured**, headless Chromium, `lab/scripts/udp_reject_time.mjs`, [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md)
  §The TCP fallback). By report 3–5 % of networks impair UDP (**source**, 2016; [`../design.md`](../design.md) T6).
* **The race of both transports** (`client/transport/ts/race-session.ts`, removed by PR 650) is built and reached by no page: 40 product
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
| Safari 27.2 on macOS 26 | mostly whole; one session in six stalled at 23 MiB, then 3 s and a re-dial | one stall **measured** |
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
* **Throughput:** the two tie below about 500–600 Mbit/s, and QUIC is up to 45.2 % slower at 1 Gbit/s on desktops
  (**source**, Zhang et al. 2024, [`../../design/wire.md`](../../design/wire.md) §1's table): there the WebSocket gives up nothing.
* What QUIC's session survival was measured for (handover, idle radio) was measured for QUIC only
  ([`../design.md`](../design.md) T8).

## The options, simplest first

### A. A fixed rule by browser

The page picks `ws` when `typeof WebTransport !== "function"`, or the user agent is Safari's.

* **Waits.** No-WebTransport browsers and Safari: no wait, no stall. A network that swallows UDP: unchanged, 4 s then
  failure, for every other browser.
* **Sent to the WebSocket for no reason.** Every Safari that would have worked: macOS 26 (5 of 6 sessions whole), and
  whichever later macOS fixes the stall. **The user agent cannot tell macOS 15 from 26**: both runners reported the same
  string, `Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/27.2
  Safari/605.1.15`, in all 24 rows (**measured**, `claude/safari-session:lab/safari-session/rows/`). So a rule by
  browser is all of Safari or none of it, and must stay true by hand as Safari changes.
* **Code.** About +4 lines in `client/viewer/head.js` and a page-check case; the race (40 + 136 lines) removed.

### B. The WebSocket after a failed dial, remembered for the host

The downloader dials WebTransport as today. When that dial fails or misses its deadline, and the series was not
refused, it dials the WebSocket; when that succeeds it is kept, and the host is remembered (one entry a transport host, a day)
so later opens dial the WebSocket first. *Corrected 2026-12-22, was `localStorage`:* the downloader is a worker, which
has none; the memory is IndexedDB in the worker. Both failing is a server down: nothing is remembered.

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
  at *D* = 1 s, QUIC's 2.1 round trips miss it above about 475 ms of round trip (**theory**). It would rebuild
  `race-session.ts`, which B removes, from history, with a delay (*corrected 2026-12-22, was "would reuse"*). Not recommended until a field rate says the 4 s once a day matters.

### C. The WebSocket after a stalled session

On top of B: when the stall watch proves a WebTransport session silent with frames owed (`lost(true)` in
`downloader.js`), the re-dial goes over the WebSocket for the rest of the page. Not remembered for the host.

* **Waits.** macOS 15 Safari: 7 frames, one 3 s stall, then the WebSocket for the rest of the page: the 50-frame fill
  above waits 3 s, not about 381 s (**derived**). Any network that passes the handshake but starves UDP afterwards:
  one 3 s stall.
* **Sent for no reason.** A reader whose QUIC session went silent for 3 s for a passing reason (a handover, a screen
  lock, an outage) finishes that page on the WebSocket, without QUIC's measured survival (**theory**; how often is
  not known). Not remembering limits it to the page. A network switch the browser names (a new connection type, or
  `offline`) no longer moves it (2026-12-23, §Built).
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
gives away QUIC for nothing (**theory** on a link; the WebSocket won on loopback, **measured**; *corrected 2026-12-22,
was "measured on loopback"*), pays a second handshake on every dial, and its outcome cannot be predicted, to save a wait
that B's memory already limits to once a day.

**What would change it.** A field rate of failed QUIC dials, from the server's or the page's own counts, decides
whether B's head start pays; a rate of C's switches among readers not on macOS 15 decides whether C sends too many to
the WebSocket; Apple fixing the stall would make C rarely fire, not wrong. The WebSocket on a phone's real link
(T6's *decides it*) is still owed, and would say what B and C cost the readers they move.

## Built

2026-12-22, on `claude/websocket-fallback-build` from `claude/release-v0` `524e57ed0`, by the owner's choice of B then C.
B and C are separate commits, so C reverts alone.

**The rules as built** (`client/transport/downloader.js`, `dialEither` and `lost`; [`../../CLIENTS.md`](../../CLIENTS.md) §The fallback):

* The viewer hands the downloader the WebSocket's module as `fallback` for the `ts` client; WASM and `?client=ws` have none.
* A failed dial is one that never reached the server: `ready` rejected or past its deadline, or no `WebTransport`
  (`session.ts` marks the error `unreached`). A series refused behind `ready` is not one, and moves nothing.
* After a failed dial the WebSocket is dialled at once. If it opens, the page stays on it. Only the page's **first** dial
  is remembered for the host (its name, not its port), a day, in IndexedDB, read at the downloader's start so the dial
  waits on nothing; a re-dial's fallback (an outage, a network change) is not remembered.
* Both failing: WebTransport's error stands, nothing is remembered.
* A remembered host dials the WebSocket first; if that fails, WebTransport, and on success the host is forgotten.
* Beside a first dial's WebSocket session (a fallback or a remembered host), one WebTransport dial is made and closed at
  once; if it reaches the server, the host is forgotten (§A network down as the page opens, below).
* A session proved silent (the stall watch, an ask's 15 s timeout) re-dials over the WebSocket for the rest of the page,
  unremembered; a lab network-change re-dial and a closed session do not move it. *Corrected 2026-12-23:* nor does
  silence after a network switch since the session opened (a new `navigator.connection.type`, or `offline`): on an
  Android emulator Wi-Fi's loss moved the page
  ([`../../client/evidence/release-on-an-android-emulator.md`](../../client/evidence/release-on-an-android-emulator.md) §Rerun).
  *Corrected again 2026-12-23:* the switch is counted from the moment the session before is dropped, so one that comes
  while the next session is dialled (the page's first dial, a re-dial) counts too; counted from the session's opening it
  was erased and that session's silence moved the page (*measured* on `downloader.test.mjs`'s fakes only: quic,tcp before,
  quic,quic,tcp after, for a `change` and an `offline` during the dial; quic,quic,quic,tcp for a second switch during the
  re-dial). A recycle (off by default) and a dial after a closure now carry a switch seen before them into the session
  they open: one extra stall wait before a move, at most (*derived*).
  *Corrected 2026-12-25 (its scope):* a switch is seen only where the browser names a connection type. Safari has none:
  WebKit lists the Network Information API among "features we have decided to not yet implement due to fingerprinting,
  security, and other concerns" (https://webkit.org/tracking-prevention/, fetched 2026-12-25). There only `offline`
  counts, so a handover that never goes offline (Wi-Fi to cellular on an iPhone) leaves its silence proof of a stall and
  the page on the WebSocket for the rest of the page (*derived* from `networkChanged` and `lost` in
  `client/transport/downloader.js`; not run on WebKit).
* The downloader tells its consumer the carrier at each dial; the lab's result carries it (`overWebSocket`).

**Lines.** Product: +74 −48 (the downloader +58 −3, `session.ts` +8 −2, the consumer +4 −1, the viewer +4 −2; the race
−40). Checks: the contract +24 −158 (one clause added, the race's five removed), the downloader's tests +105 −1, the
viewer's check +222.

**Tests, failed first and mutated.** Seven downloader tests (an unreached dial goes to the WebSocket and is remembered;
a refusal does not; both down remembers nothing; a host remembered an hour ago dials the WebSocket first, two days ago
WebTransport; a remembered WebSocket that fails comes back to WebTransport and is forgotten; a closed session's re-dial
fallback is not remembered and does not move the page by itself; a silent session re-dials over the WebSocket, unremembered)
fail 8 checks against `524e57ed0`'s downloader; each of eight mutants (the `unreached` test dropped, the memory not
written, written on every fallback, not read, never expiring, the WebSocket's error thrown as is, C's line removed, C
moved by any loss) fails one. The contract clause (`clauses.ts`, *only an unreached dial is marked*) fails with the mark
removed and with a refusal marked.

**On the product's viewer** (`client/viewer/fallback-check.mjs`, **measured**). Fixtures: headless Chromium 159.0.8154.112
(Playwright 1.63), loopback, the release `series-server` with `--websocket`; WebTransport through a UDP relay and the
WebSocket through a TCP relay, both in the check's Node process, adding no delay; a 40-frame series of one 38 KB 16-bit
grey HTJ2K frame with digests; one run each case, nothing interleaved, times from one container: a time here is
a behaviour's, never a reader's on a link. Rows: [`lab/websocket-fallback/rows/`](../../../lab/websocket-fallback/rows/).

| case | `524e57ed0` (before) | built |
| --- | --- | --- |
| a healthy network | WebTransport, 40/40 exact | WebTransport, 40/40 exact, first picture 141 ms |
| UDP swallowed, first open | fails: "Opening handshake failed" | WebSocket, 40/40 exact, first picture 4 148 ms (Chromium's handshake timeout) |
| … the reopen | fails the same | WebSocket first, 40/40, 137 ms |
| … once UDP passes again | WebTransport | still the WebSocket, 136 ms: the day's memory |
| a session silent past 400 KB | no result in 120 s | the page finishes over the WebSocket, 1 re-dial; the next page WebTransport |
| both down | fails | fails; the next page, both up, WebTransport |
| both down 5 s mid-fill (an outage) | fills after it, WebTransport | fills after it, 1 re-dial; the next page WebTransport |
| no `WebTransport` in the worker | fails: "WebTransport is not defined" | WebSocket at once, 40/40, 191 ms |

In the outage the page ended on WebTransport: its WebSocket re-dial failed while both relays were down, and the
WebTransport dial after it answered once they came back. *Corrected 2026-12-22:* that relay *refused* TCP while down,
which is a server down, not a network down, so this row shows no network change kept on WebTransport. With TCP held
unanswered instead, the same outage ends on the WebSocket (below). Either way nothing is remembered.

**What the stand-ins lack.** The silent session is a relay that stops passing UDP, not Safari: no Safari, no macOS 15
ran here, so C's effect on the 7-frame stall is **derived**, not measured. The outage is not a network change: no new
address, no `change` event, no radio. No phone, no real link, no field rate: who is moved for no reason, and how often,
is still the **theory** of §B and §C. "No `WebTransport`" is the global deleted in the worker, not a browser without it.

**Who is moved for no reason, and how they come back.** A reader whose first dial of the day failed for a passing
reason while the WebSocket answered: that page on the WebSocket, back on the next once the probe reaches the server
(before 2026-12-22's fix: a day, measured below). A
reader whose session went silent 3 s for a passing reason: the rest of that page, back on the next. A re-dial's fallback
(an outage, a network change) is the page's only. A refused series and a server down move no one.

### A network down as the page opens (fix, 2026-12-22)

The review of #650 (**measured**, its rows at `3c3a66c82`) found that a network down for 3 s or more as a page opened
remembered the host for a day: 20 of 20 rows with *D* from 3 000 to 8 000 ms, the next page on the WebSocket. Its
relay held TCP unanswered while down (a dropped SYN's stand-in), where the check above refused it.

**The fix** (`claude/websocket-fallback-build` `4e6d4fb90`, the review's option A in the order that loses nothing): the
host is remembered at the fallback as before, and a WebTransport dial beside the WebSocket session forgets it if it
reaches the server; the same dial on a page opened over the WebSocket from memory is the way back sooner than a day. A
first form that remembered only after the probe was also unreached (`587a29812`) lost the memory on a page closed
within the probe's wait, Chromium's ~4 s handshake timeout behind a UDP block: in this check IndexedDB was empty when
the first page's fill ended and written 4 to 6 s later only while the page stayed open, and in two runs the page opened
once UDP passed dialled WebTransport, no host having been remembered. Product +14 −4 (the downloader); its tests +35 −9; the viewer's check +25 −10.

**Tests, failed first and mutated.** Against `3c3a66c82`'s downloader the changed tests fail 5 checks (an unreached
dial's probe; a blip at open forgotten and the probe's session closed; a remembered host's unreached probe keeping the
memory; a probe that reaches forgetting). Eight mutants each fail one or more: the probe not run, run on every dial,
never forgetting, forgetting on a failed probe, its session left open, the fallback's memory removed, the idle guard on
C dropped (the review's m1: now asserted in the idle network-change test), the way back on a failed WebSocket removed.

**On the product's viewer** (**measured**, same fixtures as above but TCP held while down; one run each, a behaviour,
never a reader's time). `fallback-check.mjs` 18 of 18 ([rows](../../../lab/websocket-fallback/rows/2026-12-22-fix-be09e0471.txt)):

| case | built (`3c3a66c82`) | fixed |
| --- | --- | --- |
| UDP swallowed, first open; reopen | WebSocket 4 148 ms; WebSocket first, 137 ms | WebSocket 4 211 ms; WebSocket first, 198 ms |
| … once UDP passes again | the WebSocket, the day's memory | that page the WebSocket, its probe forgets; the next WebTransport |
| both down 1 s / 3 s / 5 s as the page opens | not run | WebTransport / WebSocket / WebSocket; each next page WebTransport |
| both down 5 s mid-fill (TCP held) | not run (TCP refused: WebTransport) | WebSocket, 1 re-dial; the next page WebTransport |

The review's `blip-check.mjs`, run unchanged (both paths down 0 to 8 000 ms from navigation, two rounds in ascending
order, not interleaved): the next page on WebTransport in **20 of 20** rows, the page itself on the WebSocket for
*D* ≥ 3 000 ms as before ([rows](../../../lab/websocket-fallback/rows/2026-12-22-blip-at-open-94b5a705d.txt)). Fixture
limits: loopback, headless Chromium, a held connection accepts at once where a real dropped SYN is resent at about 1,
3, 7 s (**theory**); no `change` event, no new address, no phone. The check waits 6 s after the reopen before UDP
passes, so the reopen's probe cannot forget the host a page early; on a real link that earlier forgetting is the
intended behaviour.

**What is left (theory).** A page closed within the probe's own wait after a blip (the network back, the probe not yet
answered: one round trip on a healthy link) keeps the day's memory; the probe adds one WebTransport handshake to the
server per first dial over the WebSocket.

### Where the browser names no network (2026-12-25)

**Decides** what counts as a network switch where `navigator.connection` does not exist, so that a switch's silence does
not move the page to the WebSocket. WebKit lists the Network Information API among "features we have decided to not yet
implement" (webkit.org/tracking-prevention, *source*, fetched 2026-12-25 by the review that found it); MDN's
browser-compat-data has it `"version_added": false` for Safari and Safari on iOS
([`apple-network-change.md`](apple-network-change.md) §3, *source*). On `claude/release-v0` `f238db911` only `offline`
counted there: an `online`, or a page back from away (the consumer's `check`: `visibilitychange` to visible, `pageshow`,
`freeze`, `resume`), left the next silence proving a stalled WebTransport (*read*, `networkChanged`, `command`).

**The options, simplest first** (each *theory* unless marked):

* **(a) Nothing changes**, the move stated as the iPhone's cost. Ruled out only if the WebSocket costs a phone's link;
  that is T6, still owed (not measured). Kept for the case no event marks (below).
* **(b) `online` and a return from away count as a switch.** Ruled out if a stall on Safari follows such an event. On
  macOS 15 the stall comes at a session's seventh frame whatever happened before ([`safari-session.md`](safari-session.md)
  §Rerun, *measured*), so a return before it costs that page one more stall wait before the move, and none once the page
  is on the WebSocket, since a switch only keeps WebTransport for the next session (*derived*). Not ruled out.
* **(c) B's probe beside a session C moved, the page back on WebTransport when it reaches.** On macOS 15 the probe
  reaches (the dial succeeds; the stall comes after seven frames), so the page would come back and stall again on every
  probe, which undoes C on the one browser C is for, beside the added dial on Chromium's handshake budget (*derived*).
  Ruled out.

**Chosen: (b)**, in the shape the code already had: `offline`, `online` and the page's return each record a possible
switch (`mayHaveMoved` in `downloader.js`); no flag, no per-browser branch. It counts a return on every browser: on
Chromium that excuses one silence on a network that starves UDP after its handshake, one stall wait before the move
(*derived*). What it leaves (*theory*): a handover while the page is shown and Safari fires nothing. There, on macOS,
Safari ends the session at the page's next send into the lost address (§2 of `apple-network-change.md`, *measured*,
loopback), a closure that moves nothing; only a fill in which the page sends nothing goes silent and moves. Whether an
iPhone fires `online`, `offline` or neither at a handover, and whether its session then closes or goes silent, is a
device reading this cannot replace.

**Tests, failed first and mutated.** `downloader.test.mjs` *a switch without a type*: with no `navigator.connection`,
an `online` or a `check` during a session keeps the silence on WebTransport for one more session, then the WebSocket
(quic,quic,tcp); with no event the silence moves at once (quic,tcp). Against `f238db911`'s downloader it fails 2
checks (`online`, `check`: quic,tcp). Four mutants each fail: `online` not recorded; `check` only watching;
`mayHaveMoved` not recording (with `offline`'s three cases); every silence without a type kept on WebTransport.

**Under WebKit, protocol** (pushed before the first counted run; a behaviour, no time quoted). `lab/fallback-switch-without-type/`,
on GitHub's `macos-15` and `macos-26` runners, Safari by `safaridriver`, loopback, the release `series-server` with
`--websocket`; a 40-frame series of one 38 KB 16-bit grey HTJ2K frame with digests. WebTransport through a UDP relay
that serves each client port (each session) 400 000 bytes and then nothing; the WebSocket through a counting TCP
relay. Arms, 3 rounds each, order shuffled with seed 25: `quiet` (no event); `return` (the window minimized and
maximized once the first session has 76 000 bytes, before its silence is proved; where Safari shows no `hidden` then
`visible`, the event is dispatched and the row says so); `return-release` (the same on `f238db911`'s downloader).
Each row also reads `typeof navigator.connection` in the page and in a worker.

| arm | predicted | refuted by |
| --- | --- | --- |
| all | `navigator.connection` undefined in page and worker; 40/40 exact | a defined connection, or a frame missing or not exact |
| `quiet` | 1 WebTransport session, then the WebSocket | 2 or more sessions |
| `return` | 2 WebTransport sessions, then the WebSocket | 1 session |
| `return-release` | 1 WebTransport session, then the WebSocket | 2 sessions |

On `macos-15` Safari's own stall at the seventh frame (about 266 KB) may be the silence before the relay's; either is a
silence, the prediction is the same. What the stand-ins lack: no handover, no new address, no iPhone; a minimized
window is a return from away, not a locked phone.

**Run 1 void** (`51844848687` at `47e1186a0`, 2026-12-25): the harness read `navigator.connection` from a worker before
the return, and that script hung to WebDriver's timeout, so every `return` round's return came after Safari's own
silence had already moved the page (the minimize after the session's last byte: about 280 KB on macos-15, Safari's
own stall; 400 KB on macos-26, the relay's). Both images, 9 of 9 rounds each: 1 session, then the WebSocket, 40/40 exact. No arm is counted from it ([rows](../../../lab/fallback-switch-without-type/rows/)). The
fix, before run 2: the network is read after the round, with a 2 s bound; arms, order and predictions unchanged.

**Run 2, results** (*measured*, behaviour only; `51846967823` at `ee9333834`, 2026-12-25; Safari 27.2 on macOS 15.8.3 and
26.7.3, the rows' `where.txt`; [rows](../../../lab/fallback-switch-without-type/rows/)). Every round armed and none void:
every return was a real `hidden` then `visible` (minimized at 82–179 KB, before the session's silence), every page
40/40 exact and ended on the WebSocket; `navigator.connection` undefined in the page, 18 of 18.

| arm | `macos-15` | `macos-26` |
| --- | --- | --- |
| `quiet` | 3 of 3: 1 session (280 KB, Safari's stall), 1 re-dial, the WebSocket | 3 of 3: 1 session (400 KB, the relay's), 1 re-dial, the WebSocket |
| `return` | 3 of 3: 2 sessions (280 KB each), 2 re-dials, the WebSocket | 3 of 3: 2 sessions (400 KB each), 2 re-dials, the WebSocket |
| `return-release` | 3 of 3: 1 session, 1 re-dial, the WebSocket | 3 of 3: 1 session, 1 re-dial, the WebSocket |

**Misses.** On `macos-26` one `quiet` and one `return-release` round show a second UDP client port at the relay, which
the protocol's port count reads as a second session: it got 42 and 73 bytes back, and the page counted 1 re-dial. A QUIC
handshake's first server flight alone is over 1 200 bytes, so no second session opened (*derived*); what Safari sent from
that port is not read. The worker's `navigator.connection` was not read: the probe's blob worker never answered (the
page's policy, *theory*), so only the page's realm is measured.

**Verdict, with its scope.** Under WebKit the switch rule now does what the fakes showed: a return from away before a
silence keeps the next session on WebTransport and the silence after it moves the page (6 of 6), where the release
moved at the first silence (6 of 6). On `macos-15` that is the one more stall wait (b) predicts. Scope: two macOS
runners, Safari 27.2, loopback, a relay's silence or Safari's own stall, a minimized window; not an iPhone, not a
handover, not `online` (no fixture fires it), not a locked phone.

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

*Built, 2026-12-22.* Both rules are now in the viewer, and the old race code is gone. On our test machine, each case
that failed before now works: with UDP blocked the first page waits about 4 seconds and then fills over the WebSocket,
and every page after that the same day opens at once; a browser without WebTransport fills at once; a connection that
goes silent mid-fill finishes over the WebSocket. A server that is down, or a series it refuses, still fails as before
and is not remembered, so it cannot strand anyone on the WebSocket. Not yet seen: a real Safari, a phone, a real network.

*Fixed, 2026-12-22.* The review found that a network down for three seconds or more just as a page opened (a laptop
waking, a phone between networks) moved the reader to the backup for a whole day. Now, once the backup is up, the viewer
quietly tries the fast connection once; if it gets through, the server is forgotten and the next page uses the fast
connection again. On our test machine that held in all 20 tries, and a network that really blocks UDP is still
remembered. The same try also brings a reader back the day their network stops blocking UDP, not the day after.

*Added 2026-12-25.* Safari, and every iPhone, never tells a page which network it is on. So the second rule could not
tell a Wi-Fi to cellular handover from Safari's own stall, and a handover moved the page to the slower backup for the
rest of the study. Now two things Safari does report count as a possible network change, a network coming back online
and the reader returning to the page from another app or a locked screen: after them the viewer reconnects on
WebTransport first, and only a second silence moves it. On Safari for macOS 15 that costs one more 3-second pause at
most. A handover while the reader is looking at the page, with nothing reported, still moves it; whether an iPhone
reports anything then is a question for a real iPhone.
