# Session survival on a phone: handover, screen lock, the idle radio, a long outage, pre-registered

*Written 2026-12-06, before any row.* Transport's open question T8 (the V0 inventory on the work ledger, §1): does the release's
session survival hold on one Android phone on a real link, and do its two deadlines, `stallMs` 3 s and `dialMs` 5 s, suit a
phone. Nothing here has been run on a phone; every number below is labelled **measured** (with its rig), **derived** or
**theory**.

```text
laptop ── USB (adb reverse 8765) ──▶ phone's Chrome ── Wi-Fi or mobile network ──▶ HOST  UDP 4433 view, 4434 exact
  the page host, 127.0.0.1:8765       the release's page, one series open           (deploy/README.md)
  adb: radios, screen, the record     the downloader's record read over DevTools
```

The page comes over USB, so turning a radio off cuts the sessions and never the page. HOST is an argument, never written here.

## What the client does today, read from the source

Read at `claude/release-2026-12-07` `972b5fe3b` (`client/transport/downloader.js`, `consumer.js`, `client/view/controller.js`) and
`docs/ARCHITECTURE.md` §Session survival at `claude/lossless-back` `6e822654a`:

1. **Death is silence.** No byte for `quietMs` while frames are owed, and the session is re-dialled (`watch`). `quietMs` starts at
   `stallMs` (3 000 ms) at the downloader's `start` and **doubles at every re-dial the silence causes; nothing resets it** within
   that open. A session Chromium itself closes is resumed at once (`lost(false)`), without doubling.
2. **The triggers re-read the silence and decide nothing else**: `online`, `offline`, `navigator.connection` `change` in the
   worker; `visibilitychange` (to visible), `pageshow`, `freeze`, `resume` from the page.
3. **Re-dial**: up to `tries` (5) dials since a frame last arrived, `redialMs` (1 000 ms) apart; a dial whose `ready` has not
   settled by `dialMs` (5 000 ms) is closed, and `dialMs` doubles to at most 120 s, back to 5 s once a session opens. Then every
   owed frame is failed as *lost*.
4. **The view asks a lost frame once more; lost again, it is withheld for the session** (`refused`, `#lostOnce`): its slice is
   blank until the page is reloaded. An exact (lossless) ask that is lost is never withheld: it waits, labelled *Not ready*, and
   is asked again every 1 s while the slice is under the hand or in the want (`docs/client/design.md` §Decided).
5. **Chromium**: no QUIC migration for WebTransport and no TLS resumption on a re-dial (source read, and 0 PSKs in 216 dials,
   *measured*, `docs/ARCHITECTURE.md` §Resumption and 0-RTT): every handover is a cold dial. It pings an idle session every
   15 s and advertises a 30 s idle timeout (*measured*, headless Chromium 141, loopback, `docs/adr/transport-idle-sessions.md`).
   With frames owed and the path gone it closes the session at about **6.55 s** (*measured*, n = 7, relay). From a host's second
   failed handshake on, it holds each new dial `10 * (1 << (pending - 1))` ms times 0.5 to 1.5, at most 60 000 ms, each failure
   pending for `base::Minutes(5)` (`content/browser/webtransport/web_transport_throttle_context.cc`, Chromium main, read
   2026-12-04, quoted in `docs/ARCHITECTURE.md` §Re-dial and re-issue).

What the relay already measured (headless Chromium, the downloader against series-server through `link_impair.py`, 428 KB frames;
`docs/ARCHITECTURE.md` §Detection by the bytes): a cut path noticed at **3 016 ms** [3 012–3 028], the resume ~180 ms more; a radio
cell (80 ms, ordered jitter, Gilbert–Elliott loss) **a false re-dial in 3 of 7 fills**, all completed; `lte-good`'s bursts silent up
to 9.3 s with the session alive, 2 to 12 re-dials a cell and no frame failed (`client/README.md`, the ask's deadline). The outage with the
server down (headless Chromium, loopback, `us_cine_smoke`, exact asks only, 2026-12-05): a pressed slice lossless **0.5 to 35 s**
after the server returned, the slow case the browser's throttle.

## Fixtures

One Android phone with Chrome stable, a SIM with data, USB debugging on; the laptop of `round-3-mobile.md`; a host serving the release
as `deploy/README.md` runs it, with a certificate the phone trusts. Series `dbts_b1-q8-g8` (the view, 50 frames, 23.2 MB) and `dbts_b1`
(exact, 107.4 MB), written by `scripts/demo-series.sh … dbts_b1`. **Limits**: one phone, one place, one carrier, one Wi-Fi; on USB the
phone is charging, so Doze does not run unless forced (cell L-doze); radios switched by command are a clean break, not a walk out of
range (cell W is the walk, optional); nothing here generalises past that phone and those links.

## The cells, in priority order

Each cell names what it opens, what is done to the link, how many runs, and the prediction. One open a run; the page reloaded
between runs. **t0** is the moment the action starts, from the laptop's clock, written beside the phone's (`adb shell date +%s%3N`).
**A run counts only if frames were owed at t0**: fewer frames arrived before t0 than the open asks, and one arrived in the
second before t0. Otherwise nothing was on the wire to lose, the run is void and is run again (*corrected 2026-12-06 by its
review*: with the view's 23.2 MB on a strong Wi-Fi the fill could end before the radios went off, and O would pass for no reason).
Each run starts with both radios set to the cell's starting link (`svc wifi`, `svc data`), whatever the last run left.

| cell | open | action | runs |
| --- | --- | --- | --- |
| **O**, a long outage during the fill | the exact series, `delivery=exact` (a fill that outlasts the cut, as H1) | both radios off at the 10th frame for 10, 60 or 300 s, then Wi-Fi on | 2 each, order 60, 10, 300, 300, 10, 60 |
| **O-press**, a long outage after a press | the view, filled; Lossless pressed on the current slice at t0 | both radios off 1 s before the press, for 10, 60, 300 s | 2 each, the same order |
| **H1**, Wi-Fi to cellular | the exact series, `delivery=exact` (a fill of ~107 MB outlasts the cut) | Wi-Fi off at the 10th frame | 5 |
| **H2**, cellular to Wi-Fi | the same, opened on cellular | Wi-Fi on at the 10th frame | 5 |
| **H3**, four handovers in one open | the same | Wi-Fi off, on, off, on, 20 s apart from the 5th frame | 3 |
| **L**, screen lock during the fill | the view | screen off at the 5th frame for 10, 60, 300 s, then on and unlocked | 2 each |
| **L-doze**, lock with Doze forced | the view, filled | screen off, battery unplugged by command, `deviceidle force-idle`, 120 s; then reset, on, a press | 3 |
| **I**, the idle radio | the view, filled, on cellular | no input for 10, 60, 300 s, screen on; then a press and a step outside the window | 3 each |
| **S**, still and moving silence | the exact series on cellular | none: the fill whole, the phone still; then again carried indoors and out | 3 still, 3 moving |
| **W**, the walk (optional, the owner's) | the exact series on Wi-Fi | walk out of the Wi-Fi's range during the fill | 3 |

Data on cellular (*derived*, a whole fill an open as the upper bound): H1 to H3 and S about 107 MB a run, 1.5 GB; O, O-press, L, I
under 25 MB a run, 0.6 GB. About 2.1 GB; with less, cut S to 2 and 2 and H1, H2 to 3, never a cell below 2 runs.

## The record of each run

From the page over DevTools (`adb forward tcp:9222 localabstract:chrome_devtools_remote`), every 250 ms and at each event: the view's
and the exact downloader's `stats()` (`resumedAt`, `closed`, `inFlight`, `recycledAt`), each frame's arrival time, the view's events
(`failed`, `waiting`, `withheld`), `navigator.connection.type`, `document.visibilityState`. From the phone at t0 and each 5 s:
`dumpsys connectivity` (the default network's transport only), `dumpsys power` (`mWakefulness`), `dumpsys deviceidle` (the state).
No operator, cell, place or address is written. Derived per run: **noticed** (t0 to the first resume, or to the frames failed),
**back** (t0 to the first frame after it), **false re-dial** (a resume in a cell where no cut was made, S, I or L, with no
network change seen in the 10 s before it: the page cannot see whether Chromium had closed the session, since the consumer's
`stats().closed` is the client's own closure and stays null through every resume; *corrected 2026-12-06 by its review*), **withheld** (count), **fill completed** (yes or no, its time).

## Predictions, before any row

| cell | prediction | label, from |
| --- | --- | --- |
| O, 10 s | likely **frames withheld**: detection 3 s, then five dials that fail at once with no network, 1 s apart, so the owed frames are failed at about 8 s and their one re-ask, still down, fails too | theory, from items 1, 3, 4 |
| O, 60 and 300 s | **every frame not yet arrived is withheld; the fill does not complete when the network returns**, its slices blank until a reload | theory, items 3 and 4 |
| O-press, any | the pressed slice *Not ready* through the outage, lossless after the network returns, within the throttle's longest hold, 90 s | measured on loopback 0.5–35 s; theory for the phone (whether a dial with no network counts as a failed handshake in Chromium's throttle is not read) |
| H1 | noticed **≤ 3.2 s**: at once if Android errors the old socket and Chromium closes, else the silence's 3.0 s; back = noticed + one cold dial on cellular + one frame; 0 frames failed, 5 of 5 fills completed | measured on the relay (3 016 ms); theory for which of the two |
| H2 | the session on cellular survives until Android stops the old network, then as H1; or the fill completes on cellular first | theory (Android's handling of the old network not read here) |
| H3 | if each handover is detected by silence, the k-th is noticed at **3, 6, 12, 24 s**; if Chromium closes each, all four within 3.2 s | item 1, read from the source |
| L, 10 s | either bytes keep coming under the lock (no resume) or **one re-dial at unlock**, the silence measured across the lock; 0 frames failed | theory, item 2 |
| L, 60 and 300 s | the session alive at unlock if the network process kept pinging (15 s), else one re-dial; 0 frames failed unless the worker ran its re-dials into a dead network while locked | theory |
| L-doze | the session dead after Doze; one re-dial at the press, back within one dial and one frame | theory (Doze suspends apps' network access; not read at source here) |
| I, any | **no re-dial**: Chromium's 15 s ping keeps the session and the carrier's mapping (RFC 4787: "A NAT UDP mapping timer MUST NOT expire in less than two minutes"); the press's frame within one round trip, the radio's wake-up and the frame | measured on loopback for the ping; theory on the phone |
| S | still: no false re-dial; moving: false re-dials of the radio cell's kind (3 of 7 fills on the relay), each costing a dial and the frame in progress, no frame failed | measured on the relay; theory for this phone |
| `dialMs` 5 s | no cellular dial closed by it on an unloaded link; on a loaded one a cold dial is about two round trips plus DNS, 0.9–3.7 s at the loaded round trips of 0.44–1.85 s, and one lost Initial adds a probe timeout ("handshakes starting with a PTO of 1 second", RFC 9002 §6.2.2), so one closed dial a cell is possible, retried at 10 s | derived from `claude/cell-profiles:docs/transport/link-profiles.md` §5 (relay forms from published measurements) |

## The rule

* **O or O-press: any frame withheld, or any pressed slice not lossless 90 s after the network returns, is a defect for V0** (a
  *must* to fix, not a tuning question). The theory above expects O to fail.
* **`stallMs` 3 s suits this phone** when H1 is noticed within 3.5 s in every run and S-still has no false re-dial. A false re-dial
  in S-moving costs one dial and is accepted unless any frame fails; more than one false re-dial a minute of fill calls for a wait
  derived from the fill's own pace (not built; `docs/ARCHITECTURE.md` §The measurement this owes).
* **The doubling**: H3's fourth handover noticed later than 10 s calls for resetting the wait once a frame arrives (one line in
  `watch`'s owner, a proposal with its review).
* **`dialMs` 5 s suits** when no dial is closed by it in H1, H2, L-doze and I on this link, or when each closed dial's retry opens.
* **L**: a re-dial at unlock whose old session was still open is a false re-dial, counted as S's are.

## Run it (commands)

Step 0 checks the phone answers each command (not checked here; Android 10 and later, from the shell user, no root):

```bash
adb get-state                                   # device
adb shell svc wifi disable && sleep 3 && adb shell dumpsys connectivity | grep -m1 'Active default network'
adb shell svc wifi enable
adb shell svc data disable && adb shell svc data enable
adb shell input keyevent KEYCODE_SLEEP && sleep 2 && adb shell dumpsys power | grep mWakefulness   # Asleep
adb shell input keyevent KEYCODE_WAKEUP && adb shell input keyevent 82                             # Awake, unlocked if no PIN
adb shell dumpsys battery unplug && adb shell dumpsys deviceidle force-idle && adb shell dumpsys deviceidle get deep
adb shell dumpsys deviceidle unforce && adb shell dumpsys battery reset
adb reverse tcp:8765 tcp:8765 && adb forward tcp:9222 localabstract:chrome_devtools_remote
```

The actions per cell, each after the page reports the frame it waits for:

```bash
radios_off() { adb shell svc wifi disable; adb shell svc data disable; }    # O, O-press
radios_on()  { adb shell svc wifi enable; }
handover_to_cell() { adb shell svc data enable; adb shell svc wifi disable; }   # H1, H3
handover_to_wifi() { adb shell svc wifi enable; }                              # H2, H3
lock()   { adb shell input keyevent KEYCODE_SLEEP; }
unlock() { adb shell input keyevent KEYCODE_WAKEUP; adb shell input keyevent 82; }
```

The driver that opens the page, waits for the frame, runs the action at t0, samples the record and writes one JSON row a run is
`lab/devices/survival.py` (*built 2026-12-06*; `lab/devices/README.md` §The survival driver), with a dry run against
`lab/devices/fake_adb.sh`:

```bash
python3 lab/devices/survival.py phone target/survival --dial HOST              # every cell, in this page's order
python3 lab/devices/survival.py phone target/survival --dial HOST --cells O,H1  # some; the same command goes on where it stopped
```

After the run: the rows and their read in `docs/phone-rows/raw/survival-<date>/`, the verdict per cell with its scope, against each
prediction, misses included. The loopback analogues' rows and read: `docs/phone-rows/raw/survival-loopback-2026-12-06/`.

## Fixtures and limits of this page

Read only: the sources named above at their commits; nothing run, on a phone or anywhere. The Android commands are the platform's
shell services as commonly used, not checked on this phone (step 0 checks them). Not covered: WebKit (its own device check), several
series on one link, a carrier's NAT that breaks RFC 4787, the WebSocket arm (`?client=ws`), a server restart during an open
(`docs/ARCHITECTURE.md` §An open page follows a server restart).
