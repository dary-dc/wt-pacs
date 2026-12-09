# V0 inventory, 2026-12-05

Three read-only inventories made for Amendment 22 by the coordinating session's agents, read at `origin/main` `ab2cc0fb0`,
`origin/claude/release-2026-12-04` `abc59e2c7` and `origin/claude/work-ledger`. Nothing was run for them; every line is read from
the files cited. Labels: *measured*, *derived*, *theory* as their sources give them. A row that uses a line checks it at its source first.

## 1. Transport

**Decided** (one line each): WebTransport is the one wire; one shared media stream, one envelope a frame, asks on a control stream
(`docs/transport/design.md` §Decided, `docs/adr/stream-shape.md`). The client orders; an ask ends the running fill (`docs/design/wire.md`
§2, `docs/adr/reject-server-ordering.md`). The opening ask rides the session URL (`ARCHITECTURE.md` §The opening ask). Controller
`cubic-restart`, `bbr`/`bbr-bound` opt-in; initial window quinn's 12 000 B; flow windows quinn's; GSO capped at 24; one endpoint. The
WebSocket is built, off by default (`?client=ws`). Chrome does no migration and no 0-RTT (0 PSKs in 216 dials): every handover is a cold
re-dial. A dead session is detected by byte silence (`stallMs` 3 s, `dialMs` 5 s, `tries` 5). The exact frame pauses the background
download (Amendment 12; *corrected 2026-12-06 by TRANSPORT-LINE*: decided, not built in any release; an off switch on `claude/exact-levers`). ~~**There is no transport line file**: transport sits in `docs/lines/codecs.md` and `client.md`.~~ *2026-12-06:* `docs/lines/transport.md` on `claude/transport-line`.

**Open or provisional**:

| # | question | evidence so far | decides it | where |
| --- | --- | --- | --- | --- |
| T1 | `bbr` withdrawn, `bbr-bound` retired? | relay: BBR fills in 0.11-0.12 of Cubic's time at 1 % random loss (*measured*); one phone, home Wi-Fi: loss congestive, `cubic-restart` won 9 of 10 pairs (*measured*) | the loss mix on real links; protocol on `claude/design-congestion-controller` | phone, real link, host |
| T2 | initial window 12 000 or 38 400 B; `--initial-rtt-ms` | -28 to -33 % on the first ask (*measured*, relay); EXACT-LEVERS: no lever free, a trade at an 800 ms queue | real loaded RTTs (*2026-12-06, CELL-PROFILES*: five relay forms from published measurements, loaded round trips 0.44-1.85 s, read back on the relay, `claude/cell-profiles:docs/transport/link-profiles.md` §5; IW-REAL-RTT runs T2 on them; CELL-PROFILES-REVIEW: no blocker, usable as they are with a relay restart per run on `lte-trace`; *2026-12-06, IW-REAL-RTT*, measured, relay, quinn client: fresh first ask 38 400 B -25 to -34 % (-15 % at 7 Mbit/s); with the opening ask 0 to -5 % and +22 % on `lte-trace` 250 kB (1/14 wins); `--initial-rtt-ms` no effect; `claude/cell-profiles:docs/transport/evidence/initial-window-real-rtt.md`) | relay, then a real link |
| T3 | how an ask waits behind a fill (the window's O4) | nothing: up to 6 MiB, 2.8 s at 18 Mbit/s (*derived*); a send cap following the congestion window: ask x0.32-0.90, fill +45 ms (*measured*); ranked streams: PR 473 x1.06-1.12 slower, unexplained (*corrected 2026-12-06 by TRANSPORT-LINE*: jumps x0.15-0.58 on LTE and LOSS; slower only in the fill after a jump on deep queues, x1.06-1.07, and seven cells x1.06-1.12 with a 6 MiB send window; ~7.8 % more packets after a jump, unexplained; PR 473 §Fix) | the relay; a wire change is the owner's (Amendment 10) | cloud |
| T4 | the window's kept part on by default | v0 far jump waited x3.51 (emulated LTE), x4.59 (lossy) (WINDOW-V0-TIMED) | after T3; the phone's quota unmeasured | cloud, then phone |
| T5 | the exact frame's path, A (two sessions) or C (one, the exact frame first) | C's floor x0.15-0.49 of A's during a download (*derived*, `dbts_b1`) | EXACT-RACE-C, EXACT-RACE-RUN (queued) | cloud |
| T6 | the WebSocket as default, fallback or race | ties at 90 Mbit/s and 2 ms (*corrected 2026-12-06 by TRANSPORT-LINE*: fill and scroll; the first picture not conclusive there, WS-VS-WT-CELLS); at 1 % loss first picture ties, fill inconclusive (*measured*, relay capped at 100 Mbit/s); *2026-12-08, the lab host, from GitHub-hosted runners (TRANSPORT-HOST-RESULTS)*: the WebSocket and both WebTransport clients reach the host and deliver `usb_cine` whole and exact at 114-197 ms, the WebSocket's fill no slower on these clean datacenter paths (*measured*, three checks a cell, a reading, not a comparison) | cell T of the mobile round, now the cellular sitting's (PHONE-HOST-CELLS); a field rate of UDP failures | phone on the lab host |
| T7 | host networking in the deploy | *theory* (rootless publish drops at the tap, read as congestion); *2026-12-08, HOST-T7-PUBLISH, reviewed*: rootful publish against host networking from off the host, 54 of 54 checks exact, the one matched pair a tie (fill 2 768 against 2 770 ms, 114 ms, `usb_cine`), no cost detectable at that rate (*measured*; `docs/transport/network-mode.md` §7 on `claude/transport-host-results`) | network-mode.md §6's check with rootless publish, tap drops counted | a host running rootless podman (the lab host runs rootful Docker only); none if rootless is never the deploy |
| T8 | survival on a device: handover, screen lock, idle radio, 3 s / 5 s on a phone, recovery after a long outage | relay cells (*measured*); Chromium's 5-minute memory of failed dials (*theory*, source read); LOSSLESS-BACK's fix | a device trace | phone, real link |
| T9 | WebKit: does Safari negotiate, the iOS stall after 16 MB, `recycleAtBytes` | none run | a device | iPhone or Mac (availability unknown) |
| T10 | the open path: `claude/open-dial-first` (PR 491, dial ~0.9-1 RTT earlier) and `claude/list-preload` (PR 492, first visit -2.8 RTT, 434 KB each list visit; *corrected 2026-12-06 by TRANSPORT-LINE*: on a list visit with an empty cache) | *measured*, synthetic study, no loss | the owner (data cost on cellular) | — |
| T11 | which delivery on which link | crossovers 77, 97, 357 Mbit/s on the phone, P1-P8 (*derived*, `delivery.md` §Open) | real links | phone |

**The rows that own each** (added 2026-12-06 by TRANSPORT-LINE; `docs/lines/transport.md` points here, row names staying in the
ledger): T1 CC-REAL-LINK (local), LINK-RECORD; T2 CELL-PROFILES, IW-REAL-RTT (EXACT-LEVERS done); T3 ASK-BOUND; T4 MODES-ONE,
MODES-ONE-RUN; T5 EXACT-RACE-C, EXACT-RACE-RUN; T6 MOBILE-ROUND-RUN (local), UDP-PORT-REACH, LINK-RECORD; T7 HOSTNET-CHECK (local);
T8 SURVIVAL-DEVICE-PROTOCOL (LOSSLESS-BACK-M2 for the outage); T9 WEBKIT-CHECK (local); T10 the owner (PRs 491, 492);
T11 MOBILE-ROUND-RUN (local), LINK-RECORD. Gaps: admission ENDPOINT-ADMISSION; the ports UDP-PORT-REACH; cellular forms
CELL-PROFILES; telemetry for a real link LINK-RECORD. **No row**: goodput at run time, several series on one link, ECN, a
data-use policy, a mobile NAT keeping the address, recovery under reordering (the qlog cell).

**Gaps**: no host (DEMO-DEPLOY on hold), which blocks T1, T2's confirmation, T6, T7, T8, T11. *2026-12-08 (TRANSPORT-HOST-RESULTS)*: the
lab host is up and reached from off the host on UDP 4433, 4434 and the WebSocket, every frame exact; T7 answered for rootful publish only;
T1, T2's confirmation, T6, T8 and T11 now wait for a phone on a real link against it (the cellular sitting), not for a host. What exists for a realistic link:
`release_round.sh mobile HOST` on `claude/device-round-mobile` (cells D, T, J; dry-run only), `scripts/demo-network.py`,
`link_impair.py` (100 Mbit/s, 0.4 ms floor), `lab/session-survival`; netem needs sudo (the owner). Not covered by any row:
telemetry to judge a real link (Chromium has no WebTransport `getStats`; the visit report has no RTT or loss; mentioned at
`transport-conclusions.md` §9.2, `docs/adr/telemetry-in-production.md`); goodput measured at run time to size the window (window.md);
server ports 4433/4434 against UDP 443 on restrictive networks (in no doc; *2026-12-06, UDP-PORT-REACH*: UDP 443 and the WebSocket on TCP 443 through nginx recommended, provisional, `docs/queue/UDP-PORT-REACH.md`; *reviewed 2026-12-07*: two blockers, the host-mode TCP 443 collision and "443 never worse" a trade, fix owed, `UDP-PORT-REACH-REVIEW.md`; *fixed 2026-12-07*: published mode needs no server change, host mode a WebSocket port flag or no WebSocket, 443 against 4433 a trade decided after T6 or a trial, `UDP-PORT-REACH.md` §Correction); cellular link profiles (jitter, uplink, trace replay;
§9.4); carrier NAT (§9.3); loss recovery under reordering (a qlog cell owed, §9.4); admission and overload (§9.9); several series
sharing the link; ECN; a data-use policy on metered links (`docs/adr/asking-policy.md`).

## 2. The client's APIs, and simplification candidates

**View API** (page to view worker): `client/view/view.js` `View`: `boot`, `connect`, `connectExact`, `show(i)`, `exact()`, `setDisplay`,
`resize`; calls `repaint`, `valueAt`, `metrics`, `strip`; cine `play`, `tick`, `pause`, `cine`; lab `ledger`, `check`; `close`. Events:
`renderer`, `progress`, `shown`, `withheld`, `waiting`, `failed{scope}`. Inside: `controller.js` `Controller`, `store.js` `FrameStore`,
`client/paint/paint-worker.js`.
**Downloader API**: `client/transport/consumer.js` `DownloaderClient` (`connect`, `requestFrame`, `fill`, `want`, `cancel`, `stats`,
`metrics`, `check`, `close`); `client/transport/downloader.js` (959 lines, ~45 module-level variables), in: `link`, `start`, `dial`,
`ask`, `fill`, `want`, `check`, `metrics`, `ack`, `undelivered`, `cancel`, `close`; out: `started`, `pixel-port`, `frame`, `failed`,
`cancelled`, `kept`, `cached`, `uncached`, `metrics`, `resumed`, `recycled`, `closed`. The product drives the view's downloader with
`want`, `ack`, `check`, `metrics`, `close` only, and the exact downloader with `ask` only; `fill` and `cancel` are called by
`lab/viewer/check-view.js` and tests only.

**Docs against code**: `docs/design/client.md` §1 lists `View.optimal()` (absent) and the controller "on the page or the view
worker" (the page view is gone). `docs/client/design.md` says both views are built, the cine clock lab-only (it runs on the view
worker), the exact frame "held beside the store" (it replaces the slice), and a "credits K" rule absent from the code.
`ARCHITECTURE.md` §Messages lists 7 + 4 messages (the code has 12 + 12); its flows are drawn at `9be698166` with page-view paths.

**Size** (product / tests, rough): transport ~1 340 / ~1 900; ts sessions ~700; WASM session ~860; view ~1 030 / ~1 800; viewer ~830;
decode ~735 / ~1 100; paint ~480; `client/contract` ~4 490. Server ~3 500 product of 8 271; `client/native` ~2 310; ingest receiver
~3 400; carrier ~1 650.

**Candidates** (verdicts are the inventory's reading, not decisions):

| # | candidate | why it exists | verdict |
| --- | --- | --- | --- |
| 1 | two downloaders (`connectExact`) | `0f082c872` (11-09); kept 12-03/04 | the race decides (T5) |
| 2 | `fill`/`cancel` and the generation counter (~15 sites, `cancelled`, the consumer's `#gen`/`#cancels`) | no product caller | likely removable |
| 3 | `DownloaderClient`'s own-Worker mode | lab and tests | worth questioning |
| 4 | lab switches in product modules: `startOnNeed`, `recycleAtBytes`, `readMin`, `survival` overrides, `cfg.transport`; `View`'s `lab{watch,settle,check}`, `ledger`/`check`/`cine`/`tick`; the view worker's `check` importing any URL | measurements | worth questioning |
| 5 | `?opts` spread over the product config; `?window=v0`; `?delivery=` | the beta; delivery.md §1 | a typed config before V0 |
| 6 | the page computes the first want and dials | +24 to +54 ms boot (`view-worker-start.md`) | likely justified |
| 7 | three transport clients (TS, WS/race, WASM) | `docs/CLIENTS.md`; the race opt-in | worth questioning (owner) |
| 8 | `client/native` in `default-members`; `wt-pacs/1` ALPN | native paused 11-15 | worth questioning (PR450-OPEN-POINTS F1, F2) |
| 9 | server controllers: cubic, bbr, bbr-bound, cubic-restart, cubic-classify (lab) | `transport-conclusions.md` | after T1 |
| 10 | `--stream-mode per-frame` | the owner, 10-03 (`docs/adr/stream-shape.md`) | justified until head-of-line blocking is measured on loss |
| 11 | two disk readers, pool and io_uring | `docs/adr/disk-access.md` §1 | likely justified |
| 12 | lab code compiled into the server (`lab_frame_cache.rs`, `lab_levers.rs`, 28 `record::` sites behind `telemetry`); client `boot` stamps in 4 files | measurements | worth questioning |

**Reading path** for the owner: `docs/design/client.md` §1-2; `client/view/view.js`; `view-worker.js` INTENTS and CALLS;
`controller.js` `show`/`want`/`#fetchExact`; `store.js` `want`/`link`; `consumer.js`; `downloader.js` `command` and `serveWant`;
`docs/queue/EXACT-PATH-OPTIONS/page.md` §1-2; `server/README.md` §Start-up, §One session, §The loop, then `server.rs`, `planner.rs`,
`read_path.rs`.

## 3. Ultrasound AV1 and element playback

**Naming**: "native" already names the native app client (`client/native`, `docs/lines/native.md`). The browser's `<video>`
decoding and drawing the view is called **element playback** here; the glossary gets it before any row builds.

**Exists**: `docs/av1/` warns "Every ultrasound number in this file is provisional". `docs/lines/codecs.md` holds 2026-11-02
"hardware decode only through WebCodecs" and 2026-11-10 "the browser decodes the OQ view through WebCodecs": Amendment 22 changes
them. The ultrasound view is provisionally Q 8 G 8; the cine runs on the view worker's clock (`client/view/clock.js`); no path is
specific to ultrasound. Colour has no view (both ingest writers refuse it); COLOUR-PIXELS (*measured*, 182 of 979 clips) found none
grey in truth. Hardware decode on one phone (`docs/decode/hardware.md` §19, `claude/hardware-table`, one Galaxy S23, Chrome 157,
256x256 only, *measured*): grey 4:0:0 configures, then fails at flush; 8-bit 4:2:0 full range neutral chroma returns `RGBA`,
65 536 of 65 536 exact; 10-bit off by one on 30-75 % of samples; first hardware decode 36-46 ms, then 5.5-8.3; software 2-8 ms. The
product asks `prefer-software` (`av1-webcodecs.js:85`). The element: *theory* only (`docs/video-containers/` hardware-decode.md §4,
guide.md §8): it never hands back samples; Chrome turned 483 grey levels into 187 (*measured*); Firefox skips monochrome AV1;
Safari plays AV1 only with AV1 hardware; `lab/containers/browser_probe.html` on `claude/reviews-2026-11-28`. Fixtures
(`docs/FIXTURES.md`): `us_cine_smoke` 3 placeholder frames; `usb_cine`/`usb_cine_long` (64/515 frames, 512², 25 fps) and
`usb_cine_rgb` lossy-sourced; `uscine_crc1`-`3` the only sound clips (21-28 frames, 552x421, 32 fps, grey liver), unused; no sound
breast cine, no ABUS. US-CLIP-CELLS never ran.

**Open for ultrasound**: Q and G (G 16 gains ~23 % on the sound sweeps); 4:2:0 or 4:4:4 (the element forces 4:2:0 Main, *theory*);
the container; seeking, stepping, the loop in the element; generation loss (997 of 1 000 archive clips already lossy); the exact
frame's label for a lossy-sourced clip.

**The element** (sources quoted verbatim): MSE byte streams "ISO BMFF … video/mp4" and "WebM … video/webm"
(https://www.w3.org/TR/mse-byte-stream-format-registry/); AV1 in MP4 is `av01`/`av1C` (`docs/video-containers/iso-bmff.md`); frames
from WebTransport become fragments (`moof`+`mdat`) for `appendBuffer` (*theory*); MSE in a dedicated worker, "attachment of a
dedicated worker MediaSource object … via srcObject" (https://w3c.github.io/media-source/); iPhone has `ManagedMediaSource` from
Safari 17.1, needing an AirPlay alternative or `disableRemotePlayback`
(https://webkit.org/blog/14735/webkit-features-in-safari-17-1/), with "active buffered media cleanup". `fastSeek` is "trading
precision for speed" (https://html.spec.whatwg.org/multipage/media.html); exact steps set `currentTime`, decoding from the key frame
(*theory*: cost grows with G); `requestVideoFrameCallback` is "best effort", `presentedFrames` shows missed frames
(https://wicg.github.io/video-rvfc/). `powerEfficient` is "left to the user agent" (https://w3c.github.io/media-capabilities/):
not proof of hardware; logcat is. **Lost**: the samples (no digest of the painted frame; `VideoFrame(video)` is RGB only), our
paint (window/level becomes an 8-bit filter), the colour conversion (the engine's), exact values on screen; the overlay and
measurements move to a canvas over the video. The exact frame on request can only replace the video while paused (*theory*).

**Standards**: AV1 has no DICOM transfer syntax; the PS3.6 registry stops at HEVC Main 10 `1.2.840.10008.1.2.4.108`
(https://dicom.nema.org/medical/dicom/current/output/chtml/part06/chapter_A.html); DICOM HEVC requires "Photometric Interpretation
(0028,0004) shall be YBR_PARTIAL_420" (PS3.5 §8.2.11). PS3.14 "does not specify functions for display of color images"
(https://dicom.nema.org/medical/dicom/current/output/chtml/part14/chapter_1.html). ACR: "only algorithms defined by the DICOM standard
… should be used"; MQSA binds DBT, none found for breast ultrasound (`docs/client/evidence/rules-for-showing-lossy-pictures.md`). FDA's
display guidance "does not apply to displays in handheld or mobile devices" (https://www.fda.gov/media/95527/download).

**A cheaper neighbour**: WebCodecs `prefer-hardware` with 8-bit 4:2:0 reaches the same hardware decoder, came back exact at 256²
on the phone, and keeps our paint and the check for grey (*theory* beyond 256²). Element playback is the direction (the product
owner); this is measured beside it, not instead of it.
