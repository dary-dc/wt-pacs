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
   [`connection-migration.md`](connection-migration.md)): the page `built`, a paced fill, Wi-Fi off 8 s after the dial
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
mobile data torn down, or Chrome closing it, is **not read here**.

**What the NAT hid** (*measured*). The server saw every session from the runner's loopback, each from its own port:
22 sessions, one remote each. It cannot tell which network a session came over, nor a guest-side change that keeps its
socket; a move would still have shown as a new port, and there was none.

**Limits.** One runner, one image, one Chrome; the times in the rows are the runner's and are not quoted. The page's
one diagnosis load, before the rounds, stayed open in its tab: its re-dial falls in round 0 (3 sessions there, 2
in every other round); it adds no move and changes no outcome.

**Verdict, with its scope.** The pilot **fails at check 3**: Chrome 133 in this emulator dies at Wi-Fi lost as the
phone does, but rides mobile data through Wi-Fi's return, which the phone did not. So the event-order study does not run
on the emulator ("not run, the pilot failed"); the in-app study needs checks 1 and 4 only, which pass, and may run on
this image and this Chrome.
