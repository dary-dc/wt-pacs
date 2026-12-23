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

Raw rows: [`raw/release-on-an-android-emulator/`](raw/release-on-an-android-emulator/).
