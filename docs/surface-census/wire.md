# Surface census, by reading: THE WIRE (server <-> client)

Read at `claude/surface-census` = `524e57ed0`, 2026-12-22. READ ONLY. Every "who reads" is a `git grep -n` over the whole
repository (lab/, scripts/, deploy/, docs/ included) unless marked *not checked*. "Native" = `client/native` (paused, not
loaded by the deployed page, not a product binary: counted as **lab** here, and named where it is the only reader).
"Reads" = the receiver acts on the value; "parses" = it decodes it and does nothing with it.

## 1. FoD messages (control stream `[4B LE len][JSON]`; over the WebSocket one text message each)

Defined `common/fod/src/lib.rs:9-30` (Rust, shared by server, WASM, native, lab) and `client/transport/ts/wire.ts:3-7` (TS).
Server dispatch: `server/src/transport/server.rs:527-542` (`forward`), planner `server/src/transport/planner.rs:85-125` (at `2b7c5af0da`).

| item | direction | sent by (product) | sent by (lab/test only) | received / read at | verdict |
| --- | --- | --- | --- | --- | --- |
| `request_frame {frame}` | c->s | TS `frame-session.ts:236`; WASM `session.rs:615`; downloader `downloader.js:521` | native `transport.rs:84`; lab harnesses | server `server.rs:529` -> `planner.rs:108-123` (served, named as upcoming) | product |
| `stream_frames {from,to}` | c->s | TS `frame-session.ts:260`; WASM `session.rs:644`; downloader `downloader.js:586` | native `transport.rs:88` | `server.rs:530` -> `planner.rs:104-107`, `fill_range` `planner.rs:155-166` | product |
| `stream_frames` with `from`/`to` **omitted** (`{}`, `Option`, `lib.rs:17-21`) | c->s | none: TS, WASM and native always send both | `lab/window-harness/src/bin/ask_during_fill.rs:44`, `fill_load.rs:110`, `lab/disk-access-bench/src/bin/server_ab.rs:409-414` | `planner.rs:157-158` (`unwrap_or`) | **lab** |
| `end_stream` | c->s | none: no caller of `endStream()` in `downloader.js`, `consumer.js`, `client/view*/` (grep: 0 hits) | contract `client/contract/clauses.ts:126-158,372-377`; `lab/proposals/r3_arm.sh:24` (the radio wake before *Lossless*); server tests | `server.rs:531` -> `planner.rs:103,118` | **lab** (the wake) + test |
| `end_session` | c->s | none (TS `wire.ts` has no such op) | `lab/window-harness/src/client.rs:232`; server tests `server.rs:694,717,1249` | `server.rs:532` -> `planner.rs:101` | **lab** |
| `frame_error {frame_index, reason}` | s->c | server `link.rs:102-110` (planner refusals `planner.rs:106,110`) | fake `client/contract/fake-transport.ts:119` | TS `frame-session.ts:174-176` (both fields read, `failWaiter`); WS `ws-session.ts:48`; WASM `session.rs:514`; native `transport.rs:137` | product |
| `frame_error` sent c->s | c->s | none | none | `server.rs:533`: parsed and skipped | none (a tolerance, 1 line) |
| `MAX_FOD_LEN` 64 KiB / len 0 | both | `check_fod_len` `lib.rs:33-45` | — | server `wire.rs:39`, WS `websocket.rs:154-155`; native `transport.rs:~173`; TS control reader does **not** check (`session.ts:112-118`) | product (guard) |

Codec helpers: Rust `decode_fod_msg` (`lib.rs:57`) is read by WASM `session.rs:397` (product); TS `decodeFodMsg`
(`wire.ts:21-25`) is read only by `client/contract/fake-transport.ts:202` (**test**); TS `decodeFodBody`/`encodeFodMsg` product.

## 2. The envelope (each media uni stream; over the WebSocket, binary messages joined)

Defined `common/frame-envelope/src/lib.rs:1-42`; written `server/src/transport/link.rs:68` (`frame_head`), WS
`websocket.rs:53-61` (head, then codestream every 64 KiB, `CHUNK` `websocket.rs:35`).

| field | read by | verdict |
| --- | --- | --- |
| `envelope_len` (4B BE, counts index + codestream) | TS `frame-session.ts:331,334,365-367` (bounds, truncation, body size); WASM `session.rs:220` via `frame_envelope::envelope_len`; native `transport.rs:157` | product |
| `display_index` (4B BE) | TS `frame-session.ts:333,366` (routes to waiter/fill, names a loss); WASM `session.rs:226,234`; native `transport.rs:158` | product |
| codestream | decoders (out of this area) | product |
| `MAX_FRAME_LEN` 64 MiB | TS `wire.ts:33` copy; Rust `lib.rs:8`, used `envelope_len`; server `frame_store.rs:281` refuses a bigger frame at open | product (guard) |
| `unwrap` | WASM `session.rs:239`; lab harnesses | product |

## 3. Streams, ALPNs, datagrams, closes

| item | where | sent / set by | read by | verdict |
| --- | --- | --- | --- | --- |
| control bidi (client opens) | `server.rs:373,380` | TS `session.ts:40`; WASM `session.rs:~540` | server `read_asks` `server.rs:521` | product |
| one uni per frame, asks ranked above fills | `link.rs:46-51,128-140` | server | TS `session.ts:67-77`; WASM `session.rs:484-`; native `transport.rs:111` | product |
| client STOP_SENDING on a bad envelope | TS `frame-session.ts:227`; WASM | clients | server `link.rs:~134` (`write_frame` -> `Stopped`, frame counted, session goes on) | product |
| a uni read as a *sequence* of envelopes | TS `frame-session.ts:211-222`; WASM `session.rs:270-`; native `transport.rs:115-129` | — | the loop's 2nd turn never runs over QUIC since 2026-12-11 (one frame a stream); TS needs it for the WebSocket | product (WS) |
| ALPN `h3` (WebTransport) | wtransport default `server.rs:286` | browsers | `server.rs:339` | product |
| ALPN `wt-pacs-probe` | `server.rs:81,287,328-331` | `series-probe` (deploy healthcheck `deploy/compose.yml:32`, `compose.host.yml:12,18`) | server closes at handshake | product |
| ALPN `wt-pacs/1`, `--raw-quic` | `server.rs:63-65,78,288-290,332-338,391-409`; `link.rs:35-44,158,167,176` | native `transport.rs:16`; `lab/loopback-relay/run.sh:27`; `lab/switch-client/*`; `client/paint/window.mjs:142` (native window check); server tests | — ; `deploy/README.md:280`: "nothing here passes" it | **lab** (native only) |
| datagrams | quinn defaults, no code | nobody | nobody (`WIRE.md:455`) | none, but no code to remove |
| series refusal close, codes 1-5 + reason | `series_tree.rs:45-66`; QUIC `server.rs:352`; WS 4000+code `websocket.rs:135,166` | server | TS `closedReasonOf` `frame-session.ts:54-58`, WS `ws-session.ts:52,72-74`, WASM `session.rs:688-699`: **printed only**, no client branches on the code; over WebTransport the code never reaches a browser (`WIRE.md:343-348`, measured). Server branches on it for log level `server.rs:424-431` | product (message + log); the per-code "the client should" column of `WIRE.md:329-335` is implemented by no client |
| code 3 `series changed` | `series_tree.rs` via `?digest=` | no client sends `?digest=` (grep: 0 in client/, lab/) | — | already covered (removing unused code) |
| `STOPPING` 0x100 at shutdown | `server.rs:75,150` | server | printed only (`session closed (code 256)`), not delivered to a browser over WT | product (no reader branches; a close needs a code) |
| origin 403 | `origin.rs`; `server.rs:340-343`; `websocket.rs:142-147` | server | the page cannot read it (`WIRE.md:301-306`); operator log | product (guard) |
| admission refuse / retry | `server.rs:129-137`; `websocket.rs:113-116`; `admission.rs` | server | client sees a failed dial; downloader re-dials `downloader.js:666-671` | product (guard) |
| WS binary from client -> end; ping/pong | `websocket.rs:200-211` | — | — | product (guard) |
| WS keep-alive 20 s + 4x5 s; handshake 10 s | `websocket.rs:38-44` | server | kernel | product |

## 4. URL and query parameters the server reads

| item | where read | sent by (product) | sent by (lab/test only) | verdict |
| --- | --- | --- | --- | --- |
| path `/<Study>/<Series>` (`--root`) | `server.rs:223-224`, `SeriesName::parse` | `scripts/series-root.sh:24-25` writes `wt_url`/`ws_url` `/id/<coded>`; deploy `server-start.sh:22-27` | — | product |
| path under `--series` | not read (`server.rs:220`) | deploy one-series mode `server-start.sh:30-34` | — | product |
| `?ask=fill:A-B` | `server.rs:463-467` (QUIC `:358`, WS `websocket.rs:171`) | TS `frame-session.ts:439-441`; WASM `session.rs:443-445` | lab `cold_fill.rs:110`, `first_ask.rs:162` | product (measured −1.13 RTT, `docs/ARCHITECTURE.md:1494-1497`) |
| `?ask=frame:N` | `server.rs:458-462` | **none** (grep `ask=frame`: server tests `server.rs:1315,1322-1323,1777,1828` and docs only) | tests | **test** |
| `--opening-ask false` | `server.rs:57-59,172,194,358`; `websocket.rs:171` | nobody passes `false`; lab passes the default `true`: `lab/page-open/run.mjs:197`, `lab/scripts/first_ask_cells.sh:211,226,255,256`. With `false` the product client arms a fill the server never sends (`ARCHITECTURE.md:1497-1499`) | — | **none** (a switch that only breaks the shipped client) |
| `?digest=` | `server.rs:225` | none | none | already covered (removing unused code) |

## 5. Server banner (stdout, `server/src/transport/banner.rs:11-44`) — operator/harness interface, not a wire field

`wt_url=` read by `lab/admission/cell.sh:18`, `client/paint/window.mjs:143`, many lab scripts; `cert_sha256=` by
`lab/faultbench/run.py:69`; `transport=` by `client/viewer/check.mjs:545`, `finger-check.mjs:57`; `read_ring=`,
`read_fast_path=` by `lab/disk-access-bench/ring_coop_ab.py:124`. `ws_url=`: no script reads the server's line
(`lab/loopback-relay/run.sh:43-45` reads the relay's own, `lab/loopback-relay/src/main.rs:47`); a human reads it.
`series=`, `frames=`, `root=`, `bind=`, `telemetry=`: *not checked* one by one. No candidate here.

## 6. HTTP routes the page fetches (deploy nginx `deploy/nginx/wt-pacs.conf.template:72-112`; dev `server/dev-server.py:56-76`)

| route | deploy | dev-server | fetched by | verdict |
| --- | --- | --- | --- | --- |
| `/` -> `viewer/index.html` or `list.html` | `:72-76` | `:59-62` | browser | product |
| `/client/…` | `:77` | `SERVED` `:19` | page | product |
| `/series/metadata`, `/wt/dev-transport.json` | `:80-87` | `:69-72` | `client/viewer/head.js:9,15,30` | product |
| `/series/<id>/metadata`, `/wt/<id>/dev-transport.json` | `:89-104` | `:36,67-68,180` | `head.js:10`, `pair.js:17,50`, `viewer.js:363` | product |
| `/series/<id>-level/…` (`--level-metadata/-transport`) | none | `:184` | `pair.js:49` (delivery `level`) | product switch, deploy serves none (owner's switch: the complexity summary "Level delivery") |
| `/series/index.json` | `:106-108` | `:65-66` | `client/viewer/list.js:106` | product |
| `/visit-report` POST | none: the series server on TCP 4433 (`server/src/transport/websocket.rs:198-218`) | none | `client/viewer/telemetry.js:136` via `reports_url` | product |
| `/id/…` WebSocket tunnel | `websocket.conf:2-15` | — | `ws-session.ts:27-29` via `ws_url` | product |
| `/lab/…` | `:79` (dev image only) | `SERVED` | `head.js:12` (`/lab/viewer/levers.js`, lab params) | lab (1 line; keeps the dev image's levers) |
| `/harness`, `/harness/…` -> `/lab/harness/…` | none | `:73-75` | `README.md:107,117,121`; `lab/harness/cellcheck.sh` (*not checked* which form) | **lab**, an alias of `/lab/harness/` which `SERVED` already serves |

Transport file fields (`deploy/server-start.sh:31-32`, `scripts/series-root.sh:24-25`, `server/scripts/gen_dev_cert.sh:42-43`):
`wt_url`, `cert_sha256` read by `downloader.js:824`, `viewer.js:346-371`, `dial-link.js:47-50`, `list.js:90-92`; `ws_url`
by `downloader.js:824`, `viewer.js:346,366`; `client` by `head.js:39`, `list.js:90`, `viewer.js:210,448`. All **product**.

## 7. The session seam (the client end of the wire, `docs/CLIENTS.md` §The seam)

| member | product reader | verdict |
| --- | --- | --- |
| `connect`, `requestFrame(onHead)`, `fillFrames`, `releaseWireBuffer`, `close` | `downloader.js:521,586,287,775,622,842` | product |
| `stats().closed/lastByteAt/mediaReads` | `downloader.js:301,352,463,599` | product |
| `stats().inFlight` (TS `frame-session.ts:285`, WASM `session.rs:681`) | none; `client/contract/clauses.ts:303-313,343` only (`lab/harness/index.html:77` reads the *consumer's* `inFlight`) | **test** |
| `endStream()` (TS `frame-session.ts:277-280`, WASM `lib.rs:56-59`, `session.rs:661-669`) | none (see §1); `docs/CLIENTS.md:174` still says "the downloader's `.catch` on it" — stale | **lab** (the wake) + test |
| `link()` (`session.ts:92-95`) | `downloader.js:943` (telemetry panel) | product |

## MERGE list

| pair | evidence | verdict |
| --- | --- | --- |
| `?ask=fill:A-B` and `stream_frames {from,to}`: one fill, two encodings | measured −1.13 RTT to a fill's first frame, −1.52 at 4x (`docs/ARCHITECTURE.md:1494-1497`) | keep both |
| `?ask=frame:N` and `request_frame` | the URL form has no sender (§4) | **merge: drop the URL form** (C3) |
| `end_session` and the four goodbyes (close, FIN, STOP_SENDING, WS Close) | `WIRE.md:24-26`: "No client sends `end_session`"; all end INFO at `server.rs:415-418` | **merge: drop `end_session`** (C1) |
| `end_stream` and "any message ends a fill" (`planner.rs:98-100`) | a no-op message only the radio wake before *Lossless* needs (`docs/client/evidence/wake-before-lossless.md:17-18,37-38`) | merge once the wake is decided (C2) |
| `envelope_len` and the uni stream's FIN | derivable over QUIC (one frame a stream since 2026-12-11), not over the WebSocket's one ordered stream (`websocket.rs:53-61`) | keep: one envelope for both carriers |
| `ws_url` (transport file) and `wt_url` with `wss:` | `ws-session.ts:27` derives it when absent; needed when nginx tunnels on 443 (`deploy/README.md:194`) | keep |
| one `FodMsg` enum for both directions | server skips a client `frame_error` (`server.rs:533`); native errors on a server ask (`transport.rs:138`) | keep: a split adds a type for one line |
| codes 1-5 vs one "refused" | no client branches on the code (§3); server uses it for INFO/WARN (`server.rs:424-431`) and the page prints it | keep (log split), note the doc's "should" column is unimplemented |
| `/harness/x` and `/lab/harness/x` (dev-server) | `dev-server.py:73-75` rewrites one to the other; `SERVED` has `lab` (`:19`) | **merge** (C7) |

## CANDIDATES

| # | item, verdict | lines that would go (estimate) | kinds gone | a reader loses | fix-row sketch |
| --- | --- | --- | --- | --- | --- |
| C1 | `end_session` (lab) | `common/fod/src/lib.rs:24,140`; `server.rs:532`; `planner.rs:9,15,101`; tests `planner.rs:243-252`, part of `440-451`; `server.rs:694,717-720` (swap for `drop(tx)`), `1240-1261` (send a Close instead); `lab/window-harness/src/client.rs:232` -> `connection.close`. ~6 product, ~25 test | 1 message | nothing: no product client sends it; an old one would now end as WARN (malformed) instead of INFO | "Drop `end_session` from the wire: every client already ends by closing" |
| C2 | `end_stream` / `endStream()` (lab wake + test) | `wire.ts:6`; `frame-session.ts:277-280`; `ts/dist/session.js:210-213`; WASM `lib.rs:56-59`, `session.rs:661-669`; `lib.rs:23`; `server.rs:531`; `planner.rs:14,103,118`; `client/telemetry/parse.ts:39-40`; tests `server.rs:2804-2841`, `planner.rs:223-231,349-361`, `clauses.ts:126-158,372-377`, ~12 `endStream` stubs in `downloader.test.mjs`. ~25 product, ~90 test | 1 message, 1 seam method | nothing today; **but** it is the radio wake (`lab/proposals/r3_arm.sh:24`), whose phone run is open (`wake-before-lossless.md:50-57`): a candidate only once the wake is decided or given another no-op | "After the wake's phone run: drop `end_stream` and `endStream()`; fix CLIENTS.md:29,56,174" |
| C3 | `?ask=frame:N` (test) | `server.rs:458-462` (5) and its doc line `:57,454`; tests `server.rs:1315,1322-1323` and the two `?ask=frame:3` loops `:1777,1828` move to `fill:3-3`. ~5 product, ~4 test | 1 URL form | nothing: no client builds it | "The opening ask is a fill only: drop `ask=frame:N`" |
| C4 | `--opening-ask` flag (none) | `server.rs:57-59,172,194`, `.then(...)` at `:358` and `websocket.rs:171`; test fixtures `server.rs:602,623,804`; lab args `lab/page-open/run.mjs:196-197`, `first_ask_cells.sh:211,226,255,256`. ~8 product | 1 flag | nothing: `false` only strands the shipped client's opening fill (`ARCHITECTURE.md:1497-1499`) | "Always honour `?ask=`; drop `--opening-ask`" |
| C5 | `stream_frames` with omitted ends (lab) | `lib.rs:17-21` (`Option` + serde attrs -> `u32`); `planner.rs:13,155-158`; `server.rs:530`; opening ask `server.rs:465`; ~12 `from: None/to: None` in server tests; 3 lab harnesses ask `0..=frames-1` (they would need the count: banner `frames=`). ~8 product | the `{}` form | nothing: every product client sends both ends | "Make `from`/`to` required on `stream_frames`" |
| C6 | raw QUIC `wt-pacs/1`, `--raw-quic` (lab: the paused native client) | `server.rs:63-65,77-78,288-290,332-338,391-409`; `link.rs:35-44,158,167,176` (enums collapse to wtransport types). ~40 product; tests `server.rs:964-1035`, and the migration tests `paths_across_a_move` `:1105-` and `:1978-` dial raw QUIC and would need a WebTransport client (~120, *not counted exactly*) | 1 ALPN, 1 protocol path | nothing for a page (`deploy/README.md:280`); the native client and `lab/switch-client`, `lab/loopback-relay`, `client/paint/window.mjs` lose their server path unless it moves behind `lab-levers`. Owner's call: the native client is paused, not dropped | "Move `--raw-quic` behind `lab-levers` (or remove with the native client)"; related to the complexity summary item 5 (native steps in the gate), the wire path itself is new |
| C7 | dev-server `/harness` alias (lab) | `server/dev-server.py:73-75` (3); `README.md:107,117,121` links -> `/lab/harness/` | 1 route | nothing: `/lab/harness/…` is already served | "Drop the `/harness` alias; link `/lab/harness/`" |
| C8 | TS `decodeFodMsg` (test) | `wire.ts:20-25` (6) -> into `client/contract/fake-transport.ts` | — | nothing | "Move `decodeFodMsg` into the contract fake" |
| C9 | `stats().inFlight` (test) | `frame-session.ts:285`; WASM `session.rs:681`; clause `reportsStats` `clauses.ts:300-314` | 1 seam field | nothing: the downloader never reads it | "Drop `inFlight` from the session's stats and its clause" |

Not candidates (product, kept): `request_frame`, `stream_frames`, `frame_error` and both its fields, the envelope's two
fields, ask-over-fill ranking, `wt-pacs-probe`, codes 1-5, `STOPPING`, origin/admission guards, the WebSocket mapping
(`--websocket` is on in `deploy/compose.yml:21`, `compose.host.yml:8,16`), every page route in §6 except C7 and `/lab/`.

## Already covered (not candidates here)

* `?digest=` and refusal code 3's only trigger — removing unused code, PR 639 ("server `?digest=` refused").
* Planner `served` set / `fill_resumes` (`planner.rs:44,57,70-73`), link `stall_left` and `cwnd_ahead` (`link.rs:22-25`),
  tile-name advice (`server.rs:175`) — moving the lab's code out of the product, PR 637; also the complexity summary item 3.
* The QUIC-or-WebSocket race `client/transport/ts/race-session.ts:1-40` — the complexity summary item 8 (removed since, `baf90804f`).
* Tile slots / `Next::Tiles` named upcoming frames — the complexity summary item 9.
* `cubic-restart` (`restart.rs`), `bbr-bound` (`loss_bound.rs`) — the complexity summary item 6.
* `readMin` (BYOB) — the complexity summary "smaller open questions".
* Two sessions for lossy + exact — the *one downloader* question, not proposed.

Count: **9 candidates** (C1-C9), of which C2 waits on the wake and C6 is the owner's call on the native client.
