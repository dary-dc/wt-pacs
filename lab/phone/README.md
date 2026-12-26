# The phone run's tools

For [`docs/devices.md`](../../docs/devices.md) §7, the demo's phone run; not part of the demo or the product. Both load
only through the viewer's lab gate (`client/viewer/head.js` → [`../viewer/levers.js`](../viewer/levers.js)), so a host
that does not serve `lab/` (the web image) refuses them, and a page without their parameters is unchanged.

## Which browser DevTools reaches

Every script here that drives a browser over adb names it by its package and attaches only to the DevTools socket that
answers as that package (`devtools.py`'s `forward`, its `/json/version` read for `Android-Package`). The first Chrome
channel started on a device holds the socket `chrome_devtools_remote`, any other one `chrome_devtools_remote_<pid>`, so
the plain name may be the person's own browser. With no package named a phone stops; an emulator takes its own Chrome
(`com.android.chrome`). A script force-stops, clears or sets as debug app only the package it was given. On a phone
whose own Chrome holds anything to keep, the browser under test is a channel installed for the sitting
(`com.chrome.beta`); the commands below write it `$BROWSER`.

## The beacon, `?beacon=<controller>`

The controller the page's servers run (`cubic-restart` or `bbr`), which the page cannot see. Per load it sends, as
JSON records sharing one `load` id:

* `load`, at the fill's end: view, port, controller, the series' `exactSeries` and `lossy`, frame count, frames
  received, the count per route (`routes`), per frame its route, KB on the wire and decode ms (the overlay's three),
  and the fill as §7's Second amendment defines it: `fillFrom`, the downloader's dial just before it builds the
  optimal-quality session's `WebTransport`, to `fillTo`, the last frame stored in the frame map (the controller's
  `received === n`), both on `performance.timeOrigin + performance.now()`, and `fillMs` between them. `statusFillMs`
  is the status line's `fill … ms`, beside it, deciding nothing: it starts at the page's issue, before the downloader
  dials, so it is the longer;
* `label` at each change of the quality label (its class: `optimal`, `asking`, `lossless`, `failed`), `lossless` at each
  press of the **lossless** button, `error` for `window.onerror`, `unhandledrejection` and `console.error`;
* `visibility` with its `event` (`start`, `visibilitychange`, `freeze`, `resume`, `pagehide`) and the page's `state`
  (`document.visibilityState`) then: a load whose page was hidden or frozen is interference, not a failure
  ([`docs/reviews/hidden-page-decode.md`](../../docs/reviews/hidden-page-decode.md)). The record is the page's; a
  freeze is seen only where the browser fires Page Lifecycle's `freeze` event.

Nothing is sent during the fill: records wait for its end, then leave in one `navigator.sendBeacon`; later ones wait
for the page to be hidden (or the runner's flush). The page reads the fill's end through the lab's `finished` hook,
which polls every 20 ms and, after the fill, takes each frame's SHA-256 for the ledger: the same in every arm.

`server/dev-server.py --beacon FILE` (the Second amendment's name) appends each record as one JSON line to FILE; without it the beacon's POST
is refused (404). Two static hosts (8765 and 8766) may append to one file. The records name no address; `port` and
`link` say which origin.

## The runner, `lab/phone/`

The start page `http://<tether address>:8765/lab/phone/` takes the tether's address and the Wi-Fi arm's (the laptop's
wired one), the series' name (for the records), the gap between loads (15 s), the time a fill may take, the load to
start at, and the plan, one load a line: `<tether|wifi> <cubic-restart|bbr> <page|worker> [warm-up]`, or `pause <why>`
to hold the next load. It opens filled with §7's Second amendment: four warm-ups (`page`, one per origin, the links
alternating), then six octets of eight counted loads, the links alternating load by load, the tether first in odd
octets, the tether playing Williams rows 1 2 3 4 1 2 and Wi-Fi 3 4 1 2 3 4; it holds before each of the first three
warm-ups for the device counters. **Blocks** fills in the Amendment's blocks instead, the fallback, holding at each
change of link.

**Start** resolves each load to its full origin, `http://<its link's address>:<8765 cubic-restart | 8766 bbr>`, and
opens the first: the viewer at `<origin>/?overlay=1&view=…&beacon=<controller>&run=<the plan>&at=<k>`, so the step
crosses origins in the URL, and a page at another origin than its step's stops. Per load it waits for the fill's end,
checks §7's rule (every frame received, each through `av1-webcodecs`, no error), then presses **lossless** (the
button the reader presses): *Lossless* within 30 s, and no button left on the lossless slice (*changed 2026-12-03*: it was pressed again for *Optimal quality* within 10 s; a slice asked exact now stays exact). Then the
beacon's records leave with a `verdict`, and after the gap the next load opens, or, before a `pause`, a **Continue**
button. Any failure, or a fill not ended in time, stops the run on that page in red with the reason, recorded in the
beacon; the failed load is not rerun: the start page's *Start at load* takes the next. The green banner shows the
progress.

The runner cannot change the series (the servers' restart). Not run on a phone; `run_test.sh` runs both plans below in
headless Chromium on loopback.

`run_test.sh` (needs `ingest/tools.sh`'s build and its Python): a synthetic 10-bit pair, 64×48, 20 frames, Q 8 G 8, on
four servers and four static hosts (two controllers, two links as 127.0.0.1 and 127.0.0.2, each host its own beacon
file); a four-load plan across both, with a pause, must run whole, each load's records at its own link's address, and
with one exact series' server stopped the run must stop at its first load, say why and name the next.

## The read path, `read-path.sh`

README §The viewer on an Android phone, step 8: on the laptop, each `srv-*` container's read path and its sessions'
rings, from its own log, and SELinux's mode; exit 1 when the servers disagree. `read-path_test.sh` runs it against a
stub `podman`. Not run against a real container under SELinux: that is the phone session's, on the laptop.

## The viewer's cells, `viewer_cells.py`

Cells T, D and J of `docs/phone-rows/round-3-mobile.md` (on `claude/phone-host-cells`, `5c98c4978`) on the
**deployed** viewer, each host's page on its own origin, so no host lists another page's origin (`docs/WIRE.md` §Which
pages may dial) and nothing on a host changes. Two hosts are interleaved inside every pair, so they share one phone,
carrier and hour. The arms use only the product's own parameters: T `client=ws` against the transport file's, D
`delivery=view|exact|level`, J Lossless on frame 0 after the fill or while it runs. Each pair is one open of every arm
on every origin, the arms in turn: each block of as many pairs as the cell has arms puts every arm first once, in an
order `--seed` shuffles a block, and the origins take turns leading each arm's opens (the round's *Order*, so no arm
always follows another); a cell's pairs are best a whole number of blocks. Two warm-ups an origin (`ts` and `ws`, a
jump to 20) lead.

```bash
adb devices                                     # the phone on USB, Chrome open once, Wi-Fi off
python3 lab/phone/viewer_cells.py --package $BROWSER --origin lab=https://$LAB_HOST --origin second=https://$SECOND_HOST \
  --out rows.jsonl --cells T,D,J --pairs 6 [--series ID] [--most-mb 2000] [--wifi]
python3 lab/phone/viewer_cells.py --read rows.jsonl
```

Rerun on the same `--out`, it opens only what has no passing row. A row names each host by its `--origin` name, never
its address. The cells are cellular: the start is refused while the phone's Wi-Fi is on, unless `--wifi`. `--series`
is needed on a host of several series, whose `/` without it is their list: the first open there fails naming the page
that loaded, and the run stops, refused. It stops too after 4 failed opens in a row, and starts no open once the
opens' bytes pass `--most-mb`. An open:

1. a **tab of its own**: `am start` of `/viewer-cells-<nonce>` on the origin (the web image answers 404), found as a
   DevTools target that was not listed before and carries the nonce, never by URL alone; its first evaluate retried
   while Chrome answers "Cannot find default execution context";
2. on that page, the origin's local storage, cache storage and origin-private files removed (none left, or the open
   fails) and the telemetry choice set to *keep*: **no report is sent** (no `?telemetry=1`, the box never ticked);
   the tab's HTTP cache off, so every open loads the page as a first visit;
3. the viewer opened in the tab, a watcher installed before its scripts; the page's report read through its
   **report** button the moment the fill shows, the file kept instead of saved; the cell's steps driven through the
   page's own controls (the slice slider, the Lossless button); then the report read again.

What each row holds, and where it comes from:

* `firstPictureMs`, `fillMs` — *measured* from the navigation, on the page's main thread: the slice number losing its
  `· …`, and `fill N ms` on the status line. The 2026-12-10 rows' fields of the same names, which a lab hook timed
  from the navigation too.
* `fillView` — the report's `view.bytes` and `view.at` when the fill showed: the view session's bytes on the wire
  then, and when the page read them, in milliseconds from the page's start. An open's **goodput** (the 2026-12-10
  `goodputMbps`, its own bytes over its own session until its fill) is *derived* as `fillView.bytes` × 8 ÷
  `report.fillMs`, the fill's time from the session's start; `--read` gives it. The end's `report.view.bytes`
  is no substitute: D's and T's pass fetch past the window. A press during the fill (J's *filling*) can take the
  report the fill asked, so its `fillView` may be read a moment before the fill; `fillView.at` says when.
* `report` — the viewer's own telemetry report at the end of the open (`docs/adr/telemetry-in-production.md` §8):
  its times from the session's start (the 2026-12-10 `connectAtMs` is their difference from the two above,
  *derived*), bytes on the wire, frames by route and from the cache, decode, and every step with its wait to paint.
* `phases` — each step's slice of the report's steps (`f106`: every slice to the last, one every 106 ms; `j20`;
  `p0`), and each press's milliseconds to the *Lossless* label with whether the fill had ended.
* `pageBytes` — the page's own transfer, navigation and resources; `device`, `deviceAfter` — battery, thermal
  status, available memory, Wi-Fi on or off, the data SIM's technology and signal (no operator, cell or place).

**Cells E and M** ([`docs/client/evidence/exact-decode-and-frame-memory-on-a-phone.md`](../../docs/client/evidence/exact-decode-and-frame-memory-on-a-phone.md)
§3) pass the lab's `?opts=`, so they run only on an origin that serves `lab/` and is cross-origin isolated
(`server/dev-server.py`); the web image refuses them by name. `--series dbts_a1,dbts_c1,dbts_b1` (the fixtures' names, by which `--read` knows the frame sizes) makes every series a place of each pair,
taking turns as the origins do. **E** opens each series `cold` (wiped) and at once `cached` (nothing wiped: the open fails
unless every frame came from the downloader's cache, `report.view.fromCache`), the two side by side. **M** opens
`transferred` (`?opts={}`) and `shared` (`?opts={"pixels":"shared"}`), each the fill, then the cine by the page's own
button for 30 s (`c30`), paused, 5 s; its row's `pss` is `[seconds, KiB]` of Chrome's renderers summed, sampled about once
a second from before the navigation: `dumpsys meminfo` of each of Chrome's own `sandboxed_process` services on the phone (no other app's WebView), `smaps_rollup` of each
`--type=renderer` on the desktop. `--read` adds E's crossover (the cold opens' bits a frame over the cached opens'
decode a frame ÷ the decoders), the page's three refutation tests for E, the gaps between M's samples, and C9's rule on
M, as the page states them. A battery over 40 °C at a pair's start pauses the run until under 38 °C, written as a
`pause` row.

Not exposed by the product, so not in the rows: where a pressed exact frame or a painted step came from (wire or
cache), which the 2026-12-10 kit's `source` and `paints` read. No cell's read-out needs them.

**The data budget undercounts.** `--most-mb` sums each passed open's `report.view.bytes`, the view session's
arrivals only: a Lossless press's exact frame (the exact client's), a failed open's bytes (it has no report), an
open whose view session had closed (`bytes` null) and the page's own load (`pageBytes`, in the row) count nothing.
Leave a margin under the SIM's allowance.

**`--read` is a first look, not the round's read.** It gives each cell, arm and origin's median and range; not the
round's paired differences with their interval and the size from which a difference matters, nor host against host
pair by pair. Those are read from the rows.

**Checked**: `viewer_cells_test.py`, each test broken on purpose once. `viewer_cells_dry.sh` runs the driver against
`server/dev-server.py`, the web image's static shape, on desktop Chromium: a 20-frame 90×70 pair (a monochrome AV1
view from ffmpeg's libaom, its exact series from OpenJPH's `ojph_compress`, `OJPH_COMPRESS=`, and its level series),
every server on loopback with a WebSocket, as one series and again as a host of several (`dev-server.py
--series-dir`, the shape `deploy` takes with `EVERY_SERIES`), where it checks that the start without `--series` is
refused. Every series server keeps visit reports (`--reports`) and its transport file names `reports_url`, so both
hosts offer them, and the run fails if any arrives. It checks the driver
and its rows and times nothing: on so small a frame `delivery=level` falls back to the exact series, which the row's
`report.series.delivery` says, and on loopback the fill ends before J's *filling* press lands, so that arm is not
exercised as itself (its `presses[].filled` says so); no phone, `am start`, radio or deploy image was run.
`viewer_cells_dry.sh OUT --cells E,M --pairs 2` (2026-12-22) ran every E and M open on both hosts and their `--read`; a
frame so small is held whole and decodes in about 2 ms, so the cine decodes nothing again and no PSS or time is a
phone's. Its `websocket` warm-up failed once on the several-series host ("Uncaught (in promise)"), not E's or M's. Rerun
the same way after the protocol's review (2026-12-22): 20 opens on both hosts, none failed; `--read` printed the cold
opens' decode floor ÷ fill and M's sampling gaps (about 1 s); the series are not the fixtures', so no Q1 test printed, and
a desktop has no battery, so no pause.

### Cell S: the reader across Wi-Fi lost and back

Two arms, the product's own presets by `?preset=`: *nearby* (the default) and *on-demand*. Each open reads every slice
to the last at a reader's pace, one every 937 ms (`f937`), from its fill (*nearby*) or its first picture (*on-demand*,
which has no fill); the driver turns the phone's Wi-Fi off (`svc wifi disable`) 8 s and on 20 s after the steps start,
network-change §7's schedule, in a thread beside them, and turns it on at the open's end whatever happened. S runs
alone and with `--wifi`, since each open starts on Wi-Fi; the start row reads `mobile_data_always_on` as the phone has it.

```bash
python3 lab/phone/viewer_cells.py --package $BROWSER --origin lab=https://$LAB_HOST --out rows-s.jsonl --cells S --pairs 10 --series dbts_b1-q8-g8 --wifi
```

Each row adds `switches` (each command's seconds after the steps' start, when it was issued and when it returned) and the step's `startMs`
(the report's `openMs` as the steps began), so the switches sit on the steps' own clock to within one DevTools round
trip. `--read` gives per arm: the longest wait before Wi-Fi off; the longest wait, the steps over 100 ms and those
passed by unpainted from Wi-Fi off to the walk's end (26 s after Wi-Fi is back on a 50-frame series); **steps painted after
Wi-Fi off**, the steps after it before the first that waited over 100 ms or went unpainted (with no wait, every remaining step:
not the frames held, which the report's `view.decodedAhead` gives); and the report's error count. A wait asked between a
switch's `issued` and its return is counted after the switch: the command's own time bounds where the phone lost Wi-Fi.

Dry run (2026-12-22, `viewer_cells_dry.sh OUT --cells S --pairs 1 --wifi`, headless Chromium, the 20-frame synthetic pair,
Wi-Fi switched by nothing): both arms opened on both hosts, each row's `report.series.preset` the arm's, *on-demand* with no
fill; the walk of 20 frames ended before 20 s, so one switch is listed. It checks the driver and its rows and times nothing.

### Cell O: the reader with frames still owed at the loss

Cell S with the loss placed inside a transfer, pre-registered in `docs/client/evidence/frames-owed-at-a-network-loss.md`:
*nearby*'s `disable` at the first picture, without waiting for the fill; *on-demand*'s as frame 8 is asked. A second
DevTools connection waits for that moment, polls the report's `view` once, issues `disable`, and polls again about every
100 ms until `enable`, 12 s after `disable` (`polls`, each with `hostMs`, this host's ms before and after it; `switches`
in the same ms). The run logs the phone's network events beside the rows (`rows-o-phone-net.jsonl`,
[`../devices/README.md`](../devices/README.md) §The phone's network log); each row's `loss` is Wi-Fi's first address
removal after the `disable` there, on this host's clock. `--read` leaves void rounds out of the measures and gives the
page's rule: valid and void opens by reason, *nearby*'s verdict from 10 valid, *on demand*'s longest wait across the
loss. The run stops once each arm has 10 valid opens.

```bash
python3 lab/phone/viewer_cells.py --package $BROWSER --origin lab=https://$LAB_HOST --out rows-o.jsonl --cells O --pairs 14 --series dbts_b1-q8-g8 --seed 20261224-owed --most-mb 650 --wifi
```

### Cell C: the server's congestion controller

One arm, the product's viewer on the exact series (`delivery=exact`), slice 40 asked the moment the first picture shows
(the jump of `docs/transport/evidence/sent-bytes.md`, PR 633), then the fill. Its **origins are the arms**: three servers on one host, the same image and series,
each started with its own `--congestion` and its own page origin, named by the controller (`--origin bbr=…`). Each pair
opens every server once, and each block of six pairs opens them in each of their six orders once, the block's orders
shuffled by `--seed`. C runs alone and warms up with its own open, one a server (the dev image has no WebSocket).

```bash
python3 lab/phone/viewer_cells.py --package $BROWSER --origin bbr=https://$LAB_HOST:4434 --origin cubic-restart=https://$LAB_HOST:4435 \
  --origin bbr-bound=https://$LAB_HOST:4436 --out rows-c.jsonl --cells C --pairs 12 --series dbts_a1 [--wifi]
python3 lab/phone/controllers.py rows-c.jsonl --path bbr=bbr.jsonl --path cubic-restart=cubic-restart.jsonl --path bbr-bound=bbr-bound.jsonl [--offset S]
```

`controllers.py` reads each server's path rows (`WTPACS_PATH_TELEMETRY`, one server process a file) and gives each
session to the open of that origin it started in, on the host's clock against the laptop's: from 2 s before the open's
`at` to 10 s after its end, the host's clock less `--offset` (the host's minus the laptop's, read at the sitting's
start); a session in none is counted, not dropped. Per open: the fill (`report.fillMs`, from the
session's start), the jump's wait to paint slice 40 (the report's step), **sent** (the sessions' last `sent_bytes` + 28 B,
48 B over IPv6 (`client_family`), × `sent_packets`, the server's IP bytes), **sent ÷ received** over the page's `report.view.bytes`, and lost ÷ sent.
Each controller against `bbr` within each pair, a pair with a failed open left out: the pairs above and below 1, the
ratio's median and whether it is within 1 + δ (`DELTA`, the page's rule), and *lower* or *higher* when a one-sided sign
test at 2.5 % says so (10 of 12 pairs), else *no difference shown*; each controller's failed opens. Checked by
`controllers_test.py`, each test broken on purpose once; not run on a phone or against a server.

C's second arm, **`read`**, is cell S's walk with no switch: preset *on-demand*, one step every 937 ms through the
series, each step's frame then a quiet. With one origin each pair is one `jump` and one `read` open, each block of two
pairs putting each first once, the order from `--seed`; one warm-up of each. Every open keeps `visibility`, the tab's
`document.visibilityState` at its end. `controllers.py` reads the `jump` opens alone; a `read` open's sessions are its own.

### Sitting C's facts, `link_facts.py`

The restated sitting C (`claude/work-ledger:docs/queue/PHONE-SITTING-C.md` at `0d4f8a311`, the pre-registration) reads three facts
at one `cubic-restart` server, a half (one link) at a time:

```bash
python3 lab/phone/link_facts.py c-mobile.jsonl --path path.jsonl --loss loss.jsonl --cc cc.jsonl --link mobile [--offset S]
```

Each open owns the path sessions and the CC trace's connections that started in it, by `controllers.py`'s clock rule;
a connection's start is its first CC row's `unix_ms`, its loss rows follow it by `conn`. The page's definitions, in code:

* **q\*** is RFC 9406 §4.2's `RttThresh` as the candidate (`bounded_classify.rs`) clamps it: min RTT ÷ 8 within 4–16 ms.
  **Fact 1's upper bound** counts the events not persistent, with bytes lost, a min RTT, and `rtt_latest_us` under min
  RTT + q\* (`may_skip`, which `losses.py` now shares). **The estimate** keeps those whose round's lost bytes through
  them stayed within 2 % of the round's starting `in_flight`: an event follows the last CC row whose cumulative `lost` is
  under the events' running sum; a round starts at a connection's first row and ends at the first row whose last
  acknowledged packet was sent at or after the round's start row (`t_us − rtt_latest_us`), or, on rows without that
  field, one start-row `srtt_us` later. An open whose connection's last `lost` differs from its events' sum gives the
  upper bound only. Loss per 250 ms path row, and per round as the row's losses × `rtt_us` ÷ the row's span (derived).
* **Fact 2:** the rate is `delivered` over one `srtt_us` back; it is the link's only where the same row's `srtt_us −
  min_rtt_us` ≥ q\*. A fall is a rate under half the median of the 2 s of such samples before it; its depth is the lowest
  ÷ that median, its time back the time to 80 % of it. Window-limited minutes are the row gaps (≤ 100 ms) up to a row with
  a queue standing. The buffer is the largest `rtt_latest_us − min_rtt_us` at an event that met a queue, per fill open,
  in ms and × the open's median rate.
* **Fact 3:** a quiet sample is a read open's CC row whose `in_flight_at_send` is at most 12 000 B (quinn's Cubic initial
  window); a row more than 100 ms after its connection's last is a wake, reported apart. Noise is `rtt_latest_us −
  min_rtt_us`; each connection's 10 s windows' minima are set against its last min RTT. W is 12 000 B ÷ the half's median
  fill rate, q\* the read sessions' median min RTT's; the outcome follows the page's thresholds.
* **Voids**, the page's: a failed open; no session in the window; path rows with `dropped_since_last`; sent bytes but no
  CC rows; fewer loss rows than the path rows' `congestion_events`; Wi-Fi up at either reading of a mobile-half open;
  a change of `client_family` or `client_address` in a Wi-Fi-half session; a tab not visible at its end. Fewer than 6
  counted opens of a kind are named as counts, not shares.

**The CC trace's B14 fields** (`server/telemetry/src/cc_trace.rs`), per batch of acknowledgements: `rtt_latest_us`, the
batch's last acknowledged packet's `now − sent`, and `in_flight_at_send`, the bytes in flight once that packet's send
call was made, itself included, both absent when the batch acknowledged nothing; and `unix_ms`, the host's wall clock.
`in_flight_at_send` is kept by the wrapper: quinn's `in_flight` at each batch's end, plus each send since, less each
loss since. quinn-proto 0.11.19 calls `on_sent` once a `poll_transmit`, after its last packet, with that call's whole
buffer (`connection/mod.rs` 934–937), and no call makes two: each is added whole, one send time kept a `now`. Its
limits (theory, from that source): every packet of one call shares one send time, so a packet carries the in-flight
after its call's last packet, never less; ack-only packets are counted though quinn counts them in flight as 0 bytes
(`packet_builder.rs` 221–224); and a lost MTU probe is taken off quinn's count without a congestion event (`mod.rs`
1734–1737, 1825–1828), so not off the wrapper's until the next batch's resync. These three err high: toward a larger
in-flight, so toward fewer quiet samples. An MTU probe or an off-path PATH_RESPONSE is counted by quinn with no `on_sent`
(`mod.rs` 866, 986), so the wrapper is low by that one datagram, at most 1 452 B (quinn's default MTU discovery ceiling,
`config/transport.rs` 750; the server sets none), until the next batch's resync, and high after it if the probe is then
lost without a congestion event (*corrected 2026-12-26*: this said all err high).
B13's CC rows have no `unix_ms`: their connections cannot be placed in an open, and `link_facts.py` refuses them.

Checked by `link_facts_test.py` on made rows, each definition broken on purpose once (`claude/work-ledger:docs/queue/SITTING-C-TOOLS/mutants.md`
lists them); not run on a phone or against a server.
