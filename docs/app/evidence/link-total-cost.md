# What does each link cost over a session, beside the page's own WebTransport?

Question: the route wanted first keeps our page whole and makes only the transport native
([`../README.md`](../README.md)), so the page and the app need a link between them. Its wait is timed
([`../../native/evidence/local-link-cost.md`](../../native/evidence/local-link-cost.md) §6: one S23, a paced frame
and a 34 MB fill: shared buffer 1.30 ms and 27.8 ms, port 3.52 and 59.0, scheme 10.98 and 299.5). **Never measured: the
processor time, the memory and the main threads' share a link takes over a whole session**, and never beside the
page's own WebTransport. Protocol written 2026-12-25 by the row that runs it, from the brief the app-routes session
gave it (the decision, the arms and the metrics are the brief's; the predictions are this row's, *theory*). Pushed
before the first counted run; the commit is named in §Results.

## The decision

| Outcome | Leads to |
| --- | --- |
| A link's processor time a GiB within 10 % of the page's own WebTransport's (median of the per-round ratios ≤ 1.10) | the link is no reason against the route, on that system |
| Above it | the extra, in processor seconds a GiB and in peak memory, is the route's price; the leanest link is named |

Read apart for decode off (the shipped downloader up to the decoder's input) and decode on (the same, then the
page's own decoders), Android and iOS apart. An emulator's or a simulator's ratio says how the arms order on that
machine; it is not a phone's, and no time here is one.

## The arms

**Android** (one emulator; every arm in the same app, `lab/viewer-shell/android`, the same page and the same series):

| arm | the page's client | path of a frame |
| --- | --- | --- |
| `wt`, the page's own WebTransport | `ts` (`client/transport/ts/dist/session.js`), no fallback | the series' server → the web view's QUIC → our worker |
| `ws`, the loopback socket | `ws` (`ws-session.js`) | the server → the relay's QUIC → a loopback WebSocket → the web view → our worker |
| `port`, Android's port held by our worker | `app` over `port:` (`app-session.ts`) | the server → the relay → the app's WebSocket client (`Carrier.kt`) → `ArrayBuffer` messages on a `MessagePort` → our worker |
| `shared`, shared memory | `app` over `port:`, the ring | as `port`, the bytes written into one `SharedArrayBuffer` and a short message naming each write |

**iOS** (one simulator): `scheme` (`app` over `viewer://app/carrier`, the app's `WKURLSchemeHandler` streaming one
response, `ios/Shell.swift`'s `Carrier`) and `ws`, the same loopback socket as Android's. The page's own WebTransport
is not an iOS arm: the iPhone's web view has it from iOS 26.4 ([`features-by-route/probe.md`](features-by-route/probe.md)),
the runner's simulator is 26.2.

**Not run: Android's scheme.** This shell serves the page from a loopback server because the page cannot start from
`shouldInterceptRequest` ([`viewer-in-app-shell.md`](../../native/evidence/viewer-in-app-shell.md) setup run 5); a
scheme carrier for the frames alone is not built on Android. Its wait on a phone is the slowest of the four
(`local-link-cost.md` §6: 10.98 ms a paced frame, 299.5 ms a fill). Owed if the port and the shared memory both fail
the bar.

**The native part is a stand-in on every link arm**: `lab/loopback-relay`, a QUIC client in a process of its own that
speaks the WebSocket mapping on loopback ([`viewer-without-socket.md`](../../native/evidence/viewer-without-socket.md)
§The links). An app's own native part would hold the QUIC client in the app's process, so `port` and `shared` carry
one hop more than a built route would: the relay's WebSocket serving, the loopback socket both ways and the app's
WebSocket reading (OkHttp's threads, read apart). The `ws` arm is that hop as a route of its own. The relay and the
series' server run **on the device**, so every process an arm uses is counted on the device and no host or network is
in the path.

## The consumer

`lab/link-total-cost/` (`index.html`, `page.js`), loaded in the shell's web view as a lab page of the page's own
origin: the shipped downloader (`client/transport/downloader.js` through `DownloaderClient`), one session, every frame
of the series asked at once, again and again until the visit's bytes (1 GiB, `2^30`) have arrived; decode off
(`decode: false`, the coded frames handed to the page) or decode on (the page's own HTJ2K decoders, `openjph`, each
frame checked against its xxh3-64 digest). One consumer for every arm; only the client's carrier changes. The fixture
is `dbts_a1` (`scripts/demo-series.sh demo dbts_a1`, 56 frames of 1142 × 1785, 12-bit HTJ2K with digests).

## What is read

A sampler on the host (`sample_android.py`, `sample_ios.py`), every 2 s from the launch to the result:

* **Processor time**: on Android `/proc/<pid>/stat` utime + stime of every process of the app (the app's, every process
  of the web view's provider), the relay's (the arm's native part) and the server's, and each thread's
  `/proc/<pid>/task/<tid>/stat`; on iOS `ps`'s `time` of the app, the simulator's WebKit processes (WebContent,
  Networking, GPU), the relay and the server. A process alive before the launch (the relay, the server) counts from
  its ticks then. **The server's time is shown and not counted**: it is the same for every arm and not the app's.
* **Processor seconds a GiB**: the counted time over **the fills' window** ÷ the bytes the page received in GiB. The
  page waits 6 s, idle, before its first ask and after its last frame, so the window runs from the last sample before
  the first ask to the first sample after the last frame (the device's clock) and the app's start-up is outside it.
  The whole visit (launch to result) is read as well and shown beside it.
* **Main threads** (Android only), read apart: the app's UI thread (its tid is its pid), and the web view renderers'
  `CrRendererMain`. *Corrected 2026-12-25 (the review's B1):* `read.py` summed the two until `6d7af16c4`, and the
  numbers first quoted here as the UI thread's were that sum; every run below is read again apart.
* **Memory**: PSS (`dumpsys meminfo -c`, the native processes by `smaps_rollup`) on Android, RSS on iOS; the peak of
  the counted processes' sum over the samples.
* **Bytes exact**: every fill brings the series' frames' bytes as the bundle's index lists them (1.00 × of the bytes
  needed, each frame once a fill); decode on, every frame matched its digest.

A visit is a **miss** when its page reports an error (a fill with no frame for 60 s ends the visit by name), a frame failed, a fill's bytes differ from the series', a
digest did not match, or the fills' window starts at a sample without the app's process (its start-up would be counted:
`window_starts_without_app`, added `6d7af16c4`); a miss is reported and not counted. Each visit's rows in `link-total-cost/<run>/`.

## Order and counting

5 rounds. In each, decode off then decode on; within each, the arms in the order
`random.Random(20261225 + round + 10 × decode).shuffle`. The app is stopped and cleared before every visit. The verdict
is the median over rounds of each arm's ratio to the same round's `wt` (Android), with the range; on iOS `scheme` to
`ws`. A ratio is quoted only between arms of one job on one runner.

## Predictions (*theory*, this row's, before any counted run)

From the copies counted in `local-link-cost.md` §2:

* **P1, decode off, Android.** Every link arm above 1.10 × `wt` a GiB: `wt`'s QUIC runs in the web view's network
  service in the app's process and hands the renderer each read once; every link arm runs its QUIC in the relay
  instead and adds the loopback socket both ways (2 kernel copies) and a WebSocket's framing and parsing; `port` and
  `shared` add OkHttp's read and the app's message to the renderer. Expected order: `wt` < `ws` ≤ `shared` < `port`,
  `port` at 1.3–2 ×. Refuted if any link arm is within 1.10 ×.
* **P2, decode on, Android.** Decoding dominates the processor (HTJ2K in WebAssembly, three decoders), so every link
  arm within 1.10 × `wt`. Refuted if any is above.
* **P3, main threads.** `port` and `shared` put the app's UI thread on the path (`Carrier.kt` posts every message, and
  for `shared` every write's notice, through the main looper): at least 0.2 s a GiB of the app's UI thread, where `wt`
  and `ws` spend under 0.05 s. The renderer's main thread is in no arm's path (the port is our worker's). Refuted if
  `port`'s UI thread is within 2 × `wt`'s.
* **P4, memory.** `shared`'s peak at least `wt`'s plus its 16 MiB ring; `port`'s and `ws`'s within 32 MiB of `wt`'s.
* **P5, iOS.** `scheme` within 1.2 × `ws` a GiB: both cross one process boundary to the web content process; the scheme
  adds the app's main thread (`callOnMainRunLoopAndWait`) and the loopback socket the network process's reading.

## Fixtures and limits, stated before the runs

* **Android**: one `system-images;android-36;google_apis;x86_64` emulator (Pixel 6, 4 GB, `swiftshader_indirect`) on a
  GitHub `ubuntu-24.04` runner, the Chromium snapshot's WebView 162 made the provider for every arm (the shared memory
  needs 159 or later; the image's own is 133). x86_64 builds of the server and the relay on the emulator.
* **iOS**: one iPhone 16 simulator, iOS 26.2, on a `macos-15` runner; its processes are the Mac's, so their time is the
  Mac's and their memory RSS, not an iPhone's.
* The relay stands in for the app's own QUIC client (§The arms): `port` and `shared` are over-counted by one loopback
  hop; OkHttp's threads are shown so a reader can take them out, the kernel's share of the hop cannot be.
* Clock ticks of 10 ms; a visit of 1 GiB runs for tens of seconds, thousands of ticks.
* The sampler's `adb shell` and `dumpsys` run on the emulator for every arm alike, in processes not counted.
* No time from an emulator or a simulator is a phone's; their ratios say how the arms order there.

## On a phone: the kit and the commands (pre-registered 2026-12-25, before any phone run)

*Superseded 2026-12-26, before any phone run:* the sitting is §The S23 sitting below (its kit carries the journal, the
app's own QUIC carrier and a resumable command). The kit and command here were never run on a phone.

The kit is the workflow's artifact `link-total-cost-kit` (`lab/link-total-cost/kit.sh`): the shell's APK (no native
code, so one APK for both ABIs), `series-server` and `loopback-relay` for `aarch64` and `x86_64`, the certificate the
APK's transport file names by its hash (valid 13 days from the build), the series and `SHA256SUMS`. The frames are
served **from the phone itself**: no server host, no mobile data, Wi-Fi may be off.

```bash
# the laptop: this branch at the kit's commit, the kit unpacked to ./kit, adb sees the phone, the phone on charge
(cd kit && sha256sum -c SHA256SUMS)
ROUNDS=2 OUT=phone lab/link-total-cost/android.sh kit aarch64     # about 16 visits of 1 GiB: 25 minutes at most
```

*2026-12-26:* superseded by §The S23 sitting, whose command adds `CONGESTION=bbr-bound`: without it every visit runs
the server's `bbr` and none counts; the table's *not decided* now names the controller a visit needs.

The table it fills, `phone/verdict.json`, is the emulator's: per arm and decode, processor seconds a GiB, the ratio to
the round's `wt` and its range, peak PSS, the UI thread and the renderer's main thread a GiB (apart since `6d7af16c4`). **Void rule**: a round with a miss, a temperature
read by `dumpsys battery` above 40 °C at a visit's start, or a visit that ran past 15 minutes is void and rerun once;
a second void ends the sitting with what was counted. The phone's own WebView must be 159 or later for `shared`
(read in `phone/device-arms.txt`); below it `shared` is a miss by name.

## The S23 sitting (pre-registered 2026-12-26, before any phone run)

Written by the session that built the kit, from the brief the app-routes session gave it (the decision and the arms
are the brief's; the pass bar, the budget and the predictions are this section's). Pushed before the phone's run; its
commit is cited in the result.

| outcome | leads to |
| --- | --- |
| `ws`, the socket inside the phone, stays on the bar, decode off and on | the first version keeps it |
| it does not | the port or the journal (the shared memory with few notices), whichever costs less in total of those on the bar; neither on it: the first version keeps the socket |

**The bar** (fixed here, `lab/link-total-cost/table.py`): `ws` stays on it when, with decode off and with decode on,
both hold: its processor time a GiB over the fills' window is at most 1.10 × the page's own WebTransport's (`wt`; the
median of each round's ratio to that round's `wt`), and its asked frame (the median over visits of each visit's median
of 20 frames asked alone after 300 ms idle) is at most `wt`'s × 1.10, or + 1 ms where that is more. **The total** that
names the leader otherwise: processor time a GiB with decode on, the lower of `port` and `journal` ~~.~~ *(corrected
2026-12-26, before any phone run)* of those on the bar by the same two halves, decode off and on; neither on it: the
socket is kept, as no link that would replace it holds the bar. `shared` (the ring
notice by notice) is read and shown, not a candidate: the journal replaces it
([`../../native/evidence/ring-fewer-notices.md`](../../native/evidence/ring-fewer-notices.md) §Verdict). Peak memory and
each main thread are shown beside, not judged.

**Arms and order.** `wt`, `ws`, `port`, `shared`, `journal`; 2 rounds; in each, decode off then on, the arms in the
seeded order of §Order and counting; 1 GiB a visit. The series' server and the relay run on the phone itself; `port`,
`shared` and `journal` use the app's own QUIC carrier (`lab/viewer-shell/android/carrier`), `ws` the relay. ~~The server
keeps its default controller (`bbr`).~~ *Corrected 2026-12-26, before any phone run:* the server runs its loss bound,
`bbr-bound`, for every arm (`CONGESTION=bbr-bound` in the command; each `visit.json` records it). Under its default
`bbr` every arm but `wt` receives through a Rust QUIC client whose socket drops a frame asked alone, so the asked frame
measured that receiver's steps, not the link
([`../../native/evidence/asked-frame-steps.md`](../../native/evidence/asked-frame-steps.md) §Verdict); the bound removes
them. The server's default stays with the row that decides it. A first visit of 256 MiB over `wt` is not counted: a sitting's first visit
found the sampler slow and opened its window before the app was seen (run 51858124745: its first two visits; run
51829363867: its first), a miss by name.

**Counted.** A visit counts unless it is a miss (`read.py`, `wakes.py`: an error, a failed or short fill, a byte not
exact, fewer than 20 asks, the window opening before the app is seen), its battery read above 40 °C at its start, it
ran past 15 minutes, or its server ran another controller than `bbr-bound`. Under two counted rounds of `wt`, `ws`, `port` or `journal` in either decode: **not decided**, the
missing ones named (and, since 2026-12-26, the controller a visit needs; the rule unchanged). Each `visit.json`'s `congestion` is the script's word that
started the server, not the server's own report (its `server.out` line is not kept): it holds by reading. Nothing is
rerun inside the sitting.

**Budget: 25 minutes with the screen on.** 21 visits. *Derived, not a phone's:* the emulator's 1 GiB visits ran 33–60 s
(run 51887324138), about 15 minutes for 20; the phone's are not known. `BUDGET_S=1380`: no visit starts that the
longest so far would carry past 23 minutes of the command; the same command again does what is left.

**Wi-Fi only, no mobile data.** No frame leaves the phone; the command refuses to start while mobile data is on
(`settings get global mobile_data`, and `mobile_data1`, `mobile_data2`). Wi-Fi on or off as it is; recorded in
`device-arms.txt`.

**Battery off the charger: not in this sitting.** The cable that carries adb charges the phone, and the level's 1 %
is about the whole sitting's draw (*theory*); each visit's level and temperature are recorded, not judged.

**Resumable.** A visit counts once its `visit.json` is written, and only then. If the cable comes out or the command
stops, the same command again keeps the visits done, redoes the one cut and goes on; the app, the server and the relay
are started afresh. Lost on a resume: the server's path samples before it (no verdict reads them).

**Predictions** (*theory*, from the emulator's runs 51858124745 and 51887324138, ratios on one runner, not a phone's):

* **Q1.** `ws`'s processor within the bar, decode off and on (emulator 0.95 and 0.96 × `wt`, run 51858124745 read by `table.py`). Refuted if above 1.10.
* ~~**Q2.** `ws`'s asked frame off the bar (emulator 23.6 ms against 19.9 decode off, 62 against 39 on): the relay's Rust
  QUIC client under the server's `bbr` steps where the web view's client seldom does
  ([`../../native/evidence/asked-frame-steps.md`](../../native/evidence/asked-frame-steps.md) §Verdict). So the
  expected outcome is the second. Refuted if within.~~
* **Q2** *(restated 2026-12-26, before any phone run)*. Under `bbr-bound`, `ws`'s asked frame within the bar, decode
  off and on (emulator 14.2 ms against `wt`'s 14.4 decode off, 37.3 against 37.0 on, run 51896160970,
  `asked-frame-steps.md` §Results under the bound). With Q1, the expected outcome is the first. Refuted if over.
* **Q3.** `journal` under `port` in processor a GiB decode on (emulator 0.75 against 0.84 × `wt`): `journal` leads.
  Refuted if `port` is lower.

**Fixtures and limits.** One S23 (its own WebView: `shared` and `journal` need 159 or later, read in
`device-arms.txt`; below it they fail as misses), on its cable, screen kept on; the series `dbts_a1`; two rounds, so a
range of two. Its times are one phone's on one day, its heat included. No time from the dry run is a phone's.

**The steps, for whoever holds the phone.**

1. On a laptop with `adb`, `python3` and `openssl`: this branch at the kit's commit (the result names it), and the
   kit, the artifact `links-phone-kit` of that run, unpacked to `./kit`: `gh run download RUN -n links-phone-kit -D kit`.
2. The phone: developer options and USB debugging on, mobile data off, plugged in, the laptop allowed.
3. The one command, from the repository's root:

   ```bash
   CONGESTION=bbr-bound ROUNDS=2 BUDGET_S=1380 OUT=phone lab/link-total-cost/android.sh kit aarch64
   ```

4. If it stops (the cable, a key, the budget): plug in again and run the same command.
5. It prints the table and the outcome at the end; again at any time:
   `python3 -I lab/link-total-cost/table.py phone kit/series/*.sbnd`. Bring back `phone/`.

### Dry run, run 51923069213 at `f2edd63f3`, 2026-12-26 (*behaviour*; an emulator's times, not a phone's)

The corrected sitting: the kit `links-phone-kit` of that run, the command of §The steps with `CONGESTION=bbr-bound`
and the emulator's ABI, job `dry-run` of the same workflow; fixtures as the dry run below (one `android-36` x86_64
emulator on an `ubuntu-24.04` runner, WebView 162, `dbts_a1`, the same stand-ins for mobile data and the cable).

* Mobile data on: refused before installing anything (exit 2).
* Cable pulled during the third visit: stopped (exit 75) with two visits written; the same command again kept those
  two, redid the cut one and did the other 18, all counted. 20 visits of 32.1–59.7 s, 15.1 minutes of them.
* Every visit's `visit.json`, the uncounted first included, records `bbr-bound` (21 of 21).
* `table.py`'s table and outcome: [`dry-run-51923069213-f2edd63f3/table.md`](link-total-cost/dry-run-51923069213-f2edd63f3/table.md),
  reproduced byte for byte from the committed visits: **`ws` stays on the bar**, processor 1.01 and 0.995 × `wt`, asked
  frame 21.4 ms against `wt`'s 21.7 decode off, 47.0 against 48.7 on. Q1 and Q2's direction on an emulator; the phone's
  to hold or refute. Shown, not judged here: `journal` 0.75 × `wt` decode on, `port` 0.85.
* The dry run below, read by today's `table.py`: its visits carry no controller, so none counts and it decides nothing.

Raw rows and every visit's samples: [`link-total-cost/dry-run-51923069213-f2edd63f3/`](link-total-cost/dry-run-51923069213-f2edd63f3/).

### Dry run, run 51909589576 at `ee0e98577`, 2026-12-26 (*behaviour*; an emulator's times, not a phone's)

*Before the correction above:* the server on `bbr`, its visits carrying no controller, so `table.py` now counts none of
them; its table is the old bar's.

The kit `links-phone-kit` of that run, downloaded as an artifact, and the steps above with the emulator's ABI
(`x86_64`), job `dry-run` of `.github/workflows/links-phone-kit.yml`. Fixtures: one `android-36` x86_64 emulator on an
`ubuntu-24.04` runner, the Chromium snapshot's WebView 162 as the provider, `dbts_a1`; mobile data stands for the
person's switch as `svc data`, the cable as a stand-in `adb` that answers "no devices" once a file exists (the
device's own side of an unplug, its adb shells dying, is not reproduced: the next run's own token stops them).

* Mobile data on: the command refused before installing anything (exit 2).
* Cable pulled during the third visit: the command stopped (exit 75) with two visits written; the same command again
  kept those two, redid the cut one and did the other 18, all counted, none skipped by the budget.
* The sitting's time: the second command 14.4 minutes; 20 visits of 31.7–51.3 s, 13.6 minutes of them.
* `table.py`'s table and outcome: [`dry-run-51909589576-ee0e98577/table.md`](link-total-cost/dry-run-51909589576-ee0e98577/table.md):
  `ws` off the bar by its asked frame (43.2 ms against `wt`'s 17.3 decode off, 46.4 against 34.7 on), within it by
  processor (0.99 and 0.98 × `wt`); `journal` leads (0.79 × `wt` decode on, `port` 0.89). On an emulator this is the
  path's behaviour only: Q1 to Q3 are the phone's to hold or refute.

Raw rows and every visit's samples: [`link-total-cost/dry-run-51909589576-ee0e98577/`](link-total-cost/dry-run-51909589576-ee0e98577/).

## Setup runs (before the counted run)

One round of 256 MiB a visit (`[setup]`), not counted:

* run 51818218967 (`14717c5bd`): the kit built (the server and the relay cross-built for both Android ABIs at API 33).
  Android stopped before any visit: `pkill -f` on the device's folder killed its own shell (exit 143); stopped by name
  since. iOS: `ws` exact both ways (4 fills of 67 812 443 B; decode on, 224 of 224 frames matched), `scheme` held to the
  harness's 15-minute deadline although the relay had passed all 224 frames to the app within 6 s; the page now ends a
  fill with no frame for 60 s by name, saying how far it got.
* run 51820007778 (`aa52b4062`): Android hung at the server's start: a process left in the background held its
  `adb shell` open. Each is held by a shell of the host's since.
* run 51825997931 (`26c3b63b9`): Android, all eight visits exact, 4 fills each. The visit window held the app's
  start-up (4.2–4.5 s of the app's process in every arm against 0.6–1.1 s of the renderer's at decode off), larger than
  the fills' own share at 256 MiB, and the sampler's 2 s period was half a fill; hence the fills' window bracketed by
  idle (§What is read), made the decision's window before any counted run. iOS: both arms exact both ways, `scheme`
  included (4 fills; decode on, 224 of 224 matched).
* **The first run's iOS stall was not the scheme's**: the page asked the session's telemetry after its fills, and the
  `app` client never answered it. Its carrier kept its link in a field named `link`, which hides the method the
  downloader's telemetry calls (`session.link?.()`, `client/transport/downloader.js`): the call threw and the answer
  never came, on every `app` link. Fixed on this branch (the field renamed `carrier`), with a clause in
  `client/contract/fake-app.ts` that fails before the fix on all three `app` links. The same contract run found the
  `app` client short of one clause the release added after the trial branched (a frame cut by the link's close is the
  session's loss, `ws-session.ts`'s `markClosed`): fixed the same way, the clause passing on all three. The page reads no
  telemetry.

## Results, run 51829363867 at `46a70137a`, 2026-12-25 (*measured*, ratios on one runner only)

The protocol as it stood at this commit; 5 rounds, 1 GiB a visit (16 fills of 67 812 443 B, 1 084 999 088 B, every
fill exact by the bundle's index, but for the two misses below, which stopped at their failed frame). Rows and every visit's samples:
[`link-total-cost/run-51829363867-46a70137a/`](link-total-cost/run-51829363867-46a70137a/). Processor seconds a GiB in
the fills' window, median of 5 (range); the ratio is the median of the per-round ratios to the same round's base.

**Android**, the emulator (§Fixtures), base `wt`:

| arm | decode | s a GiB | ratio to `wt` | the app's process | the web view's renderer | the relay | the relay's reader in the app | the UI thread | the renderer's main thread | peak PSS, MiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `wt` | off | 12.95 (12.69–13.19) | 1 | 8.94 | 4.02 | — | — | 0.07 | 0.44 | 300 (232–327) |
| `ws` | off | 12.29 (12.23–12.56) | **0.96** (0.93–0.98) | 4.02 | 5.48 | 2.79 | — | 0.06 | 0.43 | 286 (281–290) |
| `port` | off | 12.79 (12.65–13.01) | **0.99** (0.97–1.00) | 6.83 | 3.27 | 2.74 | 2.38 | 2.18 | 0.42 | 338 (316–379) |
| `shared` | off | 15.00 (14.79–15.12), 4 visits | **1.15** (1.14–1.17) | 8.29 | 3.87 | 2.81 | 2.95 | 2.62 | 0.44 | 387 (345–428) |
| `wt` | on | 29.61 (29.04–30.89) | 1 | 9.06 | 20.54 | — | — | 0.08 | 0.76 | 314 (289–353) |
| `ws` | on | 27.74 (27.52–28.50) | **0.94** (0.90–0.96) | 3.38 | 21.40 | 2.96 | — | 0.08 | 0.70 | 382 (364–384) |
| `port` | on | 29.87 (29.66–30.65) | **1.00** (0.97–1.02) | 6.84 | 20.15 | 2.94 | 2.33 | 2.17 | 0.73 | 457 (417–488) |
| `shared` | on | 31.49 (30.84–32.26), 3 visits | 1.02 (1.01–1.09) | 7.82 | 20.66 | 3.01 | 2.83 | 2.35 | 0.76 | 429 (428–466) |

*Read again 2026-12-25 at `6d7af16c4`:* the UI thread and the renderer's main thread apart (they stood summed as "the
main threads"), and `1-shared-d0`, the run's first visit, now a miss by name: its samples came about 9 s apart and the
app was first sampled 18 s after the first ask, so its start-up fell in the window (ratio 1.54 against 1.14–1.17 in the
other rounds). It is the only visit of the four runs whose window starts without the app.

The columns after the ratio are processor seconds a GiB (median); the series' server, on the device for every arm,
spent 3.3–4.6 s a GiB and is not in the sum. **Two `shared` visits at decode on were misses**: 3 frames failed their
decode (round 2: frames 12 and 16; round 3: frame 31), every other frame of those visits matching its digest. Cause,
read in the code: the app's ring writer (`Carrier.kt`, and `client/contract/fake-app.ts`, which models it) counted the
tail it skips at the ring's end as read when it wrote, so a writer a lap ahead of a page that had not yet read the
bytes before that tail could write over up to that many of them; decode off checks bytes by count only, so it could
not see this. Fixed at `3ab256512` (the tail is credited with the write after it); `shared` is read again in the run
below, and its rows here are not the verdict's.

**iOS**, the simulator (§Fixtures), base `ws`; processor seconds a GiB, memory RSS:

| arm | decode | s a GiB | ratio to `ws` | the app | WebKit's processes | the relay | peak RSS, MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ws` | off | 13.34 (12.67–15.67) | 1 | 0.08 | 6.78 | 6.50 | 781 (672–982) |
| `scheme` | off | 14.58 (13.81–14.73) | **1.07** (0.93–1.15) | 4.22 | 3.63 | 6.46 | 701 (660–745) |
| `ws` | on | 28.47 (27.07–30.56) | 1 | 0.09 | 22.00 | 6.39 | 754 (712–802) |
| `scheme` | on | 28.53 (28.33–30.00) | **1.03** (0.93–1.11) | 4.24 | 18.23 | 6.01 | 769 (721–788) |

No miss on iOS: 20 of 20 visits exact, every frame at decode on matching its digest.

## Results, Android again with the ring fixed: run 51834925817 at `3ab256512`, 2026-12-25 (*measured*)

The same protocol and arms, Android alone, on another runner of the same kind; 40 of 40 visits exact, `shared` at
decode on included (5 of 5, every frame matching its digest, where the first run had 2 misses in 5): the ring's fix
holds on this check. Rows: [`link-total-cost/run-51834925817-3ab256512/`](link-total-cost/run-51834925817-3ab256512/).

| arm | decode | s a GiB | ratio to `wt` | the app's process | the web view's renderer | the relay | the relay's reader in the app | the UI thread | the renderer's main thread | peak PSS, MiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `wt` | off | 10.96 (10.49–11.71) | 1 | 7.06 | 3.87 | — | — | 0.06 | 0.40 | 236 (233–326) |
| `ws` | off | 11.13 (11.07–11.28) | **1.02** (0.96–1.06) | 3.46 | 4.97 | 2.69 | — | 0.06 | 0.37 | 287 (281–290) |
| `port` | off | 13.30 (13.10–13.43) | **1.22** (1.14–1.25) | 7.17 | 3.41 | 2.71 | 2.87 | 1.93 | 0.38 | 329 (314–363) |
| `shared` | off | 15.55 (15.16–16.98) | **1.43** (1.34–1.55) | 8.83 | 3.86 | 2.84 | 3.58 | 2.48 | 0.40 | 325 (315–336) |
| `wt` | on | 25.84 (25.27–26.18) | 1 | 7.03 | 18.81 | — | — | 0.07 | 0.64 | 306 (305–313) |
| `ws` | on | 25.86 (25.33–26.04) | **1.00** (0.99–1.01) | 3.17 | 19.72 | 2.94 | — | 0.07 | 0.61 | 374 (371–385) |
| `port` | on | 28.57 (28.38–28.77) | **1.11** (1.09–1.13) | 7.10 | 18.56 | 2.90 | 2.85 | 1.85 | 0.59 | 427 (410–450) |
| `shared` | on | 30.17 (29.52–30.71) | **1.17** (1.13–1.19) | 8.31 | 18.89 | 2.96 | 3.39 | 2.13 | 0.65 | 420 (399–450) |

The UI thread and the renderer's main thread read apart at `6d7af16c4`, as above; nothing else moved.

**The two runs disagree on `port`** (0.99 and 1.22 at decode off): each run's ratios are between arms interleaved on
one runner, but the runners differ (`wt` itself spent 12.95 s a GiB on the first and 10.96 on the second, its app's
`NetworkService` thread most of the change), so a ratio near the bar moves with the machine. `ws` stayed within 10 %
in both, `shared` above it in both.

## Predictions against the results

* **P1, decode off: refuted for `ws`** (0.96 and 1.02 × `wt`), **split for `port`** (0.99 in the first run, 1.22 in
  the second), **holds for `shared`** (1.15, then 1.43). The relay's QUIC and its loopback hop cost about what the web
  view's own QUIC costs in the app's process (`wt`'s app 7.06–8.94 s a GiB, mostly its `NetworkService` thread; `ws`'s
  app 3.46–4.02 and the relay 2.69–2.79). The predicted order failed at its end: `shared` costs more than `port`, not
  less: its app process and its reader spend more (8.83 and 3.58 s a GiB against 7.17 and 2.87). Why is not shown;
  *theory*: two messages a write (the notice and the credit) where `port` sends one, and the writer's waits on credit.
* **P2, decode on: holds in the first run** (`ws` 0.94, `port` 1.00; `shared` 1.02 on 3 visits), **refuted in the
  second for `port` and `shared`** (1.11 and 1.17; `ws` 1.00). Decoding is about two thirds of every arm's processor,
  so the links' extra shrinks there but does not vanish.
* **P3 holds in both runs for `port` and `shared`; its bar for `wt` and `ws` is missed narrowly**: `port` puts
  1.93–2.18 s a GiB on the app's UI thread at decode off against `wt`'s 0.06–0.07 (about 30 ×; its refutation, within
  2 ×, is far off), `shared` 2.48–2.62; `wt` and `ws` spend 0.06–0.07, just over the 0.05 predicted. The renderer's
  main thread is 0.37–0.44 in every arm, as P3 said (in no arm's path). At `port`'s 78–83 MB/s the UI thread's share is
  a seventh to a sixth of its time while a fill runs (*derived*: 1.93 s a GiB × 0.073 GiB/s, 2.18 × 0.077).
  *Corrected 2026-12-25 (the review's B1):* this line first quoted the UI thread and the renderer's main thread summed
  (2.32–2.58 against 0.46–0.49, "5 ×", "a sixth to a fifth").
* **P4 refuted** for `port` and `ws`: `port`'s peak PSS is 38 and 93 MiB over `wt`'s at decode off (the two runs) and
  121–143 MiB at decode on, over the 32 predicted; `ws` within in the first run at decode off (−14 MiB), over in the second (+51) and 68 MiB over at decode on in both.
  **Holds for `shared`**: 87 and 89 MiB over `wt`'s at decode off, more than its 16 MiB ring.
* **P5 holds**: iOS's `scheme` within 1.2 × `ws` (1.07 decode off, 1.03 on).

## Verdict (scope: one emulator and one simulator, ratios between arms on one runner, never a phone's time)

**Android, on the emulator: the loopback socket (`ws`) is within 10 % of the page's own WebTransport** a GiB in both
runs, decode off and on (0.96 and 1.02; 0.94 and 1.00): on this machine that link is no reason against the route. It
is the leanest of the three.

**The port is on the bar, not settled**: within it in one run (0.99, 1.00), over it in the other (1.22, 1.11). Where
over, its price is about 2.3 s of processor a GiB and 93 MiB more at the peak (second run, decode off), and in both
runs a seventh to a sixth of the app's UI thread during a fill (1.93–2.18 s a GiB on it at decode off, against 0.06–0.07 for `wt`).

**Shared memory is over the bar in every count**: 1.43 and 1.17 in the run with the ring fixed; its price there is
4.6 s a GiB and 89 MiB at decode off, 4.3 s a GiB at decode on, and a little more of the UI thread than the port
(2.48–2.62 s a GiB at decode off). It is not
the lean link on this emulator; its point, one copy fewer, does not show in the processor here.

*Since 2026-12-27*: this verdict is the ring with a notice a write. With the journal, shared memory is the leanest:
0.45 and 0.79 × `ws` on one emulator ([`../../native/evidence/ring-fewer-notices.md`](../../native/evidence/ring-fewer-notices.md)
§Rerun 3), 0.38 and 0.71 × `ws` on one S23, where `ws` is 0.97 and 1.08 × `wt` ([`page-kept-whole.md`](page-kept-whole.md) §1).

Every link arm carries the relay, a stand-in in a process of its own; `port` and `shared` also carry the app's
WebSocket reading from it (2.85–3.58 s a GiB in its reader thread), which an app whose QUIC is in its own process
would not have. Taking that thread out (*derived*, the relay's own share of the hop cannot be split): `port` 10.43 s a
GiB (0.95 ×) and `shared` 11.97 (1.09 ×) in the second run. So a built route's port may well fall inside the bar; this
run does not show it.

**iOS, on the simulator: the scheme is within 1.2 × the loopback socket** (1.07 and 1.03): the two cost alike there.
The page's own WebTransport is not an arm on iOS (§The arms), so the bar itself is not tested on iOS.

What decides the open part: the kit on the S23 (§The S23 sitting), whose ratios are a phone's; until then, no number here
is quoted as a phone's.

## Defects found, and their action

* **The `app` client's telemetry threw on every app link** (a field hid the downloader's method): fixed on this
  branch, a contract clause added (§Setup runs).
* **The `app` client did not mark its session closed before reading what had already arrived**, a clause the release
  added after the trial branched: fixed on this branch, the clause passing on the three app links.
* **The shared memory's ring could write over unread bytes** (the skipped tail credited at the write): fixed at
  `3ab256512` in `Carrier.kt`, the page's reader and the fake app; checked by the second run (5 of 5 `shared` visits at decode on exact, against 2 misses in 5 before). No contract
  clause catches it: in one JavaScript thread the fake app's reader always runs before its writer sees a credit, so
  the lap never happens there; the emulator's decode-on visits are its check.
* **The app's UI thread carries every message of `port` and `shared`** (`Carrier.kt` posted each through the main
  looper): a seventh to a sixth of the UI thread during a fill on the emulator, which a phone's scroll would feel. Fixed in part at
  `aeadd76c2`: the carrier posts from the relay's thread; the port still sends on the UI thread, about 1.1 s a GiB
  (§Posting from the relay's thread).
* **Android's scheme carrier is not built**: not a defect; named as not run (§The arms).

## Posting from the relay's thread (pre-registered 2026-12-25, before its counted run)

*Decides:* whether the Android carrier may hand each relay message, and each ring notice, to the port from the thread
that read it, and whether the app's UI thread then leaves the path. *Allowed and the UI thread leaves it:* the carrier
posts from the reader and the port's and the ring's UI-thread cost goes. *Not allowed, or the UI thread stays:* that
share is the port's and the ring's price on Android, said so here and in the line doc.

*Sources (read 2026-12-25, quoted verbatim).* androidx.webkit, branch `androidx-webkit-release` at `0e29e75f6`
(`WEBKIT = "1.19.0-rc01"`; the shell uses 1.19.0-alpha04), `WebMessagePortCompat.java`: the class is annotated
`@AnyThread`, and of the callback "the application should be extra careful for thread safety since WebMessagePort
methods should be called on main thread"; `postMessage` names no thread. Chromium tag `162.0.8239.1` (the runner's
WebView is the 162 snapshot), `content/public/android/java/src/org/chromium/content/browser/AppWebMessagePort.java`:
"This object is not thread safe but public methods may be called from any thread.", and `postMessage` ends
`PostTask.runOrPostTask(TaskTraits.UI_DEFAULT, () -> { ... AppWebMessagePortJni.get().postMessage(mNativeAppWebMessagePort, messagePayload, sentPorts); });`.
The same `runOrPostTask` is there at `120.0.6099.338`, the floor. `content/browser/android/app_web_message_port.cc`
`AppWebMessagePort::PostMessage` starts `CHECK(runner_->BelongsToCurrentThread(), ...)` and does the payload's
`blink::EncodeWebMessagePayload`, the mojo serialization and `connector_->Accept` there. The framework's
`WebMessagePort.postMessage` reaches the same port (`android_webview/glue/.../WebMessagePortAdapter.java`:
`mPort.postMessage(new MessagePayload(message.getData()), ...)`).

*Reading (theory).* Posting from the reader is allowed: the conversion to a payload object and the port's checks move
off the UI thread, but the encoding, the copy into the mojo message and the send are a task on the UI thread whichever
thread posts, one task a message as before. Order holds: tasks posted from one thread to `UI_DEFAULT` run in the order
posted, and OkHttp calls a socket's `onOpen` and `onMessage` from its one reader thread. One behaviour moves: a message
read before the close and not yet on the UI thread was dropped by the old check at delivery, and is now sent.

*Change.* `Carrier.post` calls `port.postMessage` where it is, its `Handler` removed; nothing else changes.

*Predictions (theory), against the review's reading of runs 51829363867 and 51834925817 (UI thread alone, decode
off: `port` 1.93–2.18 s a GiB, `shared` 2.48–2.63, `wt` 0.06–0.07).* P-off-1: the UI thread a GiB of `port` and of
`shared` stays above 1.5 s, at least three quarters of before; refuted if either falls under 1.0, which would mean the
hop, not the send, was the cost. P-off-2: no visit loses or reorders a frame (`visit.json`'s exactness, every round).
P-off-3: `wt`'s and `ws`'s UI thread stay under 0.1 s a GiB. The run: `link-total-cost.yml` `[android]` as written,
five rounds in its seeded order, 1 GiB a visit; the main threads a GiB decide, processor time and peak memory beside.
Fixtures: one GitHub `ubuntu-24.04` runner's `android-36` emulator, as §Fixtures and limits; ratios between arms of
one run, and between runs only as ratios, never a phone's time.

### Results, run 51845614987 at `aeadd76c2`, 2026-12-25 (*measured*, one runner, ratios only)

WebView `162.0.8232.0`; five rounds, 40 visits, no miss; every decode-on visit 896 of 896 frames exact. The main threads
read apart in the fills' window (the UI thread is the app's thread whose tid is its pid), s a GiB, min–max over rounds
(`main-threads-apart.txt`; before: the review's reading of run 51834925817, the same reading):

| arm | decode | UI thread, before | UI thread, now | renderer's main, now | processor ratio to `wt`, before → now | peak PSS MiB, now |
|---|---|---|---|---|---|---|
| `port` | off | 1.90–2.00 | 1.08–1.14 | 0.36–0.38 | 1.22 → 1.18 | 374 |
| `port` | on | 1.84–1.89 | 1.09–1.15 | 0.64–0.68 | 1.11 → 1.11 | 446 |
| `shared` | off | 2.43–2.85 | 1.73–2.40 | 0.36–0.48 | 1.43 → 1.30 | 417 |
| `shared` | on | 2.05–2.20 | 1.54–1.64 | 0.64–0.72 | 1.17 → 1.11 | 458 |
| `wt`, `ws` | both | 0.05–0.08 | 0.05–0.08 | 0.34–0.71 | 1, 0.99–1.02 → 1, 0.99 | 272–366 |

*Since (2026-12-27):* `shared`'s 1.30 is the ring with a notice a write. With its journal, shared memory costs 0.45
and 0.79 of `ws`'s processor a GiB on one emulator ([`../../native/evidence/ring-fewer-notices.md`](../../native/evidence/ring-fewer-notices.md)
§Rerun 3) and 0.37 and 0.77 of `wt`'s on one S23 (§The S23 sitting; [`page-kept-whole.md`](page-kept-whole.md) §1).

*Predictions.* P-off-1 fails as written for `port` (1.11, under the 1.5 it named) and holds for `shared` (1.82); the
refutation it named (under 1.0) does not happen. So the hop was not free: the main looper's dispatch and the Java side
of the port were about two fifths of `port`'s UI thread and a quarter of `shared`'s; the rest is the send that
`AppWebMessagePort` puts on the UI thread itself. P-off-2 holds (no miss, every checked frame exact). P-off-3 holds.

*Verdict (scope: one emulator, WebView 162, between runs as ratios).* The carrier posts from the relay's thread, which
the port's source allows; the app's UI thread does not leave the path: about 1.1 s a GiB stays on it for `port` and
1.6–1.8 for `shared`, the price of Android's port, against 0.06 for the page's own WebTransport, about a tenth of
that thread during a fill at `port`'s 95–100 MB/s. No further fix is open to the app on this API: the send's thread is
Chromium's. The ring's remaining share is its one notice a write, which RING-FEWER-NOTICES measures.

## Owed

* The kit on the S23 (§The S23 sitting; §On a phone superseded), from a run at or after `aeadd76c2` (the carrier off the main looper; `3ab256512` the ring fixed) (the kit of run 51829363867 carries the ring's
  defect). Nothing here ran on a phone.
* Android's scheme carrier, if `port` and `shared` both fail the bar on the phone.
* iOS's own WebTransport as an arm once a runner has iOS 26.4.

## In plain words, for the owner

We wanted to know whether carrying the frames from the app's own network code into our page costs the phone much more
work than letting the page fetch them itself with WebTransport. We let the same page pull a gigabyte of the same
series over each link, with and without decoding, and counted every bit of processor time and memory the app and its
web view used, on an Android emulator and an iPhone simulator.

On Android, the simplest link, a WebSocket on the phone's own loopback, cost the same as the page's own WebTransport:
within a few percent, in both runs. Handing the frames to the page through Android's message port cost about the same
in one run and a fifth more in the other, so it sits right at the 10 % line we set; it also kept the app's main
thread busy a seventh to a sixth of the time while frames flow, which a phone could feel as a less smooth scroll. Handing
the frames over from the network thread instead cut that by about two fifths, to a tenth; the rest is Android's own
work and cannot be moved by the app. Shared
memory, which on paper copies least, cost the most: about 40 % more work at full speed, 17 % more with decoding.
*Since 2026-12-27*: that was before the app stopped sending a message for every piece; since then shared memory costs
the least, on the emulator and on the S23 alike.

On the iPhone simulator, the app's own scheme cost the same as the loopback WebSocket. We could not compare it with the
page's own WebTransport there, since the simulator's iOS is too old for it.

Two cautions. These are an emulator's and a simulator's numbers, so only the order of the links holds, not the times;
the phone kit is ready to run on the S23 in under 25 minutes and will say whether the port stays on the right side of
the line. And our stand-in for the app's network part adds one hop a real app would not have, so a built app should
do no worse than this.

Along the way three faults in the trial's link code were found and fixed: the shared-memory ring could overwrite
frames not yet read (three corrupted frames in one run), the app link never answered the page's status request, and it
did not mark itself closed the way the release's WebSocket client now does.

*Added 2026-12-26:* the phone's visit is ready. One command on a laptop runs every link on the S23 in under 25 minutes,
with the phone serving its own frames, so no network and no mobile data are used; if the cable comes out, the same
command picks up where it stopped. At the end it prints a table and one sentence: whether the simple local socket is as
good as the page's own WebTransport on that phone, or which of the two leaner links should replace it. The rehearsal on
an emulator worked end to end; its numbers are not a phone's.
