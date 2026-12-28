# When the page's process ends, do the shells bring the reader back?

*Written 2026-12-27 by the row that built the recovery, its protocol pushed (`7bab70623`) before any row of a run was
read; four cells of §3 changed later, each quoted in §3's *Changed after*. Emulation only:
behaviour; no memory limit and no time here is a phone's. Labels: **source** (quoted), **read** (code read, file and
line), **measured** (a run, named with its fixture), **derived**, **theory**.*

## 1. The question

Route A keeps our page in a web view, and the page runs in a process apart from the app that the system may end alone
(`route-a-downsides.md` §1, on `claude/route-a-downsides`, PR 1072, *RAD* below). Before this change both lab shells only logged it: Android returned
`true` and left a dead view, iOS left the view blank. **Decides:** whether the smallest recovery each platform documents
gives the reader back the same series and slice, without the frames sent twice and without the app's own session left
open, for each way the page's process ends.

## 2. The recovery (built here)

* **Android** (`lab/viewer-shell/android/.../MainActivity.kt`, `onRenderProcessGone`): the app's session for the dead page
  closed (`Carrier.close`, its Rust session's `close`, then `free` on its thread), the view removed and destroyed, a new
  web view opened on the same page, and `true` returned. *Source*: "The given WebView can't be used, and should be
  removed from the view hierarchy" (`WebViewClient#onRenderProcessGone`, *RAD* S1).
* **iOS** (`lab/viewer-shell/ios/Shell.swift`, `webViewWebContentProcessDidTerminate`): `reload()` on the same view (or
  `load` when it has no URL). *Source*: WebKit calls it "when the process for the specified web view terminates for any
  reason" (*RAD* S10); the view itself stays usable.
* **The slice** is kept by the shell, not the page: each second the shell reads `#number` and stores the last slice
  painted (`files/slice.json`, `Documents/slice.json`); a page started after a death, or an app started with one stored,
  asks it back (`drive.js` `back`). The page itself keeps no slice in its address (`client/viewer/viewer.js`, *read*).
* **The frames** are the page's own cache's (OPFS, `docs/client/design.md` §Rules), on disk, which outlives the process.
* **The mutant**, `recover=none`: on Android the handler returns `false`, as with no handler; on iOS no reload.

## 3. Causes forced, in order, each round

| cause | Android emulator | iOS simulator |
|---|---|---|
| **fill**: the page's process crashed as the first page fills | at its first picture, `loadUrl("chrome://crash")` (the documented test) from the page's own paint (`crash=first`) | `kill -SEGV` on the runtime's `WebContent` process (the Mac's own) as the relay sends that page life its first frame (`to the page: frame` in its log) |
| **rest**: ended by the system after the fill and the cache's writes (20 s) | `kill -9` (root) on the `sandboxed_process` renderers, as the low-memory killer ends one | `kill -KILL` on `WebContent`, as jetsam ends one |
| **memory**: a low-memory signal | `am send-trim-memory … RUNNING_CRITICAL`, then the kept slice asked | `notifyutil -p com.apple.system.lowmemory` in the simulator, and UIKit's memory warning in the app (private `_performMemoryWarning`, lab only) |
| **app**: the app's own process ended in the background, opened again | home, `kill -9` the app, `am start` | the Settings app in front, `kill -KILL` the app, `simctl launch` |

*Changed after* (old words quoted). At `67305c2da` (2026-12-27 19:40), after the tools' run 52158304644 was read: the
fill's cause "just after it showed a third of the way in", and Android's fill "`loadUrl("chrome://crash")` (the
documented test)" alone, became the first picture and `crash=first` (the third of the way in moved to the later causes);
iOS's fill gained "once a first slice is kept"; iOS's memory cell "`memory_pressure -S -l critical` on the Mac,
`notifyutil -p com.apple.system.lowmemory` in the simulator" lost the Mac's half (it left the simulator not booted, *The
runs*) and gained UIKit's warning. At `57e8cb63f` (2026-12-27 21:15), after review found every iOS kill of run 52161237666 came once
the relay had sent all 56 (no death in a fill), iOS's fill "once a first slice is kept" became "as the relay sends that
page life its first frame", before the rerun.

Three rounds a system with the recovery, one round with the mutant (the fill alone). On Android the later causes run
a third of the way in (slice 18 of 56: the fill's page died at slice 1). Android twice: the image's own
WebView with the page's socket to the loopback relay (`LINK=ws`), and the Chromium snapshot's with the `app` client over
shared memory (`LINK=shared`), whose session is the app's Rust. iOS: `LINK=ws`, iOS 26.2.

## 4. Readings

* **Death proved**: the ended process's id is gone after (`ps`/`pgrep` before and after, in each row), and the shell's
  own event (`render process gone, crashed …`; `content process terminated`).
* **Back**: the slice asked back is painted (`drive.js` `step`, `#number` reads `k / n`) and is the slice kept.
* **Frames sent twice**: within a round, a frame the relay sent "to the page" in a session after another session already
  had it (`gone_read.py` over the relay's log; `LINK=ws` arms only).
* **The app's session**: on `LINK=shared`, the `carrier {"link":"close"…}` event after a death (the Rust session closed
  and freed), and `ringsNeverFreed`, the shell's count of rings opened in the process (`MainActivity.kt` l. 181,
  `++rings`): it cannot show a ring freed or held, so a ring held is *read*, not measured.
* **The mutant**: Android, the app's process gone after the crash; iOS, the screenshot blank and `slice.json`'s `shown`
  null.

## 5. Predictions (*theory*)

* fill and rest: back on both; frames already written to the cache not sent again; some of the fill's last frames sent
  again (received, not yet written).
* memory: no death on either (the emulator's and the Mac's memory are large); the page answering after.
* app: back on both, from the stored slice; the relay's old session ended by the process's end.
* shared memory: the ring is never freed (`Native.kt` `ringOpen`, "the ring is never freed", *read*), so each death
  holds one more 16 MiB ring for the process's life (so at this build; one ring per process since:
  [ring-per-process.md](ring-per-process.md)).

## 6. Fixtures and limits

`dbts_a1` as `scripts/demo-series.sh` makes it; `series-server --raw-quic` and `lab/loopback-relay` on the runner;
GitHub's `macos-15` (iPhone 16 simulator, iOS 26.2) and `ubuntu-24.04` (`android-36` `google_apis` x86_64, Pixel 6
profile, 4 GiB). A simulator's processes are the Mac's, with the Mac's memory: **no jetsam limit is exercised**; how
much a real iPhone's web content process may hold before it is ended stays owed, on a device. The emulator's
low-memory killer is not driven either: its kill is forced with `kill -9`.

## The runs

* **52158304644** (`87830a3a2`, the tools' check, not counted): fill and rest back on both systems, nothing sent again.
  Two faults in the tools, fixed before the counted runs: the shared arm had no Rust library, and
  `memory_pressure -S -l critical` on the Mac left the simulator "not booted" (`simctl`'s words), so iOS's low-memory
  signal moved inside the simulator. Rows: [`route-a-process-gone/52158304644/`](route-a-process-gone/52158304644/).
* **52161237666** (`67305c2da`): iOS counted. Android's app cause there was confounded (the system restored the
  activity with its first launch's `crash=first`, which crashed it once more before the stored slice came back), and the
  shared arm dialled `127.0.0.1` from the emulator (QUIC handshake timed out); Android counted from the next run.
  Rows: [`route-a-process-gone/52161237666/`](route-a-process-gone/52161237666/).
* **52166268888** (`af44e0d40`, Android alone): Android counted. Rows:
  [`route-a-process-gone/52166268888/`](route-a-process-gone/52166268888/); the mutant's crash lines from its logcat in
  [`mutant-crash.txt`](route-a-process-gone/52166268888/mutant-crash.txt).
* **52171554385** (`b71338bdd`, iOS alone, not counted): the kill on the relay's first frame, but the driver read the
  app's container through `simctl` between the frame and the kill; every kill still came after all 56 (*measured*,
  `gone_read.py`), so the step was moved out of that path. Rows: [`route-a-process-gone/52171554385/`](route-a-process-gone/52171554385/).
* **52175369409** (`a9602d9f7`, iOS alone): iOS counted, replacing 52161237666's iOS rows, whose fill kills all came
  after the wire was done (0 of 3 in a fill). Rows: [`route-a-process-gone/52175369409/`](route-a-process-gone/52175369409/).

`python3 lab/viewer-shell/gone_read.py OUT/gone.jsonl` reads a run's rows with its relay logs.

## Results (2026-12-27, *measured*, behaviour only)

| | iOS 26.2 simulator, `ws` (run 52175369409) | Android 16 emulator, WebView 133, `ws` (run 52166268888) | Android, WebView 162, `shared` (run 52166268888) |
|---|---|---|---|
| fill: ended | 3 of 3 mid-wire, 28, 30 and 17 of 56 sent at the kill: `WebContent`'s id gone, "content process terminated" | 3 of 3: "render process gone, crashed true" | 3 of 3, the same |
| fill: back | 3 of 3 a new page painting; 1 of 3 a slice asked back (slice 18); in 2 (deaths 2.9 and 1.4 s after the first frame) no `recovered` file came in 150 s and the new page painted "18 / 56" as a first visit does: no slice stored yet, so none asked (*derived*, `Shell.swift` `gone()`) | 3 of 3, slice 1 (where it died) painted | 3 of 3 |
| rest: ended | 3 of 3, id gone | 3 of 3: both `sandboxed_process` ids gone, "crashed false" | 3 of 3 |
| rest: back | 3 of 3, slice 18 | 3 of 3, slice 18 | 3 of 3, slice 18 |
| memory | 3 of 3: no process ended, "memory warning" reached the app, the page answering at slice 18 | 3 of 3: no process ended, slice 18 asked and painted | 3 of 3, the same |
| app: ended | 3 of 3, the app's id new | 3 of 3, the app's id new | 3 of 3 |
| app: back | 3 of 3, slice 18 from the stored file | 3 of 3, slice 18 | 3 of 3, slice 18 |
| frames sent again, a round (relay) | 31, 33, 18 of 56: every frame the dead page had taken, all after the fill's death; 0 after rest and app | 8, 4, 26 of 56, all after the fill's death; 0 after rest and app | not read (no relay on this link) |
| the app's session for the dead page | — (the page's own socket; the relay saw it reset) | — (the same) | closed at each death: `carrier {"link":"close","code":1000,"reason":"closed"}`, then freed |
| shared rings opened (held: *read*) | — | — | one more each page life: `ringsNeverFreed` 2 after the first death, 3 after the second, 1 in a new process; one per process since, its mappings measured: [ring-per-process.md](ring-per-process.md) |
| **mutant**, the handler removed | blank, killed at 20 of 56 sent: the screenshot black, `shown` null 15 s on (one round) | the app ended: "Render process (7495)'s crash wasn't handled by all associated  webviews, triggering application crash." (crash log), the home screen shown (one round) | not run |

* **In a fill.** Corrected 2026-12-27 from run 52161237666's words, "On iOS round 1 the relay had sent 1 frame when the
  page died and the new page took the other 55; in rounds 2 and 3 all 56 had gone before the death": in that run the page
  that took the 55 was the one that died, 2.4 s after its last frame, so none of its three kills was in a fill. In run
  52175369409 iOS's page died with 28, 30 and 17 of 56 sent, and the relay sent the new page every frame the dead one had
  taken (31, 33, 18, counting those sent between the kill's command and the death): nothing of them had reached the
  cache in the 1.4 to 5.2 s the page lived after its first frame (*measured* for the wire; *derived* for the cache, its
  writes not read). In round 1 of runs 52161237666 and 52171554385 the page closed its own socket after one frame and dialled again
  about a second later within the same page life (*measured*, seen twice; cause unread). On Android the relay had sent all 56 by the page's death at its first picture, and 4 to 26 of them came
  again: received by the dead page, not yet in its cache. So "nothing sent twice" holds for what the cache had written,
  not for what the page held only in memory (*measured*; *derived* from the cache writing after a frame is checked,
  `docs/client/design.md` §Rules).
* **The wire is the relay's count.** The page's own `received` counts the frames it holds from the wire or the cache
  (56 at rest with nothing sent again), so it is not read as the wire here.
* Screenshots: [`52161237666/shots/`](route-a-process-gone/52161237666/shots/), [`52166268888/shots/`](route-a-process-gone/52166268888/shots/).

## Verdict, with its scope

On an Android 16 emulator (WebView 133 and 162) and an iOS 26.2 simulator, with a 56-frame series, the platforms'
smallest recovery (a new web view on Android, a reload on iOS) brought the reader back to the same series and the slice
the shell had stored, after the page's process crashed or was killed, and after the app's own process was killed and
reopened: 27 of 27 forced deaths back on the same series, 25 of them on the slice the shell had stored; in the other
two, iOS crashes 1.4 and 2.9 s after the first frame, no slice had been asked back and the series opened as a first visit.
On iOS every frame a page dead in its fill had taken was sent again. A low-memory signal ended nothing. Without the handler the Android app ended with its
page and the iOS view stayed blank. Two costs remain in what was built: frames the dead page held but had not yet
written are asked again, and on the shared-memory link each page life leaves one 16 MiB ring the process never frees
(*read* in `Native.kt` and the shell's `mappings`; the count measured is of rings opened, and the process's mappings
were not measured; one per process since, its mappings measured: [ring-per-process.md](ring-per-process.md)). **Not shown:** a real phone's memory limits (no jetsam limit and no
low-memory killer drove a death here; both were forced), how often any of this happens, the iOS scheme link's sessions
(this run's iOS page used the loopback socket), and the slice kept by the page itself (the shell kept it).

## Open

* Where the slice lives: the shell's poll (built here, up to a second stale) or the page's own address
  (`history.replaceState`, a product change); theory: the page's is exact and needs no poll.
* A real iPhone's limit for its web content process (*RAD* §1), on a device.

## For the owner, in plain words

When the phone ends the part of the app that holds our page, which it may do on its own, both apps now notice, open the
page again and put the reader back on the same picture; on Android without this the whole app closed, on iOS the screen
went black. The pictures already saved on the phone are not downloaded again; only the last few that had arrived but
were not yet saved are; on iPhone, when the page ended in its first seconds, all it had received came again. Two things are not proven yet: how often a real phone, an iPhone above all, does this, and the
Android app's shared-memory link keeps a little memory from each page it lost until the app is closed, which wants a
small fix before that link ships.
