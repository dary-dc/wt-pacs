# Is a frame `GET` over HTTP/3 on the product's own server worth building beside WebTransport?

*Written and pre-registered 2026-12-23 by the queue row that owns this question, before any counted run of the cell
below. The options and the handover's cost are read from the pages cited (*measured*, *derived*, *theory* as each
labels it); the cell is behaviour only, and no time from it is a phone's.*

## The decision

Whether a `GET` path on the product's server, at its smallest, keeps a reader's fill and exact ask going through a
network change, and for how much code. Today "every handover is a cold re-dial: on one phone every switch did, the reader
waiting 1.6–2.7 s off Wi-Fi and 0.25–0.65 s back (measured 2026-12-10)" ([`../design.md`](../design.md) *Open*).

| outcome of the cell | what it leads to |
| --- | --- |
| **The fill moves**: the fill's one ranged `GET` is `moved` at 9 or more of 10 switches each way, no frame lost, while WebTransport `died` | build (b) below on the product behind a flag, for Chromium on Android only, and give it a phone cell |
| **The fill dies**: `died` or `fell back` at most switches of a direction | no build: on the product's server the `GET` keeps nothing WebTransport's re-dial does not; (a) stays |
| anything else | each switch reported as it fell, the cause read from the rows; no build until it is explained |

The exact ask, (c), is read beside it: the prediction below says it moves only when a `GET` happens to be open at the
switch. If that holds, (c) gains a switch only with a request held open for the purpose, which is option B's cost in
[`../../native/evidence/migrating-client.md`](https://github.com/dary-dc/wt-pacs/blob/claude/migrating-client-design/docs/native/evidence/migrating-client.md)
(on `claude/migrating-client-design`), not (c)'s.

## What is known (cited, not rerun)

* **HTTP/3 `fetch` moves where WebTransport cannot** (*measured*, behaviour only): on the Android emulator a page's
  `fetch` "survived 20 of 20 drops and 20 of 20 returns, its connection moved at the server each time", WebTransport
  `died` 20 of 20 each way; the server a quinn stand-in, `lab/http3-get`, not the product's
  ([`http3-switch.md`](https://github.com/dary-dc/wt-pacs/blob/claude/http3-switch-emulated/docs/transport/evidence/http3-switch.md)
  §No cellular network up at the drop, on `claude/http3-switch-emulated`).
* **Only Chromium on Android, only with a request open** (*source*): "*in a browser, HTTP/3 migrates on a network change
  only in Chromium on Android* (Chrome, Android WebView, and by derivation Edge and Samsung Internet), *and only while a
  request stream is open*" ([`connection-migration.md`](connection-migration.md) l. 375). Chromium closes instead `if
  (!migrate_idle_session_ && !HasActiveRequestStreams())`, `migrate_idle_sessions = false` by default
  ([`h3-fetch.md`](h3-fetch.md) §A network change). Firefox "on a link change the connection is marked don't-reuse";
  Safari "not opted in"; desktop Chrome "no network-change migration" ([`connection-migration.md`](connection-migration.md)
  l. 362–365). No browser's WebTransport migrates: "WebTransport does not use socket pooling, and Chromium migrates only
  pooled sessions" (l. 13–14).
* **Speed on a clean path.** Against nginx on the lab host: "**No cell is worse for S**", verdict "**Not decided**"
  ([`h3-fetch.md`](h3-fetch.md) §Verdict, *measured*). Against the release (`bbr`): "C1f (the 467 kB fill): S's lead no
  longer holds"; "The lead moved to single frames"; "The 34 MB fill now favours W (+6 to +8 %)"
  (`claude/work-ledger:docs/queue/SMALL-XFER-CAUSE.md`, *measured*, two runners, two regions).
* **Under loss, the product's own lab `GET`** (`--features lab-get`, one ranged `GET` the fill): "Fill: WT ties H3";
  "Jump: every HTTP arm reaches frame 40 in ×0.30–0.55 of WT's time, clean forms included (WT 1.8–3.9 s, HTTP 0.95–1.35
  s)"; "Worst wait: H3 longest at 150 ms" (`claude/work-ledger:docs/queue/HTJ2K-TRANSPORTS-RUN.md`, *measured*, the
  relay's model at 20 Mbit/s, Chrome 158, two runners a form). Its page names the cause: "The jump's gap is WT's as the
  release ships it, not WebTransport's; the clean forms show it too, so loss is not its cause"
  (`claude/htj2k-transports:docs/transport/evidence/exact-frames-under-loss.md` l. 361). **So the jump gap is not credited
  to the wire here**: the planner's fix measured since gains on the same press, "P with R: press −1 321 ms [−1 442, −1 241]
  LOSS, −827 [−1 364, −474] DEEP18, LTE tie" (`claude/work-ledger:docs/queue/EXACT-PAUSES-FILL.md`, *measured*, relay,
  one container), and ONE-DOWNLOADER's one session naming the series is "the only reader-visible gain" there (*theory*).

## The options, simplest first

Line counts are *derived* from the files at `claude/release-v0` `2e57ee97a` (lines above each file's tests) and this
branch's lab code; a product version's count is an estimate (*theory*).

| | (a) today | (b) a frame `GET` for the fill | (c) (b) for the exact frame too | (d) `GET` in place of WebTransport |
| --- | --- | --- | --- | --- |
| wire | WebTransport, FoD's five ops (`request_frame`, `stream_frames`, `end_stream`, `end_session`, `frame_error`), one envelope a uni stream; the WebSocket fallback off by default | (a) plus HTTP/3 `GET` with one `Range` over the series' frames concatenated: no new FoD kind, a second wire (`stacks.md` l. 295: "a second wire, structural, and the owner's") | as (b); the ask leaves FoD for a `GET` of one frame's range | `GET` and `Range` only; FoD, envelopes and the session go |
| server code | transport ≈ 2 190 lines, `websocket.rs` 213 | + about 150–250: the lab path is 236 lines above its tests here (one file or a root, ranges, rows), its product form would read the frame pool by index and drop the rows and pace | as (b), plus the ask's rank: each `GET` is its own stream at one priority, so an ask no longer outranks the fill as it does today ("every ask ranked above the fill", [`../design.md`](../design.md)) unless the server ranks it | − the planner, the ask reader and the session, a part of the 937 lines of `server.rs`, `planner.rs`, `pipeline.rs` not counted here; + (b) |
| server state per reader | a session: its planner, asks in hand (up to 8), the fill it recites; the admission bound "256 in all and 16 an address" | a session **and** an HTTP/3 connection with one open response; the admission bound counts sessions only, the `GET` door needs its own (option B's cost) | as (b) | one connection, no session state |
| client | the downloader (`downloader.js` 963 lines) and the session (`frame-session.ts` 441) | + a ranged read with resume, as `lab/session-survival/fetch-range.js` (38 lines), owned by the downloader for the fill | + the ask by `GET`, and the fill aborted around it (the HTJ2K run's fill shape) | the downloader on `fetch` only |
| at a network change | as shipped, a re-dial once the session is seen dead; **at its best**, built and off by default, `cfg.networkChange` `"redial"` or `"recycle"`, "a session dialled at a network change" (`client/transport/consumer.js` l. 38, `downloader.js` l. 645–652), the lab page's keys `change=redial\|recycle` ([`network-change.md`](network-change.md) §6, l. 265): `redial` dials at once on the OS's `change`, `recycle` dials a replacement while the old session delivers (l. 152) | the fill's connection moved by Chromium on the OS's event (*source*); the asks as (a), at its best included | as (b) | the connection moved, no session to re-dial |
| the cache | the downloader's OPFS copy; the server's frame pool and page cache | unchanged: `no-store`, the downloader keeps what it reads | unchanged | unchanged |
| the fallback | the WebSocket, built, off | the `GET` over HTTP/2 on TCP would be a fallback for the fill at no new wire (*theory*), not built | as (b) | HTTP/2 the fallback; the WebSocket could go |
| an ask during a fill | one session, asks ranked above the fill; measured "×2.3-2.8 the floor during the fill" (ONE-DOWNLOADER) | the ask on WebTransport, the fill on HTTP/3: two connections, two controllers contending at the bottleneck (*theory*) | one connection's streams: the HTJ2K run's jump ×0.30–0.55, with "the jump's gap ... WT's as the release ships it" | as (c) |
| Safari, Firefox, desktop Chrome | WebTransport; Safari on macOS 15 stalls "after **7 frames a session**" ([`safari-session.md`](safari-session.md)) | `GET` reachable, no migration: a closed connection, then the rest by `Range` from the first byte not received (*theory*) | as (b) | as (b), and no WebTransport to stall |

## What a handover costs the reader under each

| | Wi-Fi lost, a fill in flight | Wi-Fi lost, reading frame by frame |
| --- | --- | --- |
| (a) as shipped | a re-dial: the reader's longest wait 1.6–2.7 s on one phone (*measured*); the switch → the re-dialled session ready, 1.77–2.90 s, is the whole that splits into the dial, 0.10–0.28 s (*theory*), and the phone's switch and the browser's noticing, 1.5–2.8 s, not split (*derived*, [`network-change.md`](network-change.md) §5 l. 199, l. 218); the half-received frame sent again, 0.10–0.55 s more after the re-dial on 262 kB–1 MB frames at 10 Mbit/s or 80 ms (*measured*, relay, [`fill-cut-cost.md`](fill-cut-cost.md)) | the same re-dial |
| (a) at its best | `redial`: the dial at the `change` event, not at the close: `S + min(D_change, D_wt) + T + 2.1R + X(rest + F_partial)`, between `S` + 0.3 s and 1.6–2.7 s, `S` alone not separable (*theory*, [`network-change.md`](network-change.md) l. 111, l. 146); never run on a phone | the same; `recycle` back to Wi-Fi: no wait beyond the pre-switch median, 76–102 ms (*theory*, l. 152) |
| (b) | Chromium on Android: the connection moves, told by the OS, not by a failed write (*source*); no re-dial; the body goes on from where it was: `S + D_os + R + X(f)` (*theory*, [`network-change.md`](network-change.md) l. 112) | the asks are WebTransport's: as (a) |
| (c) | as (b) | the connection moves only if a `GET` is open at the switch; else it is closed and the next `GET` opens one, `2R + X(f)`, "at most 1.5–2.6 s" (*derived*, [`network-change.md`](network-change.md) l. 147), the half frame kept by `Range` |
| (d) | as (b) | as (c) |
| any, elsewhere | Firefox, Safari, desktop: a new connection; with `Range` the half frame is kept, `2R + X(f)` (*theory*) | as left |

None of the `S + D` split is measured on a phone; no row above is a phone's time for (a) at its best, (b), (c) or (d).

## The cell (pre-registered 2026-12-23)

**What it shows.** The order of events at a Wi-Fi drop and its return on the **product's** server and client, not the
stand-in: `series-server` with `--features telemetry,lab-get`, one process serving WebTransport on 4433 and its lab
`GET` path on 4443 from the same series; the WebTransport arm is the product's downloader (`client/transport/consumer.js`,
the page `lab/session-survival/index.html`), the `GET` arms the fetch arm already built for the phone's cells with S
(`fetch.js`, its resume in `fetch-range.js`, [`h3-fetch.md`](h3-fetch.md) §The phone's cells with S: the tools), unchanged.
Not the viewer's paint: the page records when each frame's bytes land, not when it is shown.

**The server change, lab code on this branch only**, behind `lab-get`: `server/src/transport/lab_get.rs` is `claude/htj2k-transports`' file copied here and extended (+181 −31),
not merged from it, so the two branches' later merge is expected to conflict in that file: `--lab-get-root` serves the fetch arm's layout (`f/NNN`, `all`, `manifest.json`, made by `lab/host/h3.py`'s
`content`); `--lab-get-pace-ms 500` waits 500 ms between a body's 64 KiB parts, so a body is open on the emulator's fast
path as it would be on a slow link (the fill's 6 144 000 B take about 47 s; a 100 KB frame about 0.5 s of each 1 s
pace); `--lab-get-rows` writes each connection's client address at its start and at each change (read every 200 ms) and
each request with the address it came from. The endpoint is quinn's with migration on (quinn-proto 0.11.19's
`ServerConfig` default `migration: true`).

**Protocol.** `.github/workflows/android-emulator-frames-get.yml` on this branch: the data-off cell of
[`http3-switch.md`](https://github.com/dary-dc/wt-pacs/blob/claude/http3-switch-emulated/docs/transport/evidence/http3-switch.md)
§No cellular network up at the drop, unchanged but the server and the arms: `emulator_switch.sh out 10 1000` with
`MOBILE_DATA_ALWAYS_ON=0 CELLULAR_HOLDERS_OFF=1 SOCKETS=1 LAB_GET=500 ARMS=built,fetch,fetch-fill SEED=20261223`: Wi-Fi
off at 8 s and on at 20 s of each round, 10 rounds, the three arms in an order drawn per round from the seed.

* `built`: the WebTransport downloader, one ask a second for 60 frames, as every earlier emulator run.
* `fetch`: one ranged `GET` a frame, one a second for 60 frames, Chromium forced to QUIC for 10.0.2.2:4443.
* `fetch-fill`: the fill as one ranged `GET`, asked again from the first byte not received after an error.

**Read by** `handover.py summary` (WebTransport: `moved`, `died`, `kept`, its re-dials and longest wait at each switch)
and `handover.py lab-get-summary` (the fetch arms: `fetch-summary`'s rule as written for S — `fell back`, `died` (a
retried `GET` or one from an address no move explains), `moved` (a move logged in the switch's span), `kept` — from the
server's rows instead of nginx's logs, with `in_flight`: a `GET` open at the switch). A drop is void unless the last
reading before it had Wi-Fi the default and no cellular network (`rounds.jsonl`), as there. The order of events at each
switch, *derived* from the rows by the two clocks (`clocks.txt`): for `fetch-fill` its longest silence between frames
across the switch and the server's move; for `built`, its failure and re-dial. Times are read only as an order on one
runner, never as a phone's.

**Predictions** (*theory*, from the sources above):

* `built`: `died` at every counted drop and every return, one re-dial each (as 20 of 20 each way before).
* `fetch-fill`: a `GET` in flight at every switch; `moved` at every counted drop and return, one move at the server, no
  retried `GET`, all 60 frames whole by SHA-256.
* `fetch`: `moved` when `in_flight`, `died` (a new connection at the next `GET`) when not; about half the switches each
  way in flight.

**What refutes them:** a `fetch-fill` switch `died`, `kept` or `fell back`; a `fetch` switch `moved` with no `GET` in
flight (then Chromium moves an idle connection, against its source as read) or `died` with one in flight; `built`
`moved`; a bad frame in any arm.

| result | verdict |
| --- | --- |
| `fetch-fill` `moved` at ≥ 9 of 10 counted switches each way, `built` `died` | **the fill moves** on the product's server, this fixture |
| `fetch-fill` `died` or `fell back` at most switches of a direction | **the fill dies** for that direction |
| anything else | each switch reported as it fell; not decided |

A round not done in its budget is void and reported, not rerun. A run before this page's commit, or one that fails in
setup before round 0, is not counted.

**Fixtures and limits.** One GitHub `ubuntu-24.04` runner; the `android-36` x86_64 emulator and its NAT (the server sees
one address for both networks; a move shows as a new port); Chromium 162 from the snapshot builder (revision `1779747`),
not Google Chrome and not the phone's 158; the emulator's cellular comes up within about 2 s, a carrier's slower than
10 s is not shown; a synthetic series of 60 frames of 100 KiB random bytes; the server's pace stands in for a slow link
and is not one. Nothing here is a phone's time, Safari's, Firefox's, or a loaded server's.

Rows: `frames-over-http3/2026-12-23/`.

## Results (2026-12-23, *measured*, behaviour only)

Run 51221367734 at `dbdc319c5` (this page pushed at `e8aec4745` before it), 10 rounds of three arms, 30 of 30 done, no
drop void: before each the last reading had Wi-Fi the default and no cellular network (`rounds.jsonl`), the search app
disabled as the one holder of cellular (`cellular-holders.txt`), cellular down before round 0 (`driver.log`). Rows
[`frames-over-http3/2026-12-23/`](frames-over-http3/2026-12-23/), from the run's artifact. A second run (51228945498, started by the push of the reading tools' fix at `a19719c98`) was cancelled in setup and is not counted.

**Read as pre-registered, with two corrections to the reading tools.** The run's job failed after the rounds: `handover.py
summary` and `emulator_networks.py order` read every round as a WebTransport session and stopped at the first fetch
round (a fill's frames carry no ask time). Both now leave the fetch arms to `lab-get-summary`, each with a test that fails
without it; `summary.txt`, `summary-fetch.txt` and `order.jsonl` are the run's rows read by the corrected tools at this
page's next commit. The rows themselves are as the run wrote them.

| switch | `fetch-fill` (one ranged `GET`) | `fetch` (a `GET` a frame, 1 s apart) | `built` (WebTransport) |
| --- | --- | --- | --- |
| Wi-Fi lost, no cellular up | `moved` 10 of 10, a `GET` in flight in each | `moved` 10 of 10; a `GET` open at the switch's stamp in 3 | `died` 10 of 10, one re-dial each |
| Wi-Fi back | `moved` 10 of 10, in flight in each | `moved` 5, `died` 5 (a new connection, no retried `GET`); open at the stamp in 3 of the 5 moved, 0 of the 5 died | `died` 10 of 10, one re-dial each |

Every fetch round got its 60 frames whole by SHA-256, no failed frame, no retried `GET`, every `GET` over `h3`
(`handover.jsonl`); every `built` round its 60 frames, no failure. At each `built` switch the session closed in error and
its re-dial came after the close, 20 of 20 (`order.jsonl`).

*Derived*, by the two clocks (`clocks.txt`: the emulator 352 ms behind the host), as an order on this runner and never a
phone's time:

* `fetch-fill`: the server saw each drop's move 0.35–0.49 s after the page stamped the switch, each return's 4.1–4.7 s
  after; the longest gap between frames across a switch was 1.00–1.18 s, against the server's own pace of about 1 s a
  100 KiB frame (two 64 KiB parts 500 ms apart): no silence the switch added beyond 0.18 s.
* `fetch`, read at the instant the server logged the switch's move or the old connection's close instead of the
  switch's stamp: a `GET` was open at 13 of the 15 moves and at 1 of the 5 closes (each close "aborted by peer", 4.0 s
  after the return, the next `GET` on a new connection). A `GET` the page asks while no network is up waits open, so a
  drop's move nearly always finds one.

**Against the predictions.** `built` and `fetch-fill` as predicted, every switch. `fetch` **refuted as worded**: 9
switches `moved` with no `GET` open at the switch's stamp (7 drops, 2 returns). The pre-registered instant was the wrong
one: Chromium acts when the new network is up (about 0.3–0.5 s after a drop here) or when its probe of the returned Wi-Fi
ends (about 4 s), not at the switch. Read at that instant the rule of the source holds in 18 of 20 (*derived*, post hoc:
not a pre-registered reading); the two exceptions lie within the half-second a `GET` is open and are not explained.

## Verdict

**The fill moves**, on this fixture: on the product's own server, the fill as one ranged `GET` over its lab HTTP/3 path
moved with the phone's emulated network at 10 of 10 drops and 10 of 10 returns, no frame lost or asked again, while the
product's WebTransport session beside it, interleaved, died and re-dialled at 20 of 20. Frame by frame, the `GET` moved
at every drop and at half the returns; where it did not, the next `GET` opened a new connection and lost nothing.

**Recommendation** (*judgement*, from the measured rows and the options above):

* **Build (b), and only (b):** the fill as one ranged `GET` on the server's own HTTP/3 endpoint, used by the downloader
  in Chromium on Android only, behind a flag; WebTransport keeps the asks, the planner and every other browser. It is the
  one option whose gain this cell shows, at about 150–250 server lines (*theory*, from the lab path's 236) and 50–100 client lines (an estimate, not derived: the
  lab's ranged read with resume is 38, `fetch-range.js`; the flag, the browser's test and the fill's frames into the
  downloader's store are not counted), no new FoD kind.
* **Not (c) now:** an exact ask by `GET` moves only when a request is open when Chromium acts, about half the returns
  here; the jump's measured lead is "WT's as the release ships it, not WebTransport's", which the planner's fix
  addresses. **Not (d):** Firefox, Safari and desktop Chrome gain no migration from a `GET`, and the ask's rank above the
  fill would be rebuilt over HTTP.
* **The smallest trial:** the phone's migration cell ([`network-change.md`](network-change.md) §5's instrument, one S23,
  Chrome, 8 rounds) with `built`, `built&change=redial`, `built&change=recycle` and `fetch-fill`, interleaved in one
  sitting, on the product's server with this lab path, before anything enters the product: (b) against (a) at its best,
  not as shipped. **What would refute it:** the `GET` fill `died` or `fell back` at most of the phone's drops, or the
  fill's longest wait at the drop not shorter, in most rounds, than the best (a) arm's of the same sitting (not the
  2026-12-10 rows); or, on the clean lab path,
  the fill by `GET` slower than WebTransport's (the HTJ2K run's tie, `fill` ×1.00–1.03, would then be lost).

Nothing here is a phone's time, a carrier's network slower than 10 s, Google Chrome's build, a loaded server, two
controllers contending for one link (the ask on WebTransport, the fill on HTTP/3), or the viewer's paint. Building (b) is
a second wire and the owner's call (`stacks.md` l. 295).

## The phone cell (pre-registered 2026-12-23, before any phone run)

*Written with its tools by the row that built them, which runs no phone; protocol only. The dry run at its end is the
tools' check on the emulator, not a result.*

**The decision.** Whether (b) is worth a second wire for the handover, against (a) at its best rather than as shipped.

| outcome (`handover.py trial`'s `verdict`) | leads to |
| --- | --- |
| `holds`: the fill moved, and the wait it added at the drop was shorter than the best (a) arm's in most rounds | (b) may be built behind a flag, Chromium on Android only: a second wire, the owner's call (`stacks.md` l. 295) |
| `refuted: the fill died or fell back at most drops` | no build: a phone's radio does not move the fill |
| `refuted: not shorter than the best WebTransport arm in most rounds` | no build of (b) for the handover; the best (a) arm is the one to weigh ([`network-change.md`](network-change.md) §7) |
| `not decided at this n` | no build on this evidence; the gain at the drop is below what 8 rounds resolve (below) |

**Arms**, each one page query on the emulator cell's page and server: `built` (a) as shipped; `built&change=redial` and
`built&change=recycle`, (a) at its best (`client/transport/consumer.js` l. 38, `lab/session-survival/README.md` §The
worker's rows); each reads 60 frames, one asked a second. `fetch-fill`, (b): the fill as one ranged `GET` on the lab
path, paced by the server at 500 ms a 64 KiB part (about 0.78 s a frame, 47 s the fill), asked again from the first byte
not received after an error. The pace keeps a fill in flight at both switches on a radio faster than the series, and
both wires near one frame a second.

**Order and switches.** A Williams square for four arms (A `built`, B `redial`, C `recycle`, D `fetch-fill`), rounds
1–4 `A B D C`, `B C A D`, `C D B A`, `D A C B`, and again for 5–8: each arm holds each place once a square and follows
each other arm once (*derived*). Wi-Fi off at 8 s and on at 20 s from the tab's opening, 20 s settle (§5's instrument,
`handover.py run`). A void try is reported, not run again (as the emulator cell): not done in its budget, started off
Wi-Fi, or, for the fill, a `GET` before the drop not over `h3` or answered and missing from the server's rows. A void
drop: a cellular network already up at the last reading of the phone's networks before it (`watch.jsonl`, read by
`emulator_networks.py rounds` into `drops.jsonl`, as the emulator cell voids its drops); its return is still read.
Before each try the driver waits up to 90 s for no cellular network and writes what held one (`--cellular-down-s`).
A try that starts with cellular still up prints the packages requesting it to the driver's console ("cellular still up
after 90 s, held by …: close it"): the owner force-stops that app in Settings while the try runs. The third such try in
a row stops the rounds before it runs (`--held-stop 3`), the rows so far kept and read: a holder costs at most three void
drops and 4.5 min before the sitting either goes on clean or ends.

**Fixtures.** One S23, Google Chrome (its version written to `browser.txt`), its carrier at one place, home Wi-Fi. The
server: `series-server --features telemetry,lab-get` at the commit the review passes, on the lab host, WebTransport on
UDP 4434 and the `GET` path on a second UDP port, both with the host's own certificate; a synthetic series of 60 frames of
100 KiB random bytes (no decode; the fill's frames checked by SHA-256). The page served from the laptop over `adb
reverse`: its transport file is read once, at load, and no arm reads it at a re-dial. `mobile_data_always_on` 0
([`network-change.md`](network-change.md) §7). **One flag**, `--origin-to-force-quic-on=<name>:<port>` for the `GET`
path alone, through Chrome's command-line file with Chrome the debug app, removed after: the lab path has no TCP door to
send `Alt-Svc`, the route [`h3-fetch.md`](h3-fetch.md) §The rule for the phone's cells with S took for S on the owner's
word, "Chrome on the phone without flags" (12-08). Holding to that word needs such a door, lab code not built here.

**Commands.** On the host: `CERT=<pem> KEY=<pem> BIND=<address> GET_PORT=<port> lab/session-survival/fetch_fill_server.sh
<out> <name>`. On the laptop, its `transport.json` and `get-origin.txt` copied: `CLOCK_CMD=<prints the host's clock in
ms> lab/session-survival/fetch_fill_phone.sh <out> transport.json "$(cat get-origin.txt)"`; it stops before any round
unless one adb device is found, `mobile_data_always_on` reads back 0, and both wires deliver 10 frames with Wi-Fi off from
the page's start (`reach.jsonl`), and no cellular network up within 90 s after it (else it names the packages requesting
one, to be closed before starting again). After, it turns Wi-Fi on, puts `mobile_data_always_on` back as found, removes
Chrome's command-line file and clears the debug app: what was there before is written to `found.txt`, not restored. After: `handover.py trial handover.jsonl path.jsonl
lab-get.jsonl --drops drops.jsonl`.

**Read by `trial`** (its tests in `handover_test.py` `Trial`, each seen to fail on a broken reading): a try's outcome at
each switch (`summary`'s for WebTransport, a recycle's swap read `recycled`; `lab-get-summary`'s for the fill); its *wait
added*, the longest gap between frames' arrivals overlapping the switch's span less the try's longest gap before the
drop (the fill's parts land 0.5 s and 1 s apart, so a median would charge it 0.25 s at every switch). The best (a) arm is the one
with the shortest median wait added at the drop. Refuted if the fill died or fell back at more than half its counted
drops (lost at exactly half, the count does not refute); else not decided at this n if the median of the paired
differences (the fill less that arm, by round) lies within two standard errors (`1.25 · sd / √n`,
[`network-change.md`](network-change.md) §7's noise rule) of nought; else holds if shorter in more than half the paired
rounds, else refuted: a 4–4 split of 8 rounds reads refuted, even with the median beyond two standard errors below
nought (amended before any phone run; the earlier wording read it as holding). The return is reported per arm, not scored. The page's
third clause, the fill by `GET` slower than WebTransport's on a clean path, is not read here: the `GET` is paced.

**Predictions** (*theory*). `built` `died` at every drop and return, one re-dial each (16 of 16 on the phone 2026-12-10,
20 of 20 on the emulator above). `redial` and `recycle` `died` at the drop, dialled at the type-changing `change`; at
the drop `recycle` acts as `redial`, its old path gone. At the return `recycle` adds no wait beyond its usual gap
([`network-change.md`](network-change.md) l. 152). `fetch-fill` `moved` at every drop and return, and its wait added at
the drop below the best (a) arm's by about `2.1R + X(F) − X(f)`, 0.1–0.5 s (*derived* from §4's terms there: R 49–111
ms, `R + X(F)` 0.19–0.40 s, `S + D_os` taken equal to `S + D_change`); more if the OS tells Chromium before the page.

**What 8 rounds resolve** (*derived*). The 2026-12-10 waits at the drop spread 1.6–2.7 s over 8, an sd of about 0.4 s
(range over 2.85); paired, about 0.57 s; at 8 rounds the standard error is about 0.25 s, so a difference under about
0.5 s reads "not decided", and 0.3 s would need about 23 rounds. The cell decides whether the fill moves on a radio and
whether its gain at the drop exceeds about 0.5 s; the predicted 0.1–0.5 s may well read "not decided".

**Mobile data and minutes** (*derived*). A try is on mobile from the drop until Wi-Fi is the default again and its
connection leaves mobile: 12 s plus at most 6.5 s (the 2026-12-10 session's 5.4–5.5 s; the emulator's moves 4.1–4.7 s),
at most 131 kB/s: 2.4 MB, 2.5 MB with a 100 KiB frame sent twice, about 2.7 MB with 5% for QUIC's headers and acks (that
share taken, not measured); 32 tries and the reach check's 20 frames, at most about 87 MB. A try about 85 s with its
settle, plus its wait for cellular to go (on the emulator 0–39 s in the third dry run, 0 s at all 32 tries of the fourth): 32 in 45 to 65 min, with setup and
the reach check about 1 to 1.25 h; each try that waits the full 90 s adds 1.5 min, at most 4.5 min a holder (above).

**Where the host saturates.** A try asks at most about 1.1 Mbit/s, far under the host's 53 Mbit/s
([`host-ceiling.md`](host-ceiling.md)); everything read is a wait, no throughput.

**The dry run** (*measured*, the tools' check, behaviour only, 2026-12-23). Run 51293865938 at `947ec96af`
(`.github/workflows/android-emulator-fetch-fill-phone.yml`): both scripts unchanged against the `android-36` emulator,
Chromium 162.0.8232.0 (snapshot `1779747`), a certificate made by the server script and taken by its key, one
`ubuntu-24.04` runner, the default order, 8 rounds. Rows [`frames-over-http3/2026-12-23-phone-dry/`](frames-over-http3/2026-12-23-phone-dry/):
`trial.txt` is the run's own reading, `trial-read.txt` the corrected one below.

* The reach check passed, 10 of 10 frames on each wire; 32 of 32 tries done, 60 frames each, no failure, the fills'
  frames whole by SHA-256; the phone put back as found. The rounds took 41.4 min on the runner (the estimate's 45).
* `fetch-fill` `moved` 16 of 16, a `GET` in flight at each. `built` re-dialled at 8 of 8 drops and 3 of 8 returns (in
  the other 5 its session was still on cellular when the try ended). `redial` re-dialled 16 of 16, 0.25–0.39 s after
  the drop's stamp and 4.1–4.7 s after the return's; `recycle` swapped 16 of 16 at the same instants.
* Three faults of the reading, found by this run and fixed before any phone run (`a6fda72ac`, each with a test that
  fails without it): the wait added took the median gap as the try's own, charging the fill 0.25 s at every switch; a
  recycle's swap read `kept`; and 20 of 32 drops met a cellular network already up — the first 9 from the emulator's
  `mobile_data_always_on` 1 at boot, set 0 by the phone script only after the harness's own switch cycles (the harness
  now sets it first), the last 11 from one that came up at the 22nd try and stayed (cause not read). The phone script now
  watches the networks and `trial` voids such drops.
* On this fixture no arm's wait added at a drop exceeded 0.18 s: cellular was up about 0.3 s after Wi-Fi went, and every
  re-dial ended between two asks. The corrected reading's verdict there, refuted over 3 paired rounds, is the
  emulator's switch, not a phone's: it shows the reading end to end, nothing about the decision.

**The second dry run** (*measured*, behaviour only): run 51304791373 at `a6fda72ac`, the same fixture, rows
[`frames-over-http3/2026-12-23-phone-dry-2/`](frames-over-http3/2026-12-23-phone-dry-2/). The reach check passed; 32 of
32 tries done, 60 frames each, no failure; the fill `moved` 16 of 16; `redial` re-dialled 16 of 16; `recycle` swapped at
14 of 16 switches and at 2 drops re-dialled instead, 1.19–1.27 s after the stamp; `built` re-dialled at 8 of 8 drops,
0.31–1.30 s after. Yet 26 of 32 drops met cellular up: a cellular network came up 17 s after the last one went, Wi-Fi the
default, and stayed, so setting `mobile_data_always_on` first did not keep drops clean. Over the 6 clean drops the wait
added was 1 ms (`redial`), −4 to 6 ms (the fill), and about 1 s wherever a session re-dialled after the next ask was due
(`built` once, `recycle` once): `trial` read it end to end, "not decided at this n" over one paired round. **Fixed
before any phone run** (`ef32befbb`): before each try the driver waits up to 90 s for no cellular network, and writes the
seconds waited, whether cellular was still up, and the packages holding a request for it (`--cellular-down-s`, with a
test that fails without it).

**The third dry run** (*measured*, behaviour only): run 51314556655 at `226757685`, the same fixture, rows
[`frames-over-http3/2026-12-23-phone-dry-3/`](frames-over-http3/2026-12-23-phone-dry-3/). The reach check passed; 32 of
32 tries done, 60 frames each, no failure; the fill `moved` 16 of 16; `redial` re-dialled 16 of 16 (at one drop 1.30 s
after the stamp, adding 0.98 s); `recycle` swapped 16 of 16. The wait for cellular named its one holder,
`com.google.android.googlequicksearchbox`, the search app the emulator cell above disabled; the harness found no holder
at its start this time and disabled nothing, so 16 tries waited the full 90 s with cellular still up and 19 of 32
drops are void. The rounds took 67 min. Over the 13 clean drops `trial` read "not decided at this n" over two paired
rounds. **What it leaves for the sitting**: on the phone a holder of cellular is named in each try's row
(`handover.jsonl`, `cellular_holders`) and its drop is void; the script disables nothing on the owner's phone, so a
named app is closed by hand between tries, and the voids are reported. A clean emulator rerun disables the search app
first, as the emulator cell did; not run here. **Fixed before any phone run** (`215ab39de`, from the review's B1 and B2):
the phone script stops before the rounds while cellular is up 90 s after the reach check, a held try names its holder on
the console, the third in a row stops the rounds (§Order and switches); `trial`'s wait added, its void drops, the noise
rule's edge, both half-way counts, `--order` and the wait for cellular are each tested, and each test seen to fail on a
mutant of the clause (10 mutants, 10 killed).

**The fourth dry run** (*measured*, behaviour only): run 51331744155 at `215ab39de`, the same fixture, the search app
disabled before the cell, rows [`frames-over-http3/2026-12-23-phone-dry-4/`](frames-over-http3/2026-12-23-phone-dry-4/).
The reach check passed, 10 of 10 on each wire, and no cellular network was up after it; 32 of 32 tries done, 60 frames
each; no try waited for cellular (0 s at all 32), none started with it up, no drop void; the rounds took 41.3 min. The
fill `moved` at 16 of 16 switches, a `GET` in flight at each; `built` and `redial` re-dialled at 16 of 16; `recycle`
swapped at 15 of 16 and re-dialled at one drop. `trial` read 8 paired rounds end to end (rerun on the rows, byte for
byte): best arm `redial`, the fill shorter in 0 of 8, median difference +108 ms, standard error 41 ms, "refuted: not
shorter than the best WebTransport arm in most rounds" — the emulator's switch, where cellular is up within about 0.3 s
and no arm waits, not a phone's: it shows the reading decides at n = 8, nothing about the decision. `found.txt`: no flags
file and no debug app before the run.

**Limits.** One phone, one carrier at one place, one evening; the server's pace stands in for a slow link; the reading
arms are the lab page, not the viewer; the two wires on two UDP ports, so a carrier that treats them apart shows as a
difference of wire (the reach check shows only that both pass); the networks read by `dumpsys connectivity`, seen only
on the emulator; nothing compared with the 2026-12-10 rows.

For the owner, in plain words: we ran the phone test on an Android emulator with our own server this time, not a
stand-in. When the emulated phone lost Wi-Fi and got it back, a download of the series as one ordinary HTTP/3 request
kept going every time, 20 of 20, nothing lost or fetched twice, while our WebTransport session died and reconnected
every time. Asking frame by frame over HTTP/3 also survived the Wi-Fi loss every time and the return half the time,
because the browser only moves a connection with a download in progress. So the case for a small HTTP/3 path for the
background fill, on Android Chrome only, is now real; whether it beats WebTransport at its best, the client's switch (off
today) that reconnects as soon as the phone reports a network change, raced in the same sitting, is the one thing still
to measure, on the phone, before anything is built into the product. That test is now written down with its tools
(§The phone cell): about an hour to an hour and a quarter and under 90 MB of mobile data, the phone's settings put back. Tried four times on the
emulator, the tools ran every try; there the switch costs a reader almost nothing, so only the phone can say whether the
new path beats the quick reconnect, and with 8 rounds only if it beats it by about half a second or more.

## The phone cell in the app's web view (pre-registered 2026-12-25, before any run)

*Written with its tools by the session that built them, which runs no phone; protocol only. The dry run at its end is
the tools' check on the emulator, not a result.*

**The decision.** The page's own HTTP/3 `fetch` (K-e) against its own WebTransport re-dialling at its best (K-f), in an
app's web view with no link to a native part, on the S23 (`docs/app/evidence/routes-without-a-link.md` §6 on
`claude/app-routes-without-link`, its holds and refuted as written there). The reading is §The phone cell's `trial`:

| `trial`'s `verdict` | §6 reads | leads to (§6) |
| --- | --- | --- |
| `holds` | holds | "Android has a page with no link and no part that keeps a moved fill"; what the link and the native part still buy is read against `native-migration.md` §5.3's native arms in the same sitting |
| `refuted: the fill died or fell back at most drops` | refuted | "the second door buys nothing; the no-link page route is K-f, re-dialling as the browser"; the choice is the page kept with its link against no web view |
| `refuted: not shorter than the best WebTransport arm in most rounds` | refuted | the same |
| `not decided at this n` | neither | no route chosen on this evidence: the gain at the drop is below what 8 rounds resolve (§The phone cell) |

**What changes from §The phone cell, and nothing else.** Arms, the Williams square, switches, rounds, void tries and
drops, the wait for cellular and the held stop, the server and its series, the mobile data and minutes, and `trial`'s
reading are §The phone cell's, unchanged. Changed:

* the page opens in the app shell probe's web view (`lab/devices/app-shell-probe`, `app-shell-options.md` §9.4's
  probe, its `cleartextAllowed` debug build), in Chrome's place: one activity holding one `WebView`, JavaScript on,
  a plain `WebViewClient`, its DevTools turned on by the app;
* each try's URL reaches the app by a VIEW intent to that activity, and its end loads `about:blank`: the web view and
  its network stack are kept across tries, as Chrome's process is kept across tabs;
* the `GET` path's origin is handed to the web view by `Profile#preferQuicFor` (below) at the app's start, in place of
  `--origin-to-force-quic-on`: on the phone no flags file and no debug app are written.

**How the web view reaches the `GET` path over QUIC without a flag** (*read* 2026-12-25 in Chromium's `main` at
`e6a4439fb6`, version 162.0.8238.0, its branch heads where named, and androidx.webkit 1.19.0-alpha04's sources):

1. **A flag: not on a stock phone.** `android_webview/docs/commandline-flags.md`: "this guide only applies to
   userdebug/eng devices and emulators. Most users and app developers **do not** have debuggable devices, and therefore
   cannot follow this guide. If you need to toggle flags on production Android devices, you can use [WebView
   DevTools](developer-ui.md)." That UI offers only `ProductionSupportedFlagList.java`'s entries, and none of its
   command-line switches forces QUIC on an origin (its QUIC entries are features of the stack, such as port migration).
2. **The door's `Alt-Svc`: not built.** It needs a TCP door at the origin; the lab path has none (§The phone cell's
   fixtures).
3. **`Profile#preferQuicFor`: on a stock phone whose web view is 143 or newer.** androidx.webkit's Javadoc: "Advises
   that the given origins support the QUIC protocol and that WebView should use that to connect to them. [...] Calling
   this API tells WebView to prefer HTTP3 connections for these origins." It needs the feature `ADD_QUIC_HINTS_V1`, is
   marked `@ExperimentalAddQuicHints`, and was `addQuicHints` before (deprecated, "There is no difference in
   functionality"). In the web view, `services/network/network_context.cc` `NetworkContext::AddQuicHints` gives the
   origin a QUIC alternative service at its own port that never expires: "By passing in an empty host, the origin's
   host will be used", `net::AlternativeService alternative_service(net::NextProto::kProtoQUIC, "", origin.port());`,
   set with `base::Time::Max()`. With nothing on TCP at that port, the TCP attempt's failure is dropped while the QUIC
   one runs (`net/http/http_stream_factory_job_controller.cc` `OnStreamFailed`: "Hey, we've got other jobs! Maybe one
   of them will succeed, let's just ignore this failure."). Its kill switch, `kWebViewAddQuicHints`, is
   `FEATURE_ENABLED_BY_DEFAULT` (`android_webview/common/aw_features.cc`). The web view lists `ADD_QUIC_HINTS_V1` among
   its supported features from branch 7499 (M143) on and not at 7444 (M142)
   (`support_lib_glue/SupportLibWebViewChromiumFactory.java` at each branch head).

Two conditions the dry runs found (*measured* on the emulator, each then *read* in the source, below): the app must hold
`ACCESS_NETWORK_STATE` ("use of this class requires that the app have the platform ACCESS_NETWORK_STATE permission",
`net/android/java/src/org/chromium/net/NetworkChangeNotifierAutoDetect.java`; without it the QUIC attempt failed at once
with `ERR_INTERNET_DISCONNECTED`), and the server's certificate must chain to a root in the phone's system store:
`net/quic/crypto/proof_verifier_chromium.cc` turns a verified chain that is not `is_issued_by_known_root` into
`ERR_QUIC_CERT_ROOT_NOT_KNOWN` unless the host is allowed, and `net/quic/quic_session_pool.cc` allows only the hosts of
`origins_to_force_quic_on` ("an empty string allows local trust anchors for all hosts" is set only by
`force_quic_everywhere` or `debug_allow_quic_for_local_trust_anchors`). An app's own trust anchor does not count: with
one, both wires failed their handshakes. WebTransport by `serverCertificateHashes` is the one exception.

So the web view's first `GET` goes over QUIC with no flag and no door (*theory* until the reach check passes); its
migration is the stack's own: `kMigrateSessionsOnNetworkChangeV2` is enabled by default on Android
(`net/base/features.cc`), and the web view registers Chromium's network-change notifier while a web view lives
(`AwNetworkChangeNotifierRegistrationPolicy.java`). The web view's own network settings read there: a QUIC idle timeout
of 300 s and the platform's certificate verifier (Chrome Root Store off). A phone's field-trial seed may change any of
this; it is not readable here.

**Predictions** (*theory*). §The phone cell's, unchanged: the same stack, the same migration default. If the fill dies
at most drops in the web view while it moved in Chrome on the emulator (§Results), the difference is the web view's
configuration or its seed: a net log (WebView DevTools' `net-log` flag) would show which.

**Fixtures.** §The phone cell's, with: the host's certificate chaining to a public root (above; the cell cannot run
on a self-made one), the S23's web view provider, its package and version written to `browser.txt`
with the app's facts (the hint's outcome among them); the probe built at the commit the review passes, where `adb`
reaches the phone (`lab/devices/app-shell-probe/README.md` §Build). Chrome is not used.

**Commands.** On the host, as §The phone cell. On the laptop, the probe installed:
`APP=net.wtpacs.appshellprobe/net.wtpacs.appshellprobe.MainActivity CLOCK_CMD=<prints the host's clock in ms>
lab/session-survival/fetch_fill_phone.sh <out> transport.json "$(cat get-origin.txt)"`. With `APP` it starts the app at
`about:blank` with the origin as the hint, and stops before any round unless the app logs the hint `added`; then the
reach check and the rounds as §The phone cell, and `handover.py trial` after.

**Limits.** §The phone cell's, and: the probe's web view is a plain one, not the shell the product would ship; the hint
API is an alpha's, experimental, and may change; one origin hinted.

**The dry runs** (*measured*, the tools' check, behaviour only, 2026-12-25). `.github/workflows/android-emulator-webview-fetch-fill.yml`:
the `android-36` emulator on one `ubuntu-24.04` runner, the Chromium snapshot `1779747`'s `SystemWebView.apk`
(162.0.8232.0) made the provider, the probe's `cleartextAllowed` debug build, the default order, 8 rounds. Rows under
[`frames-over-http3/`](frames-over-http3/), one folder a run.

* **1** (run 51720821265, `2026-12-25-webview-dry-1/`): the hint `added`; the WebTransport try of the reach check done; the
  fill's page never ready, no `GET` at the server.
* **2** (51721987022, `-dry-2/`, its net log's lines for the first `GET` kept): the hint worked, the request found the
  QUIC alternative service and started a QUIC job, which failed at once with `ERR_INTERNET_DISCONNECTED`, the page's
  `navigator.connection.type` `unknown`: the probe lacked `ACCESS_NETWORK_STATE` (above). Added to the probe.
* **3** (51723177082, `-dry-3/`): the QUIC handshake reached the server and the web view closed it,
  `CERTIFICATE_VERIFY_FAILED`, under `--ignore-certificate-errors-spki-list`: the server's own certificate chains to
  no known root (above).
* **4** (51724595430, `-dry-4/`): that certificate trusted as the app's own anchor and given to both wires, no hash: both
  wires failed their handshakes, the known-root rule again.
* **5** (51725834156 at `d22411f9e`, `-dry-5/`): on the emulator only, the web view's flags file holds Chrome's two
  flags as the certificate's stand-in (`--origin-to-force-quic-on` for the `GET` path, the SPKI list; the transport
  file's hash for WebTransport), the hint still asked and logged `added`. The reach check passed; 32 of 32 tries done, 60
  frames each, no try waited for cellular, no drop void; the rounds took 40.7 min. The fill `moved` at 16 of 16
  switches with a `GET` in flight at each; `built` and `redial` re-dialled at 16 of 16; `recycle` re-dialled at every
  drop and swapped at every return. `trial`, rerun on the rows byte for byte: best arm `built`, the fill shorter in 8 of 8
  paired rounds, median difference −1 123 ms, standard error 2 ms, `holds` — the emulator's switch, not a phone's.

**What run 5 shows beyond the tools.** Every WebTransport arm added about 1.1 s at the drop on this runner (1 058–1 138
ms; Chrome's fourth dry run added under 0.2 s, a different run, so not a comparison): the session closed 0.15–0.22 s
after the drop's stamp, the client dialled at once while no network was up, that dial failed, the page saw cellular
0.26–0.35 s after the stamp, and the next dial came 1.000–1.002 s after the failure (`events` in `handover.jsonl`, 24 of 24 tries).
`client/transport/downloader.js` `resume()` sleeps `redialMs` after a failed dial, deaf to the network's return,
`networkChanged()` included. It is the shipped client's, so (a) at its best is handicapped by it on a phone too, and
the cell would then favour the fill for a reason that is not the transport's: the re-dial's fix comes before the
sitting runs this cell (the work ledger's fix row). On a phone whose cellular takes longer than the five tries' 5 s to
come up, the same loop fails the owed frames (*derived* from `deadlines`, not seen here).

**For the owner, in plain words.** We now have the phone test for the page inside an app, with no link to native code:
the app tells the phone's built-in browser engine (a setting Android's web view has had since version 143, no hidden
flag needed) to talk to our server's HTTP/3 door directly. On the emulator that works end to end, the background
download over HTTP/3 kept going through every Wi-Fi loss and return, 16 of 16, nothing lost. Two things the app needs
were found on the way: a standard Android permission to see the network, and a server certificate from a public
authority (the engine will not use HTTP/3 or our WebTransport otherwise, unless the certificate's fingerprint is given,
as our client does today). The emulator also showed a flaw in our client, not the app: after the network drops, its
first reconnect attempt fails and it then waits a full second even if the phone's mobile data is already up. That will
be fixed before the phone test, so the test compares the two ways fairly. Nothing here is a phone's timing.
