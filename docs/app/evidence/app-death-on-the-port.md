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
