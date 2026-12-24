# Does Chrome in an Android emulator on a CI runner react to a Wi-Fi to mobile switch as the phone did?

*Pre-registered 2026-12-22 by the queue row that builds the workflow, before any run; the protocol is the queue's, quoted
in §Protocol, not rewritten.*

## The decision

Two later studies would run on an emulator instead of a phone: the order of events a page sees at a network switch, and
whether a page inside an Android app can run the client and reach a native part. They may rest on the emulator only if it
behaves as the phone did where both can be seen.

| outcome | what it leads to |
| --- | --- |
| all four checks pass | the event-order study runs on the emulator; the in-app study runs too (it needs checks 1 and 4 only) |
| check 1 or 4 fails | neither runs on the emulator ("not run") |
| check 2 or 3 fails, 1 and 4 pass | the event-order study is not run; the in-app study may still run |

## Protocol (the queue's brief, quoted)

> Pre-registered pass, all of: (1) the emulator has Wi-Fi and mobile data as two networks with two addresses, read from
> `dumpsys connectivity`; (2) Wi-Fi off by `svc wifi disable` moves the default to mobile, and back; (3) the lab page's
> WebTransport session **dies and is re-dialled once at every switch**, as the phone's did in 8 of 8 rounds on
> 2026-12-21 (`docs/phone-rows/raw/2026-12-21/phone-network/a-migration/` [on `claude/work-ledger` at `89eb0a301`]), in at least 10 switches each way; (4) the
> browser's version and the certificate route it needed are recorded. Fail any: say which, stop, and the two rows that
> need it end "not run". A server on the runner may see one address for both networks (the emulator's NAT): find out and
> say what that hides. *Rules out:* any claim on time.

**How each is read.**

1. `dumpsys connectivity` before any switch: two networks, one `WIFI` and one `CELLULAR`, each with its own IPv4
   address on its own interface. Addresses are kept in the rows with their last octet masked.
2. `svc wifi disable`, then the default network named by `dumpsys connectivity` polled up to 30 s: it must become the
   `CELLULAR` one; `svc wifi enable`, polled the same way: back to `WIFI`. Three times, before the page runs.
3. [`handover.py`](../../../lab/session-survival/handover.py) unchanged, as on the phone (§5 of
   [`connection-migration.md`](connection-migration.md)), but its pace: here 60 asks 500 ms apart, a 30 s fill, where the
   phone's protocol paces the fill over 60 s (`--pace <60000 / frames>`) (*corrected 2026-12-22*, after the counted run:
   this read "unchanged" without the pace); the page `built`, a paced fill, Wi-Fi off 8 s after the dial
   and on at 20 s (the tool switches by `cmd wifi set-wifi-enabled`, the phone run's command, which drives the same
   Wi-Fi switch as `svc wifi`); **10 rounds**, so 10 switches each way. Pass: every switch's outcome `died` with
   exactly one re-dial, no round `void`. A `moved`, a `kept`, two re-dials or a void round fails it; misses are
   reported, not rerun.
4. The browser's package and version (`dumpsys package`) and DevTools' `/json/version`; the certificate route is the
   page's own: `serverCertificateHashes` over a self-signed ECDSA certificate, the page on `localhost` through
   `adb reverse` (a secure context), the session over the emulator's network to the runner. If Chrome needed a flag,
   it is named.

**Predictions** (*theory*). (1), (2): the emulator's images since API 30 carry a virtual Wi-Fi beside the radio's data
network, so both pass. (3): Chromium's WebTransport client has no migration path
([`connection-migration.md`](connection-migration.md) §2), so each switch should end the session and the downloader
re-dial once; **refuted** by a `moved` or a `kept`. The emulator's NAT (slirp) gives each guest socket its own host
port, so a session that moved inside the guest would still show the server a new `remote` port, and `moved` stays
visible; what the NAT hides is *which* network a packet came over (both arrive from the runner's loopback) and any
address change that keeps the guest's socket.

**Fixtures and limits.** GitHub's `ubuntu-24.04` runner with KVM; the emulator image
`system-images;android-36;google_apis;x86_64` and its bundled Chrome (no store, so its version is the image's);
*corrected 2026-12-22 before any counted run* (§Setup runs): *was* "`android-34`", whose Chrome 113 cannot open a
session with this server; the
server built `--features telemetry` from this commit, path rows every 200 ms; a synthetic series of 60 frames of
100 KB, asked one every 500 ms. One runner, one image, one browser build: a pass speaks for this image, not for every
emulator. No time from it is a phone's. A run that fails before round 0 is a setup failure: fixed and run again, it
counts nothing; the first run that reaches round 0 is the counted run.

## Setup runs (count nothing)

Each failed before round 0; every one is in the workflow's run list on this branch.

| run | failed at | fixed by |
| --- | --- | --- |
| 1 | the emulator would not start: no `libpulse0` on the runner | installed |
| 2, 3 | the emulator found no AVD | one AVD home for `avdmanager` and the emulator |
| 4 | `handover.py` evaluated a new tab before its page loaded (Chrome 113) | `ready()`: not ready yet, tested and mutated |
| 5, 6 | the page dialled `127.0.0.1`: `dev-server.py` writes its own transport file unless given one | `--transport` |
| 7, 9 | `net::ERR_METHOD_NOT_SUPPORTED`: the server refused the page's origin (`http://localhost:8792` is not the host it dials) | `--allow-origin` |
| 8 | `android-37.2`, the newest image listed: no Wi-Fi or connectivity service after boot | boot waits for both services |
| 10 | cancelled when run 9's server log named the cause | — |
| 11 | `android-34`, origin admitted: Chrome 113 closes the connection's control stream at once (the server logs `ClosedCriticalStreamError`), and the page reads `ERR_METHOD_NOT_SUPPORTED` again | `android-36`, Chrome 133 |

*Corrected 2026-12-22, before the counted run.* After run 9 this page read the failure as the origin alone and put the
image back to `android-34`. Run 11 showed both: Chrome 113 also fails the HTTP/3 handshake with this server (*measured*,
one run; which setting it rejects is not read), so the image is `android-36`.

## Results, 2026-12-22 (*measured*, the counted run)

Run 12 of the workflow, at `fbf355003`; Android 16 image (`android-36`), Chrome `133.0.6943.137`; 10 rounds, one arm
(`built`), no round void, no page failure. Raw rows: [`emulator-network-switch/2026-12-22/`](emulator-network-switch/2026-12-22/).

| check | read | verdict |
| --- | --- | --- |
| 1. two networks | `WIFI` on `wlan0` and `CELLULAR` on `eth0`, two distinct IPv4 addresses | pass |
| 2. default follows `svc wifi` | 3 of 3 off: default `CELLULAR`; 3 of 3 on: default `WIFI`, each within the 30 s poll | pass |
| 3. every switch dies and is re-dialled once | Wi-Fi to mobile: **10 of 10 `died`**, one re-dial each, as the phone's 8 of 8. Mobile to Wi-Fi: **10 of 10 `kept`**, no re-dial and no move, where the phone's were 8 of 8 `died` | **fail** |
| 4. browser and certificate route | `com.android.chrome` 133.0.6943.137, the image's own; `serverCertificateHashes`, no certificate flag (the only flags skip Chrome's first-run screens); the server had to admit the page's origin (`--allow-origin`), since the page comes over `adb reverse` from `localhost`; Chrome 113 (`android-34`) cannot open a session with this server | recorded, pass |

**Why the return differs** (*measured*, then *derived*). The emulator's cellular network kept one network id through
all 13 switches and was still up after the last round (`default-switch.jsonl`; after the last round, the closing `dumpsys` still listed
it beside Wi-Fi): Android never tears it down when Wi-Fi comes back. So the session re-dialled over mobile data keeps working
on its own network, and nothing ends it while the page reads. On the phone something ended that session at the return:
mobile data torn down, or Chrome closing it, is **not read here**. Three differences from the phone's run could each give
this `kept` (§Limits): the browser (133 against 158), the window (the re-dialled session watched about 10.7 s after the
return, the phone's about 39 s; the phone's re-dial came 6.5 s after its command and this emulator's default took 6.0 to
7.2 s to come back in check 2, so the window probably covers the phone's mechanism, by about 3.5 s, but when the default
came back inside a round is not recorded), and `mobile_data_always_on`, unread.

`networks.json`'s `distinct_ipv4: 2` rests on the tool, which reads the addresses before masking (and is tested):
both mask to `10.0.2.x`, so no kept row recomputes it. The closing and opening `dumpsys connectivity`, masked, are kept
beside the rows (`connectivity-before.txt`, `connectivity-after.txt`, from the run's artifact; *added 2026-12-22*).
`server.log` is the server's output with its terminal colour codes stripped; every other file is as the run wrote it.

**What the NAT hid** (*measured*). The server saw every session from the runner's loopback, each from its own port:
22 sessions, one remote each. It cannot tell which network a session came over, nor a guest-side change that keeps its
socket; a move would still have shown as a new port, and there was none.

**Limits.** One runner, one image, one Chrome; the times in the rows are the runner's and are not quoted. Three
differences from the phone's run, each able to give the return's `kept` on its own, were neither named nor ruled out
before the verdict (*added 2026-12-22*, after the review): **the browser**, Chrome 133 here against the phone's Chrome 158
(`network-change.md` §Fixtures), 25 majors apart in the code that reacts to a default-network change; **the round's
length**, 30 s fills against the phone protocol's 60 s, so the session re-dialled over mobile data was watched about
10.7 s after Wi-Fi's return (its path rows end 10.6 to 10.8 s after the return's command) where the phone's was watched
about 39 s; **mobile data always on**, Android's `mobile_data_always_on`, unread on the emulator and on the phone, which
alone would keep the cellular network up. §Re-check runs the first two at the phone's and reads the third. The page's
one diagnosis load, before the rounds, stayed open in its tab: its re-dial falls in round 0 (3 sessions there, 2
in every other round); it adds no move and changes no outcome.

**Verdict, with its scope** (*rewritten 2026-12-22* after §Re-check). The pilot **fails at check 3**, on two browsers and
both paces: Chrome 133 in 30 s rounds and Chromium 162 in the phone's 60 s rounds each die at Wi-Fi lost as the phone
does (20 of 20) and ride mobile data through Wi-Fi's return (20 of 20 `kept`), which the phone did not (8 of 8 `died`).
The browser and the round's length are ruled out as the cause; the emulator keeps its cellular network up beside Wi-Fi
(`mobile_data_always_on` `1`, one cellular id throughout), so the return never reaches the session. So the event-order
study does not run on the emulator ("not run, the pilot failed"); the in-app study needs checks 1 and 4 only, which pass,
and may run on this image with either browser. Whether the phone's cellular network was torn down at the return, or
its setting differs, is **not read**: nothing here ran on the phone.

## Re-check, 2026-12-22 (pre-registered, pushed before the run)

*Why.* The verdict above closed the emulator without re-checking it for losing to its build (§Limits: three differences
from the phone's run, each able to give the return's `kept`). One run re-checks it; check 3 is read as before; misses are
reported, not rerun. *Rules out:* any claim on time.

**What changes, and nothing else.**

* **The pace: the phone's.** `--fill 60 --pace 1000` (`60000 / frames`, 60 frames): 60 s fills, Wi-Fi off at 8 s and on
  at 20 s as before, so the session re-dialled over mobile data is watched about 40 s after the return, as the phone's
  was about 39 s.
* **The browser: the newest Chromium that installs on an x86_64 image, from a sourced build.** Chromium's snapshot
  builder `AndroidDesktop_x64`, revision `1779747` (its `REVISIONS`: `got_revision` `c3980b7950b4`), file
  `chrome-android-desktop/apks/ChromePublic.apk` (package `org.chromium.chrome`) from
  <https://storage.googleapis.com/chromium-browser-snapshots/AndroidDesktop_x64/1779747/chrome-android-desktop.zip>;
  that builder's `LAST_CHANGE` read `1779747` at 02:10 UTC, and the bucket has no `Android_x64` builder (its
  `LAST_CHANGE` is `NoSuchKey`). Chromium, not Google Chrome: the same network stack is *theory*, not checked. Its
  version is read from the install (`dumpsys package`, DevTools' `/json/version`) with the zip's SHA-256. Chrome 133
  stays installed and is not started. If the APK does not install or its page cannot open a session, the run is a
  setup run, and the next one keeps Chrome 133, said so here.
* **`mobile_data_always_on`: read, not changed.** Android's connectivity service asks for a cellular network always
  when the setting is on or unset (*source code*, `packages/modules/Connectivity` main at `2519a787`,
  `service/src/com/android/server/ConnectivityService.java`): "`handleAlwaysOnNetworkRequest(mDefaultMobileDataRequest,
  ConnectivitySettingsManager.MOBILE_DATA_ALWAYS_ON, true /* defaultValue */);`". So stock Android keeps mobile data up
  beside Wi-Fi by default; the phone's value is unread and its vendor's default is not read. Turning it off here would
  make the emulator differ from Android's default, which the phone more likely runs, so it stays as found.
* **Read through the run.** `emulator_networks.py watch` every 2 s, from before round 0 to the last round's end
  (`watch.jsonl`): the default network, the cellular and the Wi-Fi network's ids, and `settings get global
  mobile_data_always_on` (`null` is unset, on by the source above). `emulator_networks.py rounds` (`rounds.jsonl`):
  per round, the reading before its start, the first after its end, and every cellular id seen inside it.
* **m3.** The job fails when `handover.jsonl` is empty, so a run that reaches no round is red in the run list.

**Predictions** (*theory*, not sourced past the quote above). Android keeps the cellular network up through the return
(setting unset or on), and Chromium's WebTransport client creates its socket once and names no network change (§2 of
[`connection-migration.md`](connection-migration.md)); so the return is expected `kept` again, the cellular id unchanged.
A `died` at the return refutes it.

| outcome | what it leads to |
| --- | --- |
| 10 of 10 each way `died`, one re-dial each | check 3 passes on this Chromium at the phone's pace: the event-order study runs on the emulator, with this build |
| the return `kept` (any round), the cellular id unchanged inside it | the fail stands, now for two browsers (133 and this Chromium) and both paces: the event-order study is not run on the emulator |
| the return `died` only after the cellular id changed or vanished | check 3 fails on the emulator's network, not the browser: said so, the study not run |
| any other mix, or a void round | check 3 fails; each round reported as it fell |

Rows: `emulator-network-switch/2026-12-22-recheck/`.

**Setup runs of the re-check** (count nothing; each failed before round 0, and the job went red as m3 asks).

| run | failed at | fixed by |
| --- | --- | --- |
| 13 (`170800c4e`) | Chromium `162.0.8232.0` installed and started, but DevTools' `/json/new` answered 500 ("Could not create new page"); `mobile_data_always_on` read `1` | the cell stops with the screen, the activity and DevTools' answer |
| 14 (`1f8a4951d`) | the screen: Chromium's notification-permission prompt over the tab | the permission granted before launch (`pm grant … POST_NOTIFICATIONS`), Back pressed once if a tab still cannot open |
| 15 (`56a4ae65c`) | no prompt, Chromium's tab on screen, and DevTools' `/json/new` still 500; Back then closed the browser | a refused new tab opens by a VIEW intent to the package DevTools names (`devtools.py` `open_tab`, tested and mutated); no Back |

*Pre-registered before run 16:* if it too fails before round 0, the next run keeps Chrome 133 (`android-36`'s own) at the
phone's pace, said so here, and the browser difference stays unchecked.

### Results of the re-check, 2026-12-22 (*measured*, the counted run)

Run 16 of the workflow, at `96af735fa`, the first of the re-check to reach round 0; `android-36`; Chromium
`162.0.8232.0` (`org.chromium.chrome`, the zip's SHA-256 `3772a701…f6883a` in `chromium.sha256`), its tabs opened by
a VIEW intent since it refuses DevTools' new tab (each intent landed in the running instance, `driver.log`); `--fill 60
--pace 1000`; 10 rounds, no round void, no page failure, 60 frames each. Raw rows:
[`emulator-network-switch/2026-12-22-recheck/`](emulator-network-switch/2026-12-22-recheck/) (`server.log` with its
colour codes stripped; the rest as the run wrote it).

| read | result |
| --- | --- |
| check 1 | `WIFI` on `wlan0`, `CELLULAR` on `eth0`, `distinct_ipv4: 2` (the tool's count, masked rows) |
| check 2 | 3 of 3 each way |
| check 3, Wi-Fi to mobile | **10 of 10 `died`**, one re-dial each |
| check 3, mobile to Wi-Fi | **10 of 10 `kept`**, no re-dial, no move: **fail**, as predicted |
| `mobile_data_always_on` | `1` in all 397 readings (`watch.jsonl`), before rounds 1 to 9 and after rounds 0 to 9; round 0 has no reading before it (the watch's first came 37 ms after its start) |
| the cellular network | id `101` in all 397 readings, inside every round and after it (`rounds.jsonl`): never torn down |
| the window | the default back on `WIFI` 4.6 to 6.8 s after the return's command (first reading on `WIFI`); the re-dialled session's path rows run on to 40.1 to 40.8 s after it, past the phone's re-dial at 6.5 s |
| the server | 20 sessions, one remote each, all from the runner's loopback |

*Derived.* At the phone's pace the session was watched about 34 s after the default came back to Wi-Fi and was never
ended; a newer browser made no difference. The setting reads `1` explicitly, and Android's own default would be on
(the source quoted above), so the emulator holds mobile data up by design; the phone's network state at the return is the
one difference left, unread.

**Limits.** One runner, one image, Chromium from a snapshot builder (not Google Chrome, not the phone's 158); tabs by
intent, not DevTools; the times are the runner's and only place events in order. Misses: none; no round rerun.

## Re-check with `mobile_data_always_on` at 0, 2026-12-22 (pre-registered, pushed before the run)

*Why.* Both counted runs kept the session at Wi-Fi's return, and in both the emulator's cellular network was never torn
down (`mobile_data_always_on` read `1`, cellular id `101` throughout). The phone's session died at the return. One
difference is left that the emulator can change: whether Android holds mobile data up beside Wi-Fi. *Decides:* whether
the emulator can stand in for the phone at a switch after all. *Rules out:* any claim on time.

**What changes, and nothing else.** The re-check above as run (run 16's code at `183f9c832`: `android-36`, Chromium
`1779747`, tabs by intent, `--fill 60 --pace 1000`, 10 rounds), with one step added after check 1's reading
(`networks.json`, `connectivity-before.txt`) and before check 2: `settings put global mobile_data_always_on 0`. The
setting and `persist.netmon.linger` are read before the change, after it and after the rounds (`always-on.txt`), and
`watch.jsonl` reads the setting and both networks' ids every 2 s through the rounds, as before. Check 2 therefore runs
with the setting at 0; its 3 cycles each way are its result under this setting. The workflow is a new file
(`android-emulator-data-off.yml` at `f16f7a738`, a one-run workflow); the pilot's is unchanged. Rows:
`emulator-network-switch/2026-12-22-data-off/`.

**Predictions** (*theory*; *source code*, `packages/modules/Connectivity` at `2519a787`,
`service/src/com/android/server/ConnectivityService.java`). With the setting at 0 the always-on mobile request is released
(`handleAlwaysOnNetworkRequest(mDefaultMobileDataRequest, ConnectivitySettingsManager.MOBILE_DATA_ALWAYS_ON, true /*
defaultValue */)` then takes its `handleReleaseNetworkRequest` branch). When Wi-Fi returns and becomes the default, the
cellular network no longer serves a request, lingers and is torn down when its linger ends: "`private static final int
DEFAULT_LINGER_DELAY_MS = 30_000;`", overridden by the property "`persist.netmon.linger`"; at its end "`if
(unneeded(oldNetwork, UnneededFor.TEARDOWN)) { // Tear the network down. teardownUnneededNetwork(oldNetwork);`". The
session's socket keeps the cellular address; with that network gone it has no path, so the session is expected to die
about 30 s after the return, inside the round's watch of about 40 s, and be re-dialled once over Wi-Fi. Wi-Fi off is
expected `died` as before, the cellular network brought up on demand (a new id per round). Refuted by: the cellular id
unchanged through a return (something else still requests it), or the session `kept` with the cellular id gone. That
the death comes later than the phone's (6.5 s) is expected and not a criterion: only the order of events is read here.

| outcome | what it leads to |
| --- | --- |
| 10 of 10 each way `died`, one re-dial each | the emulator stands in for the phone at a switch **with the setting at 0**; the event-order study's three questions run on the emulator with it |
| the return `kept` in any round | the emulator is closed for switches |
| any other mix, a void round, or no round reached after the setup runs | the emulator is closed for switches; each round reported as it fell |

Read beside the outcome, per round: the cellular ids seen (`rounds.jsonl`), and whether the return's death followed the
cellular id's disappearance.

### Results of the data-off re-check, 2026-12-22 (*measured*, the counted run)

Run 51066923732 of `android-emulator-data-off.yml` at `e81f54200`, the first and only run (no setup run); `android-36`;
Chromium `162.0.8232.0` (`org.chromium.chrome`, `chromium.sha256`), tabs by intent as before; `--fill 60 --pace 1000`;
10 rounds, no round void, no page failure, 60 frames each. Raw rows:
[`emulator-network-switch/2026-12-22-data-off/`](emulator-network-switch/2026-12-22-data-off/) (`server.log` with its
colour codes stripped; the rest as the run wrote it).

| read | result |
| --- | --- |
| the setting (`always-on.txt`) | found `1`, set `0`, `0` after the rounds; `0` in all 399 readings of `watch.jsonl`; `persist.netmon.linger` unset (so 30 s, by the source quoted above) |
| check 1 | `WIFI` on `wlan0`, `CELLULAR` on `eth0`, `distinct_ipv4: 2` (read before the change) |
| check 2, setting at 0 | 3 of 3 each way; the cellular network `101` stayed up through its fast cycles (Wi-Fi back 4.8 to 5.7 s each, inside the linger) |
| check 3, Wi-Fi to mobile | **10 of 10 `died`**, one resumption each (`summary.txt`'s `redials` counts resumptions), 0.3 to 1.3 s after the command; in rounds 3, 4 and 7 the first dial failed (`dial-failed` within 10 ms) and a second, about 1 s later, carried the session. The first `dial` row is 0.2 to 1.0 s after the command. Times here are the page's clock less the switch's `at` on the host's, not paired by `clocks.txt`; paired, each is 0.27 s later |
| check 3, mobile to Wi-Fi | **10 of 10 `died`**, one re-dial each, 34.2 to 35.3 s after the command (unpaired, as above): **pass** |
| the cellular network | `101` inside round 0 and then gone; from round 1 none before Wi-Fi off and a new id each round (`106` to `122`, even ids), brought up on demand as predicted (`rounds.jsonl`) |
| the order at the return | default back on `WIFI` 5.5 to 6.9 s after the command (first reading); the cellular id last seen 32.7 to 34.5 s, first absent 34.7 to 36.5 s (the watch's host clock); the re-dial falls between those two readings in all 10 rounds with the page's times unpaired, in 8 of 10 paired by `clocks.txt` (emulator less host, −271 ms), where rounds 5 and 6 put it 0.13 and 0.15 s after the first absent reading: the order is inside the pairing's error in those 2 (*corrected 2026-12-22, on review*: this said all 10 and named no pairing) |
| the server | 30 sessions, three a round, all from the runner's loopback (`path.jsonl`); 20 ended "`connection lost: timed out`" (`server.log`), the two deaths a round |

*Derived.* The re-dial at the return comes about 28 to 30 s after Wi-Fi became the default, inside the 2 s gap in which
the cellular network went away (every round unpaired, 8 of 10 paired, the other 2 within 0.15 s of it): the cellular network's teardown at the end of its linger is what ends
the session, as predicted. The watch reads every 2 s, so it does not order the two inside that gap. The phone's death at
the return came at 6.5 s; whether the phone runs with the setting off, or ends the session by another path, is not read.

**Verdict, with its scope.** By the table pre-registered above, the emulator stands in for the phone at a switch **with
`mobile_data_always_on` at 0**: each switch ends the session and one re-dial follows, as on the phone. Scope: one runner,
one `android-36` x86_64 image, Chromium 162 from a snapshot builder (not Google Chrome, not the phone's 158), the
emulator's NAT (the server sees one address for both networks), 10 rounds at the phone's pace. At Wi-Fi's return the
emulator gives a 30 s window, the linger, in which both networks are up and the old session still answers; the phone's
window is unread. No time here is a phone's. Misses: none; no round rerun. *Since:* the event-order run on the same setup
had one return `kept`, its `built` round 2, the cellular network up past the round's end
([`switch-event-order.md`](switch-event-order.md)); across both runs 29 of 30 `built` returns `died`.
