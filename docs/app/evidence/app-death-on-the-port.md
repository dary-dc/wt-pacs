# The whole app's one death on the port: ours or the web view's?

*Protocol pushed 2026-12-27 by one session before the run; the results below it are added as they land. Labels as in
`CLAUDE.md`: **source**, **theory**, **derived**, **measured** (an emulator on a runner shows behaviour and order; no
time from one is a phone's, and none is quoted here).*

## The decision

In [`app-links-in-the-whole-app.md`](app-links-in-the-whole-app.md) §Results, run 52162944319, the whole app
(`lab/page-whole/android`) died once in 54 visits: stock WebView 133, the `app` link falling to the port, a fill, 14 s
in. Its own thread sent the process `SIGKILL`, which is what Android's handler of an uncaught exception does, and the
crash buffer that held the stack was cleared before it was saved.

| outcome | leads to |
| --- | --- |
| a stack in our code (the carrier's thread, `Native.next`, a post on a closed port, memory) | its fix, the simplest form that removes the cause, with a run that shows the death without it |
| a stack in the web view's code | named with its source, and the app's way around it if there is one |
| no death in 40 visits | said with the count; nothing changed |

## Predictions (*theory*, from the code at `bdd11dd8e`)

The carrier's thread (`lab/viewer-shell/android/carrier/kotlin/net/wtpacs/viewershell/Carrier.kt`) is the app's one
thread of its own that runs during a fill. Nothing in it catches, so any of these kills the process:

* `port.postMessage` after the port is closed: the stack ends in `WebMessagePortCompat.postMessage` under `Carrier`.
* an exception that `Native.next` leaves pending: the stack's top frame is `Native.next`.
* memory: `OutOfMemoryError` while making the posted `ByteArray`.

A stack whose frames are all `org.chromium.*` or `android.webkit.*`, with none of ours, is the web view's. A death
whose stack names none of these refutes all three.

## Protocol

`.github/workflows/app-death-on-the-port.yml` on `claude/app-death-on-the-port`, on one emulator image
(`android-36`, `google_apis`, x86_64) on a runner:

1. The stock WebView's port visit, `journal:fill:port` as run 2 ran it, 20 times in one job.
2. Only if none died: the Chromium snapshot's WebView made the provider, then `port:fill` and `port:on-demand`, 10 of
   each, in the order `random.Random(20261228)` gives.

A visit has died when its process at the end is not the one at the start, or the crash buffer holds a line for the
app. `lab/page-whole/android/links.sh` keeps each visit's crash buffer, and for each death every log buffer's lines
for that process (`out/app/death-*.txt`), the uncaught exception's stack among them. The rows and logs leave as the
run's artifact and are committed under [`app-death-on-the-port/`](app-death-on-the-port/).

## Results (*measured*, run 52174132949, 2026-12-27, at `54e7c4454`)

**No death in 40 visits.** Every visit's process was the same at start and end, its crash buffer held no line for the
app, no `death-*.txt` was written, and every visit was exact and proved by what carried its bytes
([`all-visits.txt`](app-death-on-the-port/run-52174132949/all-visits.txt), [`rows.jsonl`](app-death-on-the-port/run-52174132949/rows.jsonl)):

| web view | visit | visits | alive | exact |
| --- | --- | --- | --- | --- |
| stock, 133.0.6943.137, the `app` link falling to the port | a fill | 20 | 20 | 20, 56 of 56 frames each |
| Chromium snapshot 162, `port` | a fill | 10 | 10 | 10, 56 of 56 each |
| Chromium snapshot 162, `port` | on demand | 10 | 10 | 10, 3 of 3 each |

The main log agrees ([`logcat-app-processes.txt`](app-death-on-the-port/run-52174132949/logcat-app-processes.txt)):
40 starts of the app's process and 40 ends, each after `links.sh`'s own `force-stop`; no `FATAL EXCEPTION`, and no
`Sending signal` from one of the app's processes. Step 2 ran because step 1 wrote no death.

## Verdict, with its scope

The death did not recur in 40 visits on the emulator image and the two web views above, 20 of them the visit as run 2
ran it, so the cause stays **not known**, and nothing was changed in the app. What did change is what a death leaves:
`links.sh` now keeps, for every visit whose process did not live to its end, every log buffer's lines for that
process, so a death in any later run of it brings its own stack. Behaviour only; one image, one runner, no phone.

## Fixtures and limits

* One emulator image (`android-36`, `google_apis`, x86_64, `BE2A.250530.026.F3`) on one GitHub runner; no phone.
* One series of 56 frames (`dbts_a1`); the fill and three on-demand asks as `app-links-in-the-whole-app.md` defines them.
* 40 visits bound a death that comes once in 54 visits only loosely: at that rate, 40 visits without one happen about
  47 % of the time (*derived*, (53/54)^40). The count rules out a death that comes in most visits, not a rare one.
* Each visit starts from a cleared app (`pm clear`) and a fresh process; a death that needs a process to outlive several
  visits is not tried.

## In plain words, for the owner

Once, in an earlier run, the Android app closed itself during a picture download, and the log that would have said why
was lost. This run repeated that exact download 20 times on the same web view and 20 more times on a newer one, and the
app never closed itself: every picture arrived exactly, every time. So the reason is still unknown, and nothing in the
app was changed to hide it. The test now keeps the full log of any visit in which the app dies, so if it happens again
the log will name the cause. A once-in-50 event can easily miss 40 tries, so this does not say it is gone.
