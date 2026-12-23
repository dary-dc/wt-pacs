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
| the cache | the downloader's OPFS copy; the server's frame pool and page cache | unchanged: `no-store`, the downloader keeps what it reads | unchanged | unchanged |
| the fallback | the WebSocket, built, off | the `GET` over HTTP/2 on TCP would be a fallback for the fill at no new wire (*theory*), not built | as (b) | HTTP/2 the fallback; the WebSocket could go |
| an ask during a fill | one session, asks ranked above the fill; measured "×2.3-2.8 the floor during the fill" (ONE-DOWNLOADER) | the ask on WebTransport, the fill on HTTP/3: two connections, two controllers contending at the bottleneck (*theory*) | one connection's streams: the HTJ2K run's jump ×0.30–0.55, with "the jump's gap ... WT's as the release ships it" | as (c) |
| Safari, Firefox, desktop Chrome | WebTransport; Safari on macOS 15 stalls "after **7 frames a session**" ([`safari-session.md`](safari-session.md)) | `GET` reachable, no migration: a closed connection, then the rest by `Range` from the first byte not received (*theory*) | as (b) | as (b), and no WebTransport to stall |

## What a handover costs the reader under each

| | Wi-Fi lost, a fill in flight | Wi-Fi lost, reading frame by frame |
| --- | --- | --- |
| (a) | a re-dial: 1.6–2.7 s on one phone (*measured*), of which the dial 0.10–0.28 s (*theory*), the rest the phone's switch and the browser's noticing, 1.5–2.8 s, not split (*derived*, [`network-change.md`](network-change.md) §5); the half-received frame sent again, 0.10–0.55 s more after the re-dial on 262 kB–1 MB frames at 10 Mbit/s or 80 ms (*measured*, relay, [`fill-cut-cost.md`](fill-cut-cost.md)) | the same re-dial |
| (b) | Chromium on Android: the connection moves, told by the OS, not by a failed write (*source*); no re-dial; the body goes on from where it was: `S + D_os + R + X(f)` (*theory*, [`network-change.md`](network-change.md) l. 112) | the asks are WebTransport's: as (a) |
| (c) | as (b) | the connection moves only if a `GET` is open at the switch; else it is closed and the next `GET` opens one, `2R + X(f)`, "at most 1.5–2.6 s" (*derived*, [`network-change.md`](network-change.md) l. 147), the half frame kept by `Range` |
| (d) | as (b) | as (c) |
| any, elsewhere | Firefox, Safari, desktop: a new connection; with `Range` the half frame is kept, `2R + X(f)` (*theory*) | as left |

None of the `S + D` split is measured on a phone; no row above is a phone's time for (b), (c) or (d).

## The cell (pre-registered 2026-12-23)

**What it shows.** The order of events at a Wi-Fi drop and its return on the **product's** server and client, not the
stand-in: `series-server` with `--features telemetry,lab-get`, one process serving WebTransport on 4433 and its lab
`GET` path on 4443 from the same series; the WebTransport arm is the product's downloader (`client/transport/consumer.js`,
the page `lab/session-survival/index.html`), the `GET` arms the fetch arm already built for the phone's cells with S
(`fetch.js`, its resume in `fetch-range.js`, [`h3-fetch.md`](h3-fetch.md) §The phone's cells with S: the tools), unchanged.
Not the viewer's paint: the page records when each frame's bytes land, not when it is shown.

**The server change, lab code on this branch only**, behind `lab-get` (from `claude/htj2k-transports`, not a second
path): `--lab-get-root` serves the fetch arm's layout (`f/NNN`, `all`, `manifest.json`, made by `lab/host/h3.py`'s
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
