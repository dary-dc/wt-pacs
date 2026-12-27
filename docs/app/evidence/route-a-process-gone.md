# When the page's process ends, do the shells bring the reader back?

*Written 2026-12-27 by the row that built the recovery, its protocol before any row of a run was read. Emulation only:
behaviour; no memory limit and no time here is a phone's. Labels: **source** (quoted), **read** (code read, file and
line), **measured** (a run, named with its fixture), **derived**, **theory**.*

## 1. The question

Route A keeps our page in a web view, and the page runs in a process apart from the app that the system may end alone
([`route-a-downsides.md`](route-a-downsides.md) §1). Before this change both lab shells only logged it: Android returned
`true` and left a dead view, iOS left the view blank. **Decides:** whether the smallest recovery each platform documents
gives the reader back the same series and slice, without the frames sent twice and without the app's own session left
open, for each way the page's process ends.

## 2. The recovery (built here)

* **Android** (`lab/viewer-shell/android/.../MainActivity.kt`, `onRenderProcessGone`): the app's session for the dead page
  closed (`Carrier.close`, its Rust session's `close`, then `free` on its thread), the view removed and destroyed, a new
  web view opened on the same page, and `true` returned. *Source*: "The given WebView can't be used, and should be
  removed from the view hierarchy" (`WebViewClient#onRenderProcessGone`, *route-a-downsides* S1).
* **iOS** (`lab/viewer-shell/ios/Shell.swift`, `webViewWebContentProcessDidTerminate`): `reload()` on the same view (or
  `load` when it has no URL). *Source*: WebKit calls it "when the process for the specified web view terminates for any
  reason" (*route-a-downsides* S10); the view itself stays usable.
* **The slice** is kept by the shell, not the page: each second the shell reads `#number` and stores the last slice
  painted (`files/slice.json`, `Documents/slice.json`); a page started after a death, or an app started with one stored,
  asks it back (`drive.js` `back`). The page itself keeps no slice in its address (`client/viewer/viewer.js`, *read*).
* **The frames** are the page's own cache's (OPFS, `docs/client/design.md` §Rules), on disk, which outlives the process.
* **The mutant**, `recover=none`: on Android the handler returns `false`, as with no handler; on iOS no reload.

## 3. Causes forced, in order, each round

| cause | Android emulator | iOS simulator |
|---|---|---|
| **fill**: the page's process crashed as the first page fills, just after it showed a third of the way in | `loadUrl("chrome://crash")` (the documented test) | `kill -SEGV` on the runtime's `WebContent` process (the Mac's own) |
| **rest**: ended by the system after the fill and the cache's writes (20 s) | `kill -9` (root) on the `sandboxed_process` renderers, as the low-memory killer ends one | `kill -KILL` on `WebContent`, as jetsam ends one |
| **memory**: a low-memory signal | `am send-trim-memory … RUNNING_CRITICAL`, then the kept slice asked | `memory_pressure -S -l critical` on the Mac, `notifyutil -p com.apple.system.lowmemory` in the simulator |
| **app**: the app's own process ended in the background, opened again | home, `kill -9` the app, `am start` | the Settings app in front, `kill -KILL` the app, `simctl launch` |

Three rounds a system with the recovery, one round with the mutant (the fill alone). Android twice: the image's own
WebView with the page's socket to the loopback relay (`LINK=ws`), and the Chromium snapshot's with the `app` client over
shared memory (`LINK=shared`), whose session is the app's Rust. iOS: `LINK=ws`, iOS 26.2.

## 4. Readings

* **Death proved**: the ended process's id is gone after (`ps`/`pgrep` before and after, in each row), and the shell's
  own event (`render process gone, crashed …`; `content process terminated`).
* **Back**: the slice asked back is painted (`drive.js` `step`, `#number` reads `k / n`) and is the slice kept.
* **Frames sent twice**: within a round, a frame the relay sent "to the page" in a session after another session already
  had it (`gone_read.py` over the relay's log; `LINK=ws` arms only).
* **The app's session**: on `LINK=shared`, the `carrier {"link":"close"…}` event after a death (the Rust session closed
  and freed), and `ringsNeverFreed`, the shared rings the process holds.
* **The mutant**: Android, the app's process gone after the crash; iOS, the screenshot blank and `slice.json`'s `shown`
  null.

## 5. Predictions (*theory*)

* fill, rest: back on both; frames already written to the cache not sent again; some of the fill's last frames sent
  again (received, not yet written).
* memory: no death on either (the emulator's and the Mac's memory are large); the page answering after.
* app: back on both, from the stored slice; the relay's old session ended by the process's end.
* shared memory: the ring is never freed (`Native.kt` `ringOpen`, "the ring is never freed", *read*), so each death
  holds one more 16 MiB ring for the process's life.

## 6. Fixtures and limits

`dbts_a1` as `scripts/demo-series.sh` makes it; `series-server --raw-quic` and `lab/loopback-relay` on the runner;
GitHub's `macos-15` (iPhone 16 simulator, iOS 26.2) and `ubuntu-24.04` (`android-36` `google_apis` x86_64, Pixel 6
profile, 4 GiB). A simulator's processes are the Mac's, with the Mac's memory: **no jetsam limit is exercised**; how
much a real iPhone's web content process may hold before it is ended stays owed, on a device. The emulator's
low-memory killer is not driven either: its kill is forced with `kill -9`.
