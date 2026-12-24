# Does the gathered release show a fault on Android that desktop Chromium does not?

*Pre-registered 2026-12-23 by the session that builds the cell, before any counted run; pushed at the commit the result
cites. The plan is the queue's, quoted, not rewritten.*

## The decision

Before anyone's phone is used on the release (`19b9465fa`, the reviewed fixes gathered onto `claude/release-v0`), find
what its viewer does on Android that it does not do on the desktop.

| outcome | what it leads to |
| --- | --- |
| every check passes on the emulator at the release | the phone's sitting may use the release; nothing to fix from here |
| a check fails on the emulator at the release and passes on the runner's Chrome | an Android fault: its fix row is appended the same day, and the phone waits on it for that behaviour |
| a check fails on the emulator and on the runner's Chrome at the release | a fault of the release, not of Android: its fix row the same day, named so |
| a check fails at the release and the same way at `0318beb2d` | not new in the release: its fix row all the same, named as older |
| a unit cannot be run (the driver or the device fails) | *void*: reported with its cause, not rerun, never read as a pass or a fault |

## Plan (the queue's brief, quoted)

> The product's viewer and images at `claude/release-v0`'s tip, in Chrome on the Android emulator, on CI (*12-23 12:50:*
> the tip is read as `19b9465fa`, the release's next commit, whether or not `claude/release-v0` has moved to it; that
> commit's images are not published, so build them): a cold open; a jump and a scroll in each preset; the fallback with
> UDP dropped from the start, then UDP back and a second visit (the remembered network must be forgotten); Wi-Fi lost
> for mobile and back, twice. Beside it the same at `0318beb2d`. Every frame's digest. Behaviour, never time. A fault
> gets its fix row the same day.

## Protocol

**Arms.** *release*: the images `deploy/compose.yml` builds at `19b9465fa`, as `image.yml` builds them, in the
emulator's Chrome. *before*: the same at `0318beb2d` (the scroll report's merge, 2026-12-19), in the same Chrome.
*release-desktop*: the release's images in the runner's own Chrome, headless, the control for "desktop Chromium";
it has no Wi-Fi to lose, so it runs every scenario but the two Wi-Fi ones. Each unit brings its arm's images up anew
(`compose down -v`, then `up`), so no unit inherits a server's sessions or a cache.

**Order.** Three rounds; each round runs every arm's scenarios once, in an order `visits.py plan --seed 20261223`
shuffles per round (22 units a round). The origin's storage and the browser's HTTP cache are cleared before each unit.

**Scenarios and their checks** ([`lab/release-on-android/visits.py`](../../../lab/release-on-android/visits.py)). Every
visit ends with *exact_all*: the product's status line shows `received R, exact R, not exact 0, no digest 0` with R > 0,
so every frame the page received matched its XXH3-64 in the series' metadata, which is the page's own check of every
frame's digest; and *no_error*: no `error:` on the status line, no uncaught error or unhandled rejection on the page.

1. **cold**: the viewer at `/`, the default preset. *first_picture* (slice 1 painted), *fill_ended*.
2. **jump-scroll:P** for each preset P of *on demand*, *nearby*, *wider*, *whole series* (`?preset=P`): from the first
   picture, a jump to slice ¾·n, *jump_painted*; then 40 slices back, one every 106 ms (a reader's 9.4 a second),
   *scroll_end_painted* (the last one painted; *on demand* paints only what lands in time, a known limit, so the
   slices in between are recorded, not judged); the fill's end where the preset fills.
3. **fallback**: three visits, storage kept between them. Visit 1 with UDP to 4433 dropped on the runner
   (`iptables -t raw OUTPUT`, so neither the emulator's NAT nor the runner's Chrome reaches the WebTransport port):
   *over_websocket* (nginx logged at least one `GET /id/… 101`), *remembered* (the downloader's `wt-pacs.over-websocket`
   IndexedDB names the host). Visits 2 and 3 with UDP back: visit 2 *forgotten* (the host gone from IndexedDB within
   60 s, by the probe beside the WebSocket session), visit 3 *over_webtransport* (no WebSocket upgrade). nginx logs a
   WebSocket when it closes, so each visit's count is read after its tab is closed (*corrected 2026-12-23 before the
   counted run*, §Setup runs: it was read with the tab open).
4. **wifi:P** for *nearby* and *on demand*, the emulator only: from the first picture, slices 1 to 150 one every
   400 ms; Wi-Fi off by `svc wifi disable` at 8 s, on at 20 s, off at 32 s, on at 44 s: *scroll_end_painted*, then
   *exact_all*, *no_error*, the fill's end where the preset fills.

**A fault** is a check that fails in any round at *release* on the emulator. It is then read against *release-desktop*
and *before* by the table above. Every fail and void is listed by round in the result.

**Predictions** (*theory*). At *release*, every check passes in every round, on the emulator and on the runner; refuted
by any fail. At *before*, visit 1 of *fallback* fails (its client has no WebSocket fallback: `0318beb2d`'s
`client/viewer/head.js` names none), and so do its *remembered* and *forgotten*: expected, not a fault of the release.
Wi-Fi's loss and return each end the session and the page re-dials, as on the phone with `mobile_data_always_on` at 0
([`../../transport/evidence/emulator-network-switch.md`](../../transport/evidence/emulator-network-switch.md) §Re-check,
on `claude/emulator-data-off`): the frames still all pass their digests.

## Fixtures and limits

* **The runner**: GitHub's `ubuntu-24.04`, 4 cores, KVM; the emulator `system-images;android-36;google_apis;x86_64`,
  `pixel_6`, 4096 MB of RAM, software GPU (SwiftShader); its own Chrome, whose version the run records (133 in the
  earlier emulator runs, against the phone's 157 and 158). One image, one browser build.
* **The series**: `ramp`, 160 synthetic frames of 1024 × 1024, 12 bits in 16, coded lossless by OpenJPH 0.31.0 with the
  ingest's arguments, each checked back, every frame distinct, the digests in its metadata
  ([`series.py`](../../../lab/release-on-android/series.py)); about 100 MB. Not a clinical series, no AV1 view, no pair.
* **The network**: the emulator's own NAT to the runner's loopback, both networks arriving from one address; Wi-Fi and
  mobile are the emulator's, not a radio. The page, its WebSocket and its WebTransport session all cross the emulator's
  network to `10.0.2.2`, the page's host, so the server's same-host origin rule admits it unchanged.
* **The certificates** (differs from a deployment): web serves a leaf of a CA made for the run, trusted in the
  emulator's Chrome by `--ignore-certificate-errors-spki-list` (or, if Chrome ignores it, the CA put in Android's user
  store; the run records which), and in the runner's by the same flag; the WebTransport server mints its own and the
  page pins its hash ([`compose.hash.yml`](../../../lab/release-on-android/compose.hash.yml)), because a QUIC session
  wants a root Chromium knows. A deployment pins no hash.
* **Behaviour only.** No time from this run is quoted; the rows carry the page's status line, whose times are not read.

## Setup runs (not counted)

* `51339264787`: stopped before any visit, a script's file mode.
* `51341554623`, one round: the certificate route is the SPKI flag (the emulator's Chrome 133.0.6943.137, the runner's
  Chrome 158.0.8127.88); the emulator has 4014272 kB of memory, `mobile_data_always_on` 0. The WebSocket count was
  read before nginx logged the visit's line, so *over_websocket* and *over_webtransport* read the visit before: fixed
  above. Seen once and not counted: at *release*, *wifi:nearby* stalled. After a switch the page went over the WebSocket
  (nginx: one `GET /id/?ask=fill:76-76 … 101`), that session was reset at the next switch, the WebTransport session
  timed out, and no session followed in the 5 minutes left; the status line kept `error: frame 159: truncated: 131072 of
  641314 bytes`, 84 of 160 frames received, all exact. *before* passed the same scenario once. The counted run decides.

## Results, 2026-12-23 (counted run `51349515684`, at `e2c9d6f07`, the page at `c96b0b9e6` and `5b49720cf`)

*Measured.* Three rounds, 66 units, 84 visits, no void. The emulator's Chrome 133.0.6943.137 (route: the SPKI flag),
the runner's Chrome 158.0.8127.88; arms at `19b9465fa` and `0318beb2d` (`arms.txt`). Passes of runs, every check not
listed passing 3 of 3 in every arm (`summary.txt`):

| arm | scenario | check | passes |
| --- | --- | --- | --- |
| release | wifi:on-demand | no_error | 2/3 |
| before | fallback, visit 1 | first_picture, exact_all, no_error, fill_ended, over_websocket, remembered | 0/3 each, as predicted |

* **Every frame's digest**: in all 84 visits but *before*'s three UDP-dropped ones, every frame received passed its
  XXH3-64 (`received R, exact R`, R 160 where the preset fills, 42 for *on demand*'s jump and scroll, 150 or 151 for *on demand* across
  Wi-Fi); no frame was ever `not exact` or without a digest, in any arm.
* **The fallback** worked on the emulator as on the runner, 3 of 3: visit 1 over the WebSocket with the host
  remembered, visit 2's probe forgot it, visit 3 over WebTransport. *before* has no fallback; its first visit failed
  `Opening handshake failed`, as predicted.
* **The fault.** *release*, *wifi:on-demand*, round 1: the scroll reached slice 150 painted and every frame exact, but
  the status line ended on `error: frame 22: Failed to fetch dynamically imported module:
  https://10.0.2.2/client/transport/ts/dist/ws-session.js; asked again`. *Derived* from the code, not measured: Wi-Fi's
  loss silences the session; the stall watch's proof makes `lost(true)` in `client/transport/downloader.js` move the page
  to the WebSocket for the rest of the visit (the rule built for Safari's stalled WebTransport), so the re-dial imports
  the WebSocket's module while the network is down; the import fails, the frame's ask is lost and asked again, and the
  status line keeps that error after the frame lands. The setup run's stall (§Setup runs, not counted) is the same path
  one step further: the WebSocket dial succeeded on mobile data, that session was reset at the next switch, and the page
  never dialled again. *before*, without the fallback, passed the scenario 3 of 3; the runner's Chrome has no Wi-Fi to
  lose, so the desktop column of the decision's table is not read for it.

**Verdict, with its scope.** The release has one fault on the Android emulator, new since `0318beb2d`: a Wi-Fi switch
moves the page onto the WebSocket by the silent-session rule, where a lost module fetch leaves a false error on the status
line (1 of 6 Wi-Fi visits counted) and, once seen in setup, a stall. Its fix row is appended the same day. Nothing else
differs between the emulator and the runner's Chrome: cold opens, a jump and a scroll in each preset, and the fallback
pass in every round with every frame exact. Scope: one emulator image and its Chrome 133, a software GPU, one synthetic
series of 160 frames, the emulator's NAT for both networks, three rounds; no time read; a pass here is not a phone's.

**For the owner, in plain words.** The release opens, jumps, scrolls and falls back to the WebSocket on Android exactly
as it does on a desktop, and every picture it showed was bit for bit the stored one. One thing is wrong: when Wi-Fi drops,
the page mistakes the moment of silence for a broken WebTransport and moves to the WebSocket for the rest of the visit.
Usually that goes unnoticed; once it left a false error on the screen, and once (in a trial run) the page stopped loading.
The earlier release did not have the WebSocket, so it did not do this. A fix is queued; the phone sitting can go ahead for
everything else, but Wi-Fi switching on the release should wait for the fix.

Raw rows: [`raw/release-on-an-android-emulator/`](raw/release-on-an-android-emulator/).

## Rerun: the fix against the release, the two Wi-Fi scenarios (pre-registered 2026-12-23)

*Pre-registered by the session that wrote the fix, before any counted run; pushed at the commit the result cites.*

**The causes, *derived* from the rows above and the code, not measured.** (1) The false error: Wi-Fi's loss silences
the WebTransport session; the stall watch's proof reaches `lost(true)` in `client/transport/downloader.js`, which moved
the page to the WebSocket for the visit; the WebSocket's module, fetched only at that dial, failed with the network down,
the ask was lost and asked again, and the status line kept the error after the frame landed. (2) The setup run's stall
is a defect of its own, reached through (1): the WebSocket's close ended its media stream cleanly, so the frame the
reset cut short was named `truncated` while the session did not yet read closed; the downloader took that as a refusal
of the run, failed its frames by name instead of asking them again, and with nothing left wanted never dialled again.

**The fix** (three changes, each tested in node and mutated): (a) silence moves the page to the WebSocket only when no
network switch came since the session opened (since 2026-12-23, since the session before it was dropped, its dial included: [`../../transport/evidence/websocket-fallback.md`](../../transport/evidence/websocket-fallback.md) §Built): a new `navigator.connection.type` (Android's Chrome has one) or the
worker's `offline`; a `change` that keeps the type is a new estimate, not a switch (desktop Chromium has no type, so its
every `change` is one). Where the browser has no type (Safari, Firefox, desktop Chromium), a switch between two live
networks that fires no `offline` still moves the page, as before. *Amended before the counted run:* the first version
counted every `change`, which desktop Chromium fires for a new estimate (*theory*, from the Network Information API; not
seen here). Runs `51367516462`, `51371949003` and `51375990149`/`51375990425` are void, not counted: the fix's page did
not parse (a second `shownAt` in `client/viewer/viewer.js`), so every fix-arm visit had no result; (b) not taken: loading the WebSocket's module with every first dial costs
every visit a fetch to spare a re-dial during an outage, which the re-dial loop already retries; (c) a lost ask's error
leaves the status line once its frame is shown after it. And the stall's own fix: the WebSocket session reads closed
from its `close` event, before the bytes already received are read, so a frame cut short is the session's loss and is
asked again.

**Arms.** *release*: the images at `19b9465fa`; *fix*: the images at the commit the workflow runs
(`.github/workflows/wifi-loss-on-android.yml`). Same emulator, Chrome and series as above. *Order*: three rounds, the
two arms' `wifi:nearby` and `wifi:on-demand` shuffled per round by `visits.py plan --seed 20261223`, 12 units. A new
check, *over_webtransport*: the visit opened no WebSocket session (nginx's `101` lines, read once settled).

**Predictions, and what refutes them.** *fix*: every check passes 3 of 3 in both scenarios, *over_webtransport*
included; a fail of any refutes the fix for that behaviour. *release*: *over_webtransport* fails wherever the silence
outlasts the stall watch (expected in most of its 6 visits; *corrected after the run:* the counted run's rows show no
WebSocket session in any of its 6 Wi-Fi visits, the one that reached the WebSocket's dial failing at its module, so
"most" had no ground); its *no_error* may fail, as 1 of 6 did. The stall, looked for by name in every unit: a WebSocket session ended by a reset
(`Connection reset without closing handshake` in the server's log) with no session after it and the fill unfinished;
at *fix* it can only occur if the page still reaches the WebSocket, which *over_webtransport* rules out.

## Rerun results, 2026-12-23 (run `51376401967` at `2d58d522f`; the fallback check, run `51376401843`)

*Measured.* Three rounds, 12 units, 12 visits, no void; the same emulator image, its Chrome 133.0.6943.137 and series as
above (`device.txt`, `arms.txt`: *release* `19b9465fa`, *fix* `2d58d522f`). Passes of runs (`summary.txt`):

| arm | scenario | checks | *over_webtransport* |
| --- | --- | --- | --- |
| fix | wifi:nearby, wifi:on-demand | every one 3/3 | 3/3 each |
| release | wifi:nearby | every other 3/3 | 2/3 |
| release | wifi:on-demand | every one 3/3 | 3/3 |

* **Every frame exact** in all 12 visits (`received 160, exact 160` where the preset fills, 151 for *on demand*); no
  `error:` on any status line, in either arm.
* **The switches.** Every unit re-read the transport file once (nginx: two `dev-transport.json`), so every visit
  re-dialled once across the four switches (*derived*). At *fix* every re-dial was WebTransport (no `101` in nginx's log); at
  *release* one of six went to the WebSocket (round 2, *wifi:nearby*: one `101`, `ws-session.js` fetched), the
  silence rule this row changes.
* **The stall, by name**: in no unit did a WebSocket session end by a reset (`Connection reset without closing
  handshake`: 0 lines in the 12 server logs), and every *nearby* fill ended.
* **Prediction refuted for *release***: the silence rule moved 1 of its 6 visits, not most; the false error did not
  recur (0 of 6). So the emulator reaches that path in about 1 visit in 6 (1 of 6 here, 1 of 6 in the counted run);
  the fix's 0 of 6 is what the fix predicts, but at 6 visits an arm it does not by itself show the fix: the node tests
  do (`downloader.test.mjs`: a switch's silence re-dials WebTransport, by `change` and by `offline`, and an estimate's
  `change` does not; `ts/test/run.ts`: a reset WebSocket reads closed when its cut frame is named), each failing on its
  mutant.
* **Safari's rule unmoved**: `client/viewer/fallback-check.mjs` passes 18 of 18 at both commits on the runner's
  Playwright Chromium, *a session gone silent* finishing over the WebSocket at each (`rerun-fallback-check-51376401843/`);
  the same 18 at `2d58d522f` in this session's container.

**Verdict, with its scope.** The fix keeps the page on WebTransport across Wi-Fi's loss and return on the Android
emulator (6 of 6 visits, every check passing, every frame exact) and leaves the move a silent session makes without a
network switch, Safari's stall, as it was. The release's fault reappeared once in 6 (the move, without the error);
the fix's absence of it is consistent, not proven, at this count. Scope: one emulator image and its Chrome 133, a
software GPU, one synthetic series of 160 frames, the emulator's NAT for both networks, three rounds; no time read;
not a phone; no browser without `navigator.connection.type` (Safari, Firefox) switched between two live networks, where
silence still moves the page.

**For the owner, in plain words.** When Wi-Fi dropped, the release sometimes took the quiet moment for a broken
connection and finished the visit over the slower backup link, once leaving a false error on screen and, in a trial,
stopping. The fix tells the two apart: if the phone has just changed network, the page reconnects the normal way. It also
fixes the stop (a backup connection cut mid-picture was treated as a refused picture, so it was never asked for again)
and clears an error from the status line once its picture arrives. On the emulator the fixed page never left the
normal connection in 6 Wi-Fi visits, every picture exact; the release left it once in 6. Safari's case, the reason the
backup exists, still switches as before. Not checked: a real phone, and iPhones switching between Wi-Fi and cellular,
where the browser does not say the network changed.

Raw rows: [`raw/release-on-an-android-emulator/rerun-51376401967/`](raw/release-on-an-android-emulator/rerun-51376401967/),
[`raw/release-on-an-android-emulator/rerun-fallback-check-51376401843/`](raw/release-on-an-android-emulator/rerun-fallback-check-51376401843/).
