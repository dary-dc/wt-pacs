# A network change while a frame is on the wire: does it arrive exact, once, and what is sent again?

Pre-registered 2026-12-24, before the first counted run; Android 16 emulator on
GitHub's runners; behaviour only. The front page's frame: [`../README.md`](../README.md).

## The decision

Each way's cell *not known, the cheapest settlement* that reads "a change with a frame on the wire": every way so far
was seen at a network change with nothing left to fetch. The outcomes, per way:

| outcome | what it leads to |
| --- | --- |
| the frame painted exact, once; at most the frame's own bytes sent again | the cell moves to *shown possible*; nothing to do |
| exact, with more than the frame's own bytes sent again (a fill asked twice, say) | a waste the network pays: a fix row named, simplest form first |
| not painted within the page's own wait, or not exact, or painted twice | a defect: a fix row |

The ways run, the ones whose trials exist on Android:

* **The page kept with the port** (way c): the shipped viewer in the shell's WebView, its frames through the port from
  the shell's socket to a relay on the host, the native part's stand-in (*viewer-without-socket*, at `63d2333c8`).
* **The scheme's and the loopback's part** (ways a and b): on Android their part is that same socket to the relay; the
  page's own link (a loopback socket, a scheme) never crosses the network. The port's run stands for the part; the
  page's link is not run here (the scheme cannot start the page on Android, *viewer-without-socket* §The page).
* **The WebView's own HTTP/3** (way e): already measured with a body on the wire, read here, not run again.
* **Compose**, standing for the ways with no web view (one Rust session under React Native, Flutter and Compose), at
  the trial's commit `91cd4ac4e`.

iOS: not possible on the simulator, which shares the Mac's network and has no switch to emulate.

## Predictions (theory)

* **The port.** At Wi-Fi's loss the shell's socket to the relay dies (as in every earlier change), the page re-dials
  through the port and asks the owed frame again from its start: painted exact, once; bytes sent for the ask up to
  1 + the part sent before the change, per byte needed. At Wi-Fi's return the default network moves while cellular
  stays up: the socket on cellular may live (nothing sent again) or be closed by the shell (as at the loss). Refuted
  by: the slice not painted, a frame counted twice, or more than two frames' bytes for one ask.
* **Compose.** The session re-dials make-before-break on the system's word; the frames the old session had asked are
  owed and asked again on the new one: the fill exact, 56 of 56; bytes over the visit above its plain twin's by about
  the frames then in flight. Refuted by: the fill not exact, or the whole fill asked again (change ÷ plain near 2).
* **HTTP/3 in the WebView.** Chromium migrates a connection with a request open: the body goes on, nothing asked again.

## The fixture

`dbts_a1`, 56 frames of 1142 × 1785, 12-bit HTJ2K with digests, made by `scripts/demo-series.sh` in the run. One
x86_64 Android 16 emulator (`google_apis`, Pixel 6), its own WebView for the port. The change is the emulator's own:
`svc wifi disable`, the default network then cellular; `svc wifi enable`, Wi-Fi again.

**On the wire.** The leg the change cuts (the relay's port 47100 for the port; the server's 4433 for Compose) goes
through a token bucket on the runner's loopback (`lab/app-change-frame/shape.sh`), at the rate that holds the series'
mean frame 2 s on the wire (`rate.py`: the series' bytes ÷ its frames). The change is made once 64 KiB have left on that
leg since the ask (the go, for Compose). The bucket's counter is the bytes sent, IP and transport headers included.

**What it lacks.** The port's part is TCP to a relay on the host, not the product's QUIC part; the two networks are
the emulator's on one host's NAT, not a carrier's; the bucket shapes rate only (no loss, no delay of its own). No time
from it is a phone's.

## Protocol

Per way, a **change visit** and its **plain twin** (the same asks, no change) in pairs, the pair's order seeded
(`random.Random(20261224)`, a shuffle per pair):

* **The port**, 6 pairs: `plain change change plain change plain change plain plain change change plain`. A visit:
  the page at `?fill=0`, its first frame; slice 20 asked, Wi-Fi off once its frame is on the wire (change visit);
  slice 40 asked, Wi-Fi on once its frame is on the wire. Each slice's result is the page's own (`drive.js` `ask`: painted
  within 20 s, `received` before and after, the page's status `exact` and `not exact`); a screenshot 1 s after the
  change is what the reader sees meanwhile.
* **Compose**, 3 pairs: `plain change plain change plain change`. Both are the app's change visit (frame 0 alone, then
  the rest on the runner's go); in the change visit Wi-Fi off once 64 KiB of the fill have left, on 20 s later, a
  screenshot 1 s after each. The plain twin waits out the app's 120 s for two network changes, recorded as its error.
* **HTTP/3 in the WebView**: run `51294237620`'s `fetch-fill` rows (*viewer-without-socket*), 10 rounds per WebView.

Read per change: **on the wire** (64 KiB left and the frame not yet arrived at the change; else a miss, reported and not
counted); **exact, once** (painted, `not exact` unchanged, `received` up by one); **meanwhile** (the screenshot);
**bytes** (the ask's bytes in the change visit ÷ the same ask's in its twin, both IP-level, so the ratio is bytes sent
for each byte needed; for Compose the visit's). A setup run (`[setup]`, one pair per way) checks the drivers first; its
rows are kept apart and not counted.

## HTTP/3 in the WebView, read from its rows (measured 2026-12-23, read 2026-12-24)

Run `51294237620` at `12065d4d1` (*viewer-without-socket*'s rows, `h3-stock/` and `h3-snapshot/`): the stand-in page
`fetch-fill` in the shell's WebView, 60 frames of 100 KiB random bytes as one range `GET` of 6 144 000 bytes, the lab
door pacing its chunks 500 ms apart, so the body is on the wire for the whole fill; Wi-Fi off, then on, 12 s apart.

| WebView | changes | a request open at the change | moved | frames whose SHA-256 differs | `GET`s asked again |
| --- | --- | --- | --- | --- | --- |
| stock 133 | 20 | 20 | 20 | 0 of 600 | 0 |
| snapshot 162 | 20 | 20 | 20 | 0 of 600 | 0 |

Every fill one request, 60 of 60 frames whole; the longest silence across a change 1.0–2.1 s, two of the door's
500 ms paces and the move. Nothing was asked again; what QUIC itself retransmitted is not counted (no byte counter on
that run). What it lacks: not the product's viewer, and random bytes, not frames a decoder reads.

## The port, counted run (measured 2026-12-24)

Run `51510111210` at `884774e2c`, 6 pairs in the seeded order, the image's own WebView (133); the bucket at 4 844 kbit/s
(the series' 67.8 MB over 56 frames, 2 s a mean frame). Rows: [`run-51510111210-884774e2c/port/`](change-with-frame-on-wire/run-51510111210-884774e2c/port/)
(`verdict.jsonl` is `verdict.py port` on them). Every change on the wire by the rule: 225–321 KiB of the frame had left
when the change returned, the frame not arrived. No miss.

| change | on the wire | painted | `received` up by one, `not exact` 0 | bytes sent for the ask ÷ the twin's |
| --- | --- | --- | --- | --- |
| Wi-Fi lost (slice 20) | 6 of 6 | **0 of 6** within the page's 20 s | 0 of 6: `received` unchanged | 1.000 (6 of 6) |
| Wi-Fi back (slice 40) | 6 of 6 | 6 of 6, 1 609–1 618 ms (twin: 1 564–1 613) | 6 of 6 | 1.001 (6 of 6) |

**At Wi-Fi's loss the frame is lost, not asked again.** In every change visit the page's status ends `error: frame 19:
frame 19 unavailable: truncated: 262136 of 1262421 bytes`: the stream ended short when the shell's socket died, and
the downloader took that as the frame's failure (`docs/CLIENTS.md` §A truncated frame is a failure: the refusal path),
not as the session's loss, which would have owed it to the re-dial. The relay sent the whole frame to the dead socket
(1.000 of the twin's bytes), so the reader paid the bytes and got nothing. The next slice, asked on the new link, was
painted exact: the port re-dials, it only drops the frame in flight. Whether slice 20 is ever painted later was not
asked (the visit moves on to slice 40).

**At Wi-Fi's return nothing is lost**: the socket on cellular stayed up, the frame arrived on it in its twin's time,
1.001 of its bytes.

**Meanwhile** (a screenshot 1 s after each change): the view black in 12 of 12 change screenshots, the slider at the
asked slice; the plain twin's kept here (pair 1) at the same
moment still shows a picture. In some, the emulator's own *System UI
isn't responding* dialog is over the view (the emulator's, not the app's).

## The port rerun with its carrier fixed (measured 2026-12-24)

Run `51518750435` at `e627d6271` (`claude/truncated-frame-owed-run`), the port's tree `6204ea562`: `63d2333c8` with the
carrier marking its session closed before it reads the bytes already here (`app-session.ts`, one line, and
`frame-session.ts`'s `markClosed` from `1d6f2eec4`). This is the same protocol, fixture, emulator image, WebView 133 and seeded order, with the
bucket at 4 844 kbit/s. Rows: [`run-51518750435-e627d6271/port/`](change-with-frame-on-wire/run-51518750435-e627d6271/port/)
(`verdict.jsonl` is `verdict.py port` on them). Every change was on the wire by the rule. No miss.

| change | on the wire | painted | `received` up by one, `not exact` 0 | bytes sent for the ask ÷ the twin's |
| --- | --- | --- | --- | --- |
| Wi-Fi lost (slice 20) | 6 of 6 | **6 of 6**, 3 783–3 896 ms (twin: 1 718–1 772) | 6 of 6 | 1.969–2.001 |
| Wi-Fi back (slice 40) | 6 of 6 | 6 of 6, 1 576–1 627 ms (twin: 1 615–1 632) | 6 of 6 | 1.000–1.001 |

**At Wi-Fi's loss the frame is now owed and asked again** (measured): it is painted exact, once, in every change visit.
The cut is the session's loss, the page re-dials through the port, and the frame comes on the new link. The same
order on the shipped WebSocket carrier, and the contract clause every carrier now meets, are in `docs/CLIENTS.md`
§A truncated frame is a failure (`claude/truncated-frame-owed`, PR 810). The screenshot 1 s after the change
(`stock-2-change/slice20.png`) shows a picture where the first run's showed black. Only that one was looked at.

**Bytes: 2.0 sent for each byte needed** (measured at the bucket). The frame went whole into the dead link, as in the
first run (1.000), and then whole again on the re-dial. The protocol predicted at most 1 + the part sent before the
change (about 1.2), so this refutes the bytes prediction. *Theory, not measured:* the first copy is the stand-in's.
The relay on the host keeps writing into a TCP peer the emulator's adb forward holds open after the shell's socket
died. The product's native part has no relay: its QUIC sender stops at its congestion window when no
acknowledgement returns. The product's own excess at a link's loss is measured on the QUIC leg (Compose, below)
and carried by its own row. Nothing in the client is to change for this figure.

## Compose, counted run (measured 2026-12-24)

Run `51510111210` at `884774e2c`, 3 pairs in the seeded order, the bucket at 4 844 kbit/s. Rows:
[`run-51510111210-884774e2c/compose/`](change-with-frame-on-wire/run-51510111210-884774e2c/compose/) (`verdict.jsonl`
is `verdict.py compose`). Wi-Fi went 0.10–0.28 MB into the fill and came back 12.6–12.7 MB into it, both well short of
the twin's 70.1 MB: every change on the wire. No miss.

| pair | change visit: fill exact | re-dials | bytes sent ÷ the twin's | fill, change ÷ twin |
| --- | --- | --- | --- | --- |
| 1 | 56 of 56, 0 not exact | one per change (2) | 1.467 | 170 s ÷ 119 s |
| 2 | 56 of 56 | one per change (2) | 1.492 | 172 s ÷ 118 s |
| 3 | 56 of 56 | one per change (2) | 1.368 | 158 s ÷ 118 s |

The twins sent 70.1 MB each, 1.034 bytes for each byte of the series (67.8 MB): every frame once plus the headers.
The setup run's one pair read 1.616.

**Every frame arrives, exact; about 0.4 of the fill is sent a second time.** In the 20 s on cellular the leg carried
12.6 MB, the bucket's whole rate, so the loss itself cost little that the bucket can show. The excess, 26–35 MB, comes
after Wi-Fi's return. *Theory, from the core's code* (`lab/compose-app/core/src/lib.rs` `sessions`, at `91cd4ac4e`):
at the system's word the new session is dialled and asks every owed frame again, while the old one's downloader is only
dropped 2 s later and its connection is not closed; at Wi-Fi's return the old session is on cellular, still up, so the
server goes on sending it what it was asked. At Wi-Fi's loss the old connection is dead and sends nothing further.

**Meanwhile** (a screenshot 1 s after each change): frame 0 stays drawn, 6 of 6.

**Beside the question**: each plain twin, idle after its fill, saw its session end and dialled again three times at
~30 s intervals (148, 179, 209 s): the trial core keeps no idle session alive.

## Verdict (scope: one emulator, the shapes above)

| way | a change with a frame on the wire |
| --- | --- |
| the page kept with the port (c), and the part a and b share | Wi-Fi lost: **the frame is lost**, 6 of 6, its bytes paid; Wi-Fi back: exact, once, 1.001× |
| the WebView's own HTTP/3 (e) | moved with the body on the wire, 40 of 40; nothing asked again (stand-in page) |
| Compose (the ways with no web view) | exact 56 of 56 at both changes; **1.37–1.49× the bytes** |

Two fixes follow, each with its review: the downloader owes a frame whose stream ended short when its link died; the
Rust session closes the old connection once the new one has asked its frames again.

## In plain words, for the owner

We cut the emulated phone's Wi-Fi while a picture was half-way down the line, and gave it back the same way. Android's
own web view using HTTP/3 just carried on. The app that keeps today's web page and fetches through a native part lost
the half-sent picture when Wi-Fi went: the page called it a broken frame and never asked for it again, so the screen
stayed black on that slice; the next one came fine. The app with no web page got every picture right but downloaded
about 40% of the series twice when Wi-Fi came back, because it opened a new connection without closing the old one.
Both are small, named fixes. None of this is a phone's timing; iOS cannot be tested this way on a simulator.
