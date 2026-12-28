# Can memory our Rust fills in the app reach our page's script and WebAssembly on iOS, with no copy or one?

*Written 2026-12-25 by one session. Labels: **source** (an official page or WebKit's source at the tag named, quoted),
**derived** (read in that source, holds at that tag), **theory**, **measured** (the iOS simulators on GitHub's runners:
behaviour, and times only between arms interleaved in one app on one runner, never a phone's). WebKit read at tag
**`WebKit-7626.1.17.10.8`** (`W:path:line`); JavaScriptCore at the same tag (`J:path:line`).* It follows
*LSP*, `docs/app/evidence/link-share-or-pass.md` at `db6d70d5b` (PR 899, the copies counted from source), and *LL*,
`docs/app/evidence/leanest-link-on-the-iphone.md` at `32e74ddc6` (PR 923, every way to our worker held by the page's
main thread), and does not repeat them.

## The decision

| outcome | leads to |
| --- | --- |
| a public door shares or passes, exact, from a worker, or on the main thread at a price stated | an arm beside the scheme and the local socket; its kit goes to the total-cost trial's form |
| none | the table of doors below, each with the line or the run that closes it, and the leanest that stands |

## Predictions (*theory*, written before the first counted run)

* **P1.** iOS 27's named buffer over a page-aligned read-only mapping is **live**: a write through the app's writable
  mapping of the same file shows in a string read before it and in one read after (`MAP_MEM_VM_SHARE`, *LSP* §2.2).
  Over an unaligned span it is a **snapshot** (`mach_vm_remap` with copy). Refuted by: the aligned one unchanged.
* **P2.** The buffer is not reachable from a worker (`window.webkit`, *LSP*): `typeof self.webkit` is `undefined` there.
* **P3.** Turning the buffer's string into bytes: the plain loop is exact; `TextEncoder.encodeInto` is **not** (UTF-8
  makes units above 0x7F two or three bytes, and lone surrogates U+FFFD); WebAssembly's string builtins, where
  JavaScriptCore offers them, are exact and write into the decoder's own memory, so that pass is the decoder's input
  copy itself. Each costs several times a plain 1 MiB copy (a call or a load a 16-bit unit); refuted by any exact arm
  within 2× of the copy.
* **P4.** A file the app hands to an `<input type=file>` through `runOpenPanelWithParameters` (iOS 18.4) is read exact
  in the page and in our worker; the worker's read waits for the page's main thread, as the scheme's `fetch` does
  (*LL* S2: a worker's loads go through the document's main thread). A rewrite in place is either seen or an error; the
  grown file is an error (a `File` is a snapshot by the File API).
* **P5.** JavaScriptCore in the app's process wraps our memory with no copy, live both ways
  (`JSObjectMakeArrayBufferWithBytesNoCopy`), and offers no `Worker`, `fetch` or `document`: our page cannot run there.

## Protocol

`lab/devices/memory-doors/`: one app (`Doors.swift`) with a `WKWebView` on its own scheme and the page
(`page/doors.js`, `page/doors-worker.js`). It runs once on each of the oldest and newest iOS 26 and iOS 27 simulator
runtimes of two runners (`macos-26`; `xcode-27`, the label GitHub gives macOS 27 with Xcode 27), on an iPhone 17, by
`.github/workflows/iphone-memory-doors.yml`:

1. JavaScriptCore in the app: our 1 MiB as an `ArrayBuffer` without a copy; read, written by the app, written by
   script; what the context offers; the copier module compiled and run there.
2. Named buffers (only where `addBuffer:name:contentWorld:` answers): `live` (a page-aligned read-only mapping of a
   file the app also maps writable), `liveOff` (the same, 16 bytes in), `heap` (ordinary memory). Read, the app writes
   the other pattern through its writable mapping, read the held string and a fresh one.
3. Strings into bytes, 1 MiB each, five rounds in a seeded order after one warm-up of each arm: the plain copy of an
   `ArrayBuffer` (the yardstick), and for each source (a string the page makes, 16-bit and 8-bit; the buffer's
   `asUTF16String` and `asLatin1String` where offered) each converter (`loop16`, `encodeInto`, WebAssembly with the
   string builtins, WebAssembly with `charCodeAt` imported from script; `latin1` for 8-bit). Each row exact or not.
4. Our worker: whether it sees `webkit`; a 1 MiB string posted to it and converted there.
5. The file door: the app clicks the page's file input by `evaluateJavaScript` (which WebKit runs with a user gesture,
   `W:Source/WebKit/UIProcess/API/Cocoa/WKWebView.mm:1281`) and answers the open panel with a 1 MiB file it wrote. Read
   on the main thread and in the worker (`FileReaderSync`, `arrayBuffer`); then, five rounds in a seeded order, the
   page holds its main thread 500 ms while the worker answers a `ping` (control: the worker runs), reads the file, or
   `fetch`es 1 MiB from the app's scheme (control: held, *LL*); then the app rewrites the file in place, and grows it.
6. Mutants on the first runtime, one round each: `native` (the app spoils byte 1000 of every fill) and `page` (the
   page's `loop16` swaps each unit's bytes). Every exact check they touch must fail.

The bytes: byte *i* of pattern A is (31·*i* + 7) mod 256, of B one more. A run is counted when every runtime reaches
`done`; earlier runs are setup runs, listed with their commits.

**Amendment, 2026-12-26 03:13 UTC (`c3d3f6823`), pushed before the run it governs** (the review of 2026-12-26 found the data channel
neither predicted nor in the protocol, the yardstick under the clock, and iOS 27's misses unexplained). The data channel
was seen in runs 51856917321, 51865418978 and 51880252198 before this was written, so P6 is a prediction for the next
run only, not a blind one.

* **P6** (*theory*: `LibWebRTCDataChannelHandler.cpp:228-236`, §Doors). 1 MiB over a data channel whose two ends are
  in our worker arrives exact while the page's main thread is held. Refuted by: on any runtime, more than one of five
  rounds answered after the hold's end, or any round not exact.
* **Step 5** gains `rtc-send` among the commands under the held main thread: the page makes two peers and two
  negotiated channels (id 0), moves both ends to our worker, and the worker sends pattern A as 16 messages of 64 KiB
  and waits up to 10 s for all of them. The arm runs when both ends open within 10 s.
* **Step 6**: the `page` mutant also spoils byte 1000 of what the worker sends over the channel; its check must fail.
* **The yardstick** is 16 copies timed as one interval (it was 16 intervals summed); every other arm is unchanged. P3
  is restated against it.
* **iOS 27**: the app writes a `launch` row when its delegate is made and a `scene` row when its scene connects, before
  the web view, each also printed to the launch's stdout. The last row written says where the app stops.
* **Counted**: the `macos-26` job of the first run at or after this amendment's commit; reported beside 51865418978
  and 51880252198.

**Amendment, 2026-12-27 (iOS 27), pushed before the run it governs, by the session that runs it** (so not blind). The app
is unchanged but for its `launch` and `scene` marks going to the simulator's log (`NSLog`) instead of stdout; the
harness takes what ran an app's web view on the iOS 27.2 simulator (`ios-paint-steps.yml`, run 51822029491 on
`claude/engine-fixes-for-the-app`): the newest Xcode, iOS 27.2, an iPhone 16, `simctl launch` without `--stdout` and
`--stderr`, three tries; on a miss, the simulator's log of the app and WebKit. One runtime, so its mutants run there.
`.github/workflows/iphone-named-buffer-live.yml`, at most three jobs. *Setup, 2026-12-27:* job 52153548953 at
`dca8ebf76` (Xcode 27.3, macOS 27.0.1, iOS 27.2 with WebKit 8625.2.8.10.7) stopped 5 min after the simulator was made, in
its boot, install or the app's container lookup (the 60 s limit, most likely), before any launch; each step is now
timed in the progress rows and given 5 to 20 min, as the other harness gives them none. Not counted.

* **Step 3** gains two arms in the same seeded rounds: `scheme` (1 MiB `fetch`ed from the app's scheme into an
  `ArrayBuffer`, 16 times as one interval, as the yardstick) and `bufferLive16` (the live mapping's `asUTF16String`,
  through each 16-bit converter).
* **P7** (*theory*). The scheme arm costs less a MiB than the named buffer's string through its fastest exact converter
  (one copy across processes and one into the page against a load and a store a 16-bit unit, *LSP*). Refuted by: the
  buffer's fastest exact arm under the scheme's in the median of the rounds.
* **Counted:** the first job at or after this amendment's commit whose iOS 27 rows reach `done`; P1 and P2 read from
  its `named-buffer` and `worker` rows.

**Amendment, 2026-12-27 19:57 UTC (`41f25f202`), pushed before the run it governs, by the session that runs it** (so not blind; the
review of run 52155015626 found the app building the scheme's frame inside each timed fetch, and the live check's
discriminator never mutated). The scheme arm alone changes: the app builds pattern A once at start and answers every
`frame.bin` with that `Data`; the per-request fill is removed. The page, its seeded order and every other arm are
unchanged.

* **P8** (*theory*, the review's: a checked scalar fill at 0.5 to 1 ns a byte). The scheme arm costs 2.0 to 2.5 ms a
  MiB, below run 52155015626's 3.00, and stays above the buffer's string through `loop16` (about 1.2). Refuted by: the
  scheme's median within 0.2 ms of 3.00, or under the buffer's `loop16` median.
* **Step 6** gains a third mutant, `stale`: the app's `write-live` writes nothing. Its `live` and `liveOff` rows must
  read `heldAfter: A`, `freshAfter: A`; B on either means the check cannot tell a share from a later copy.
* **Counted:** the first `iphone-named-buffer-live.yml` job at or after the commit that builds the frame once whose
  iOS 27 rows reach `done`; the table, P7 and the verdict restated from it, run 52155015626 kept beside it.

## Results (*measured*, behaviour; times only between arms of one app on one runner)

**Runs.** Setup runs, each listed with its rows under [`iphone-memory-doors/runs/`](iphone-memory-doors/runs/):
51849326285 at `4e17596db`, 51856917321 at `861414b91`, 51862470730 at `82c11a2bb` and the iOS 27 job of 51865418978 at
`76922e98e` (iOS 27: §iOS 27 below). **Counted, iOS 26:** run **51865418978** at **`76922e98e`**, the protocol at
`12d9d110f`: iOS 26.2 and 26.5 simulators, iPhone 17, Xcode 26.6, macOS 26 runner. *Amended 2026-12-26 00:40, after
the iOS 26 rows were seen:* a runner's job is counted on its own when every runtime of its major reaches `done`, since
the two runners fail apart; the protocol said the run as a whole. **Counted after the amendment:** run
**51888871640** at **`6445cf61d`**, its `macos-26` job (the same runtimes, device, Xcode and runner), below the first two.

| door | iOS 26.2 | iOS 26.5 | mutants (26.2, one round) |
| --- | --- | --- | --- |
| JavaScriptCore in the app: our 1 MiB without a copy | exact; the app's later write seen by script, and script's by the app | same | `native`: not exact |
| JavaScriptCore: what it offers | `WebAssembly` and `Atomics`; no `Worker`, `fetch`, `document`, `setTimeout`, `queueMicrotask`, `TextEncoder`, `TextDecoder`, `crypto`, `SharedArrayBuffer`, `OffscreenCanvas`, `createImageBitmap`, `VideoDecoder`; the copier module runs exact (a simulator: its JIT is the Mac's, see limits) | same | — |
| named buffer, the app's side | not offered (`addBuffer:name:contentWorld:` does not answer) | same | — |
| named buffer, the page's side: `typeof webkit.buffers` | `undefined` | **`object`**, every 26.5 row of the three runs (*corrected 2026-12-26*: this row read "same" before) | — |
| our worker sees `webkit` | no (`undefined`) | no | — |
| a 1 MiB string posted to our worker, converted there | exact | exact | — |
| file door: the app opens the panel and answers it | the panel asked, the file handed (1 MiB) | same | — |
| file: read on the main thread, in the worker (`FileReaderSync`, `arrayBuffer`) | exact, exact, exact | same | `native`: none exact |
| file: after the app rewrites it in place; after it grows it | the old bytes (A) both times, main thread and worker | same | — |
| **held main thread, 500 ms: worker `ping` (control)** | answered at the hold's start, 5 of 5 (499–501 ms before its end) | 5 of 5 (500 ms) | — |
| **held: worker reads the file** | after the hold, 5 of 5 (37–42 ms after its end), exact | 5 of 5 (27–41 ms after), exact | `native`: not exact |
| **held: worker `fetch`es 1 MiB from the app's scheme (control)** | after the hold, 5 of 5 (9–33 ms after), exact | 5 of 5 (5–33 ms after), exact | `native`: not exact |
| **held: 1 MiB over a data channel, both ends in our worker** | **during the hold, 5 of 5** (267–417 ms before its end), exact | **during the hold, 5 of 5** (394–436 ms before), exact | `page`: not exact |

**Strings into bytes**, ms a MiB, median of five rounds of 16 MiB each (runner times, arms interleaved; the yardstick is
the plain copy of an `ArrayBuffer`). *Corrected 2026-12-26:* in this run the yardstick summed 16 intervals of 1 MiB on a
clock that steps by 1 ms (rounds of 1 to 9 ms), so its column is noise and P3 is decided on the table after the
amendment, below:

| source → converter | exact | iOS 26.2 | iOS 26.5 |
| --- | --- | --- | --- |
| `ArrayBuffer` → copy (yardstick) | yes | 0.25 | 0.12 |
| page's 16-bit string → `loop16` | yes | 0.63 | 1.00 |
| page's 16-bit string → WebAssembly, string builtins | yes | 2.19 | 2.44 |
| page's 16-bit string → WebAssembly, `charCodeAt` imported | yes | 2.31 | 2.31 |
| page's 16-bit string → `TextEncoder.encodeInto` | **no** (1 556 480 bytes for 1 048 576) | 5.50 | 5.31 |
| page's 8-bit string → `latin1` loop | yes | 1.62 | 1.13 |

JavaScriptCore on iOS 26 offers WebAssembly's string builtins: a module compiled with `{builtins: ["js-string"]}`
instantiates with no import given (`converters` in every page row). The `page` mutant's `loop16` is not exact.

**Repeated** at `c8138500d` (run 51880252198, the app in a scene, otherwise the same): every check the same, and the
channel within the hold 8 of 10, the two others in round 1 (332 and 44 ms after its end), exact. Over both runs the
channel answered during the hold 18 of 20 times; the worker's file read and the scheme's `fetch` 0 of 20 each.

**After the amendment** (run 51888871640, P6 and the yardstick as one interval of 16 MiB):

* **The data channel, under the held main thread: during the hold 5 of 5 on 26.2 (343–418 ms before its end) and 5 of 5
  on 26.5 (207–389 ms), exact.** P6 holds. The `page` mutant's channel: "neither at 1000"; the `native` mutant leaves
  it exact (the page makes those bytes). The controls as before: `ping` at the hold's start 10 of 10, the scheme's
  `fetch` after its end 10 of 10 (4–38 ms), the worker's file read after its end 5 of 5 on 26.2 (28–42 ms).
* **A miss:** on 26.5 the app was asked for the panel and answered it, and the page's input had no `change` within its
  15 s, so the file rows of 26.5 are missing in this run; they passed in the two before. Nothing the verdict rests on.
* **Strings into bytes**, ms a MiB, median of five rounds of 16 MiB, the yardstick timed as one interval:

| source → converter | exact | iOS 26.2 | × copy | iOS 26.5 | × copy |
| --- | --- | --- | --- | --- | --- |
| `ArrayBuffer` → copy (yardstick; rounds 1 to 11 ms for 16 MiB) | yes | 0.31 | 1 | 0.44 | 1 |
| page's 16-bit string → `loop16` | yes | 1.38 | 4.4 | 1.50 | 3.4 |
| page's 16-bit string → WebAssembly, string builtins | yes | 2.81 | 9.0 | 3.44 | 7.9 |
| page's 16-bit string → WebAssembly, `charCodeAt` imported | yes | 2.69 | 8.6 | 4.25 | 9.7 |
| page's 16-bit string → `TextEncoder.encodeInto` | **no** (1 556 480 bytes) | 6.06 | — | 8.69 | — |
| page's 8-bit string → `latin1` loop | yes | 1.88 | 6.0 | 1.81 | 4.1 |

  The arms' own times moved between runs (`loop16` 0.63 to 1.38 ms a MiB on 26.2): runners differ; only the ratios
  within one run are read. The closest an exact arm came, round against round, is `loop16`'s fastest on 26.5 at 2.0×
  the copy's slowest.

**iOS 27: not measured.** *Corrected 2026-12-26:* this paragraph put the misses on the runner and gave one Xcode and
"no row in 5 minutes" for every job; the rows say otherwise. Six jobs on the `xcode-27` runner (macOS 27.0.1, iOS 27.0
to 27.2 simulators, iPhone 17), each with its rows where it left any, under `runs/setup-*-ios27/`:

| run, commit | Xcode | what came back |
| --- | --- | --- |
| 51849326285, `4e17596db` | the newest, not recorded | nothing: the job ended at its 65 min limit, no artifact |
| 51856917321, `861414b91` | 27.3 (the newest) | iOS 27.0 booted, the app launched, **no row from it** in 300 s: a `timeout` row, no screenshot; 27.2's name misread (`iOS-27-2-`; the workflow's pick fixed 2026-12-26, read against this run's runtime list, not rerun); the job ended at 65 min |
| 51862470730, `82c11a2bb` | 27.1 (the image's) | iOS 27.0 booted in 3 min; `simctl launch` did not return within its 120 s and the script stopped there; no row; the job ended 6.5 min after it began |
| 51865418978, `76922e98e` | 27.1 | iOS 27.0 booted in 3.5 min; `simctl launch` did not return in 300 s ("Alarm clock"), then no row in 300 s more, 12 min in all; iOS 27.2 booted in 10 min, the same; **no row from the app** |
| 51880252198, `c8138500d` (the app in a scene) | not recorded | nothing: the job ended at 55 min with its step unfinished, no artifact |
| 51888871640, `6445cf61d` (the `launch` and `scene` rows) | not recorded | nothing: the step ran past its own 65 min limit and the job was stopped at 80 ("The job has exceeded the maximum execution time of 1h20m0s"), no artifact |

So in three jobs the runner booted an iOS 27 simulator and the app was launched or asked to be, and the app wrote no row,
not even JavaScriptCore's, which needs no web view; in the other three nothing came back to read. **Where the app stops
on iOS 27 is unknown**: the rows written first at launch were carried only by the last job, which returned nothing.
The app's start under iOS 27's SDK, the harness's launch, and the runner each fit what was seen; none is shown.
*Corrected 2026-12-27:* this read "Owed with it: P1 (live or snapshot), P2 on iOS 27, and the time of the buffer's
string into bytes"; all three are below.

**iOS 27.2, counted (2026-12-27).** Run **52155015626** at **`7a22a23b2`** (the amendment at `dca8ebf76`, pushed before
it): `xcode-27` runner, macOS 27.0.1, Xcode 27.3, the iOS 27.2 simulator (24B8117) with **WebKit 8625.2.8.10.7**, an
iPhone 16; 118 counted rows and 38 for each mutant, every visit to `done`. Rows:
[`runs/52155015626-7a22a23b2-ios27/`](iphone-memory-doors/runs/52155015626-7a22a23b2-ios27/); the setup job before it,
[`runs/setup-52153548953-dca8ebf76-ios27/`](iphone-memory-doors/runs/setup-52153548953-dca8ebf76-ios27/).

*Where the app had stopped.* Not in the app: its first launch returned in 2 s and the delegate, scene and every door
followed. The steps before it took, timed: boot 4 s, `bootstatus` 172 s, install 115 s, the container lookup 5 s, then
launch 2 s. The earlier jobs gave `simctl launch` 120 to 300 s and stdout and stderr redirects, the setup job its
container lookup 60 s; which of these stopped each is not shown (the jobs left no step times), only that the harness of
`ios-paint-steps.yml`, unlimited steps and no redirects, runs the app on this runner.

| what | iOS 27.2 (*measured*) |
| --- | --- |
| named buffer, the app's side | offered; the read-only mapping page-aligned (`readOnlyPageAligned: true`) |
| the page's `webkit.buffers` | `object`, names `live`, `liveOff`, `heap` |
| `live` (page-aligned, read-only): string held from before the app's write / a fresh one after | **A before; held B, fresh B** |
| `liveOff` (16 bytes in, same mapping) | **A before; held B, fresh B** |
| our worker: `typeof self.webkit`, `buffers` | `undefined`, `undefined` |
| a 1 MiB string posted to the worker, converted there | exact |
| off the held main thread, answered before the hold's end (5 rounds) | `ping` 5, `rtc-send` 5 (54 to 411 ms before), `fetch` 0, `read-file` 0 |
| file door, JavaScriptCore door | as on iOS 26 (rows) |
| mutants | `native` spoils every arm the app's bytes feed (both buffers, the scheme, the file, `live` and `liveOff`); `page` spoils every `loop16` arm and `rtc-send`; neither touches the rest; `stale` (run 52163219143): below |

The write is after the sharing: `addBuffer` runs before the web view exists, the page reads A from both strings, then
asks `write-live`, the app writes B through its writable mapping and replies, and only then the page reads again.

**iOS 27.2, counted again with the frame built once (2026-12-27).** Run **52163219143** at **`79a59ef93`** (the
amendment at `41f25f202`, pushed before it): the same runner label, macOS, Xcode and simulator, WebKit 8625.2.8.10.7;
118 counted rows and 38 for each of three mutants, every visit to `done`. Rows:
[`runs/52163219143-79a59ef93-ios27/`](iphone-memory-doors/runs/52163219143-79a59ef93-ios27/). Every behaviour row
reads as in run 52155015626 (`live` and `liveOff` A, then held B and fresh B; the worker without `webkit`; off the held
main thread `ping` 5 and `rtc-send` 4 of 5, `fetch` and `read-file` 0). The `stale` mutant reads **A before, held A,
fresh A** on `live` and `liveOff`, as the amendment predicted: the check tells a share from no write.

Strings into bytes, 1 MiB, five rounds in the seeded order, median ms a MiB over 16 MiB an arm (get + convert; the
two parts in brackets are each their own median, so they need not sum to the total's), each exact unless said; the ratio to the plain copy of the same run (0.19 ms a MiB in both, a 3 ms interval on a 1 ms clock):

| arm | run 52163219143, ms a MiB | × copy | run 52155015626, ms a MiB |
| --- | --- | --- | --- |
| plain copy (yardstick) | 0.19 | 1 | 0.19 |
| `buffer16` (`heap`) → `loop16` | 1.31 (0.38 + 1.00) | 6.9 | 1.19 (0.50 + 0.56) |
| `bufferLive16` (`live`) → `loop16` | 1.19 (0.44 + 0.75) | 6.3 | 1.19 (0.44 + 0.81) |
| `buffer8` → `latin1` | 1.44 | 7.6 | 1.56 |
| page's 16-bit string → `loop16` | 3.38 | 17.8 | 2.56 |
| `bufferLive16` → WebAssembly, `charCodeAt` imported / string builtins | 3.06 / 2.75 | 16.1 / 14.5 | 2.94 / 3.13 |
| **the app's scheme, `fetch` into an `ArrayBuffer`** | **1.12** | **5.9** | 3.00, the app building each frame inside the fetch |
| any source → `encodeInto` | 6.75 to 8.75 | 36 to 46; **not exact** (1 556 480 bytes) | 7.3 to 8.8 |

The buffer's string costs 0.38 to 0.50 ms a MiB to get, though the source makes it over the mapping with no copy; why
is not shown. With the frame built once, the scheme and the buffer's `loop16` overlap round against round (scheme 0.69
to 1.81, `live` 0.94 to 1.56) and their medians are a clock step apart (0.06 ms a MiB): **a tie** on this runner. In run
52155015626 they did not overlap (scheme 2.56 to 3.13), so about 1.9 ms of its 3.00 was the app's fill (*derived*, two
runs of one runner label, each against its own copy: 16.0× then 5.9×), more than the review's 0.5 to 1 (*theory*).

## Verdict (scope: iOS 26.2, 26.5 and 27.2 simulators, behaviour; WebKit's source at the tags named)

* **iOS 27.2: the named buffer is live, one way, read on the main thread only** (*measured*, runs 52155015626 and 52163219143). P1 holds
  for the page-aligned span and is **refuted** for the span 16 bytes in, which is live too on the 625 train the
  simulator runs, where a span in a read-only region is wrapped whatever its alignment; from the 626 train an unaligned
  span is a snapshot by source (*derived*, §Doors), so there P1 holds as written. P2 holds, measured. P3 holds: no
  exact arm within 2× of the copy (6.3× at best). **P7 holds, by a clock step, and is a tie**: with the frame built
  once (run 52163219143) the scheme costs 1.12 ms a MiB and the buffer's string through `loop16` 1.19, their rounds
  overlapping. *Corrected 2026-12-27:* this read "**P7 is refuted**: the buffer's string through `loop16` costs 1.19 ms
  a MiB against the scheme's 3.00, 0.4×, on this runner"; the 3.00 included the app building each frame. **P8 is
  refuted**: the scheme fell below the buffer's `loop16`, not to 2.0–2.5. The `stale` mutant reads A where the
  amendment predicted. A string the page already holds changes under it. *Beside it, 2026-12-27:* built as a link, the figure is not the link's (*measured*, run 52171714477 on the iOS 27.2 simulator, one job, ratios within it): a slot's string and pass with its transfer 2.5 to 3.1 ms a MiB by the bridge's clock, and the page's main thread, by a meter while the whole viewer runs, 0.89 and 0.92 × the scheme's with each slot its own buffer (*corrected 2026-12-28*: in two rounds; the six-round rerun, run 52184899878, has it above the scheme's in 5 of 6, geometric mean 1.29 ×, so the scheme stays), 1.6 to 1.9 × with one buffer for the ring ([`iphone-named-buffer-link.md`](iphone-named-buffer-link.md)); the tie with the scheme holds for the slotted form, inside the rounds' spread, and one buffer read whole loses.

* **P4, P5 and P6 hold (*measured*); P2 holds by source (*derived*: `buffers` is on `WebKitNamespace`, `Exposed=Window`,
  `W:Source/WebCore/page/WebKitNamespace.idl:34`; on iOS 26 there is no buffer for a worker to miss); P3 holds in
  part; P1 is not tested.** P3, on the run after the amendment: `encodeInto` is not exact, the plain loop and both
  WebAssembly forms are; by medians the loop costs 3.4–4.4× the plain copy and the WebAssembly forms 7.9–9.7×, so no
  exact arm came within 2× of the copy (at the rounds' extremes, 2.0×; the yardstick is 1 to 11 ms on a 1 ms clock).
* **One public door passes bytes to our worker without the page's main thread: a WebRTC data channel whose ends live in
  the worker** (exact, during a held main thread 10 of 10 in the run P6 was written for, 18 of 20 in the two before,
  *measured*; why, *derived*: WebKit's packets and the channel's messages go to the worker's context directly). It was tried between two peers in the page; the app's own
  peer is not built. By the decision's first row it is **an arm beside the scheme and the local socket**.
* Every other door either waits for the page's main thread (the file the app hands, the scheme: *measured*; the named
  buffer, read only on the main thread: *derived*), copies the whole of what it hands (the file, at each pick:
  *derived* and *measured*), or is not a door (the rest of the table, by source or official page).
* **The leanest that stands, by copies, on iOS 27:** the named buffer, 0 copies into the web process for a read-only
  mapping whose start and length are multiples of `vm_page_size`, then one pass in script on the main thread, which is the decoder's input copy when it writes
  into the decoder's WebAssembly memory by the string builtins (*derived*). *Corrected 2026-12-27, twice:* this read
  "read-only page-aligned mapping" and "its time not measured", then "any span of a read-only region is shared at the
  simulator's train"; the rule is the aligned mapping, live at `WebKit-7625.2.8.10.7` (*measured*) and the only span
  `wrapMapWithZeroedEdges` shares at `WebKit-7626.1.17.10.8` (*derived*); an unaligned span is live on the 625 train, a
  snapshot from 626 by source. The pass costs 1.19 ms a MiB by the plain loop, 2.75 by the builtins, against the scheme's 1.12
  with its frame built once, a tie by time (*measured*, iOS 27.2, run 52163219143; it read "3.1 by the builtins,
  against the scheme's 3.00", the app's fill inside that figure); the buffer's gain is the copy it saves, not time. *Beside it, 2026-12-27:* built as a link, the figure is not the link's (*measured*, run 52171714477 on the iOS 27.2 simulator, one job, ratios within it): a slot's string and pass with its transfer 2.5 to 3.1 ms a MiB by the bridge's clock, and the page's main thread, by a meter while the whole viewer runs, 0.89 and 0.92 × the scheme's with each slot its own buffer (*corrected 2026-12-28*: in two rounds; the six-round rerun, run 52184899878, has it above the scheme's in 5 of 6, geometric mean 1.29 ×, so the scheme stays), 1.6 to 1.9 × with one buffer for the ring ([`iphone-named-buffer-link.md`](iphone-named-buffer-link.md)): the gain stays the copy, not time, and only with each slot its own buffer. **Off the main
  thread:** the data channel, its copies not counted (*theory*: at least the WebSocket's, plus DTLS and SCTP in both
  processes).

## What it changes

* The total-cost trial's form gains an iPhone arm: a data channel from the app's Rust to our worker. Its kit: an ICE,
  DTLS and SCTP peer in the app (no Apple framework offers one; an open-source Rust stack would, *theory*), the
  offer and answer carried by the existing script messages, the channel's two ends created by the page and its
  receiving end moved to our worker at once (a channel is movable only in the task that made it,
  `W:Source/WebCore/Modules/mediastream/RTCDataChannel.cpp:61-64`). Unknown, and the first thing such a trial settles:
  whether WebKit accepts the app's 127.0.0.1 candidate, the copies, and the processor per GiB beside the scheme.
* *Corrected 2026-12-27:* this read "The named buffer stays a theory arm until the app runs on an iOS 27 simulator".
  It ran: the named buffer is an **arm on iOS 27**, live, one page-aligned memory shared once, the page's main
  thread paying about the scheme's time to turn a MiB into bytes (1.19 against 1.12 ms, run 52163219143; *corrected
  2026-12-27*, it read "about 0.4× the scheme's time", the scheme's figure then including the app's fill); its link in words is §The named buffer as a link. Its kit goes to the
  total-cost trial's form beside the data channel. *Beside it, 2026-12-27:* built as a link, the figure is not the link's (*measured*, run 52171714477 on the iOS 27.2 simulator, one job, ratios within it): a slot's string and pass with its transfer 2.5 to 3.1 ms a MiB by the bridge's clock, and the page's main thread, by a meter while the whole viewer runs, 0.89 and 0.92 × the scheme's with each slot its own buffer (*corrected 2026-12-28*: in two rounds; the six-round rerun, run 52184899878, has it above the scheme's in 5 of 6, geometric mean 1.29 ×, so the scheme stays), 1.6 to 1.9 × with one buffer for the ring ([`iphone-named-buffer-link.md`](iphone-named-buffer-link.md)); that page's verdict, provisional: the slotted buffer is the iPhone's link on iOS 27, the scheme where the system has none.
* iOS 26.5's page already has `webkit.buffers` (*measured*), but its app side is not public there: at the tag read, the
  only public way in is `addBuffer:name:contentWorld:`, `WK_API_AVAILABLE(macos(27.0), ios(27.0), visionos(27.0))`
  (`WKUserContentController.h:152`), which 26.2 and 26.5 do not answer (*measured*); the one other way,
  `- (void)_addDataSpan:(std::span<const uint8_t>)dataSpan name:(NSString *)name contentWorld:(WKContentWorld *)world;`,
  is in `WKUserContentControllerInternal.h:48`, a C++ span in no SDK header (*derived*: private). The verdict does not
  change. Not read: 26.5's own WebKit tag, which is older than the one read.
* Nothing in the product changes: no defect or waste a reader pays was found (the doors are the lab's).

## The named buffer as a link (*theory*, from the run and the source; not tried)

* **One memory, shared once.** At start the app maps a ring of frame slots twice, read-only and writable, and adds the
  read-only view as one buffer whose start and length are multiples of `vm_page_size` (an unaligned one is a snapshot
  from the 626 train, *derived*: §Doors); it is never added again, since later writes show (P1). Our Rust writes a frame into a
  free slot through the writable view: the frame's only copy into memory the page reads.
* **How the page learns of a write:** a script message from the app, `callAsyncJavaScript` with the slot and its length
  (numbers only); the page's main thread then reads `asUTF16String()`, turns the slot's units into bytes in the worker's
  input (one pass, 1.19 ms a MiB here; *beside it, 2026-12-27*, as a link (*measured*, run 52171714477 on the iOS 27.2 simulator, one job, ratios within it): a slot's string and pass with its transfer 2.5 to 3.1 ms a MiB by the bridge's clock, and the page's main thread, by a meter while the whole viewer runs, 0.89 and 0.92 × the scheme's with each slot its own buffer (*corrected 2026-12-28*: in two rounds; the six-round rerun, run 52184899878, has it above the scheme's in 5 of 6, geometric mean 1.29 ×, so the scheme stays), 1.6 to 1.9 × with one buffer for the ring ([`iphone-named-buffer-link.md`](iphone-named-buffer-link.md))), and transfers that `ArrayBuffer` to our worker, no copy. A worker cannot read
  the buffer (P2), so this pass is on the main thread, as the scheme's `fetch` is.
* **How the app learns of a read:** the page's answer as a script message (`ask`, slot number) once its pass is done;
  the slot is free from then. The page never keeps the string past its pass: a held string changes when the app writes
  (measured), and the engine assumes a string's value fixed (*theory*: a hash or an atom cached over it would go stale).
* **A full memory:** every slot written and not yet answered: the app writes nothing over an unanswered slot; it holds the
  frame and stops reading from the network, and QUIC's flow control slows the server. The ring's size bounds what the
  page can owe; one slot for the largest frame is the least that works.
* Bytes cross once into the page's process (none copied by WebKit) against the scheme's at least one more; both sit on
  the page's main thread. What is not known: the time a write takes to show (here only after a reply), and an iPhone's.

## Doors read in source and in official pages

Each door a native part could use to put bytes before our page's script, in the order the brief gives. **Public**: in
the SDK for any app. **Private**: WebKit SPI, refused at App Review (*theory*: Apple's review guideline on non-public
API, not fetched here). **Not offered**: no such door exists.

| door | standing | what closes it or what it costs (labelled) |
| --- | --- | --- |
| **named buffer** (`addBuffer:name:contentWorld:`) | public, iOS 27 | `WK_API_AVAILABLE(macos(27.0), ios(27.0), visionos(27.0))` (`W:Source/WebKit/UIProcess/API/Cocoa/WKUserContentController.h:152`); a page-aligned span in a region that is readable and not writable is wrapped, not copied: `if (isInReadOnlyRegion(dataSpan)) sharedMemory = WebCore::SharedMemory::wrapMapWithZeroedEdges(dataSpan);`, else `SharedMemory::copyBuffer` (`WKUserContentController.mm:262-271`, derived); the page gets a string over the mapping, `ExternalStringImpl::create(spanReinterpretCast<const char16_t>(m_sharedMemory->span()), …)` (`W:Source/WebKit/WebProcess/UserContent/SharedMemoryJSBuffer.cpp:49`), no copy. Live or not, and the pass into bytes: §Results. **At the simulator's train** (`WebKit-7625.2.8.10.7`, read 2026-12-27): no alignment asked, `if (isInReadOnlyRegion(dataSpan)) sharedMemory = WebCore::SharedMemory::wrapMap(dataSpan, WebCore::SharedMemoryProtection::ReadOnly);` (`WKUserContentController.mm:262-263`), whose handle is `mach_make_memory_entry_64(…, machProtection(protection) \| VM_PROT_IS_MASK \| MAP_MEM_VM_SHARE \| MAP_MEM_USE_DATA_ADDR, …)` (`W:Source/WebCore/platform/cocoa/SharedMemoryCocoa.mm:154-167,196`): a share, so `liveOff` is live as measured. **From the next train** (`WebKit-7626.1.17.10.8`) `wrapMapWithZeroedEdges` shares only a span whose start and end are page multiples, `if (start == interiorStart && end == interiorEnd)` / `return wrapMap(data, Protection::ReadOnly);`, and otherwise copies the interior, `mach_vm_remap(…, mach_task_self(), interiorStart, true, …)`, and `memcpySpan`s the edges (`W:Source/WebCore/platform/cocoa/SharedMemoryCocoa.mm:172-215`): a snapshot (*derived*, not measured); `removeBufferWithName:contentWorld:` (`WKUserContentController.h:158`) takes one away. |
| **WebGPU or WebGL texture, a video frame, from an `IOSurface`** | not offered | WebGPU's external texture takes `required (HTMLVideoElement or WebCodecsVideoFrame) source;` (`W:Source/WebCore/Modules/WebGPU/GPUExternalTextureDescriptor.idl:33`); a `VideoFrame` is made from a `CanvasImageSource`, another frame, or `[AllowShared] (ArrayBufferView or ArrayBuffer) data` (`W:Source/WebCore/Modules/webcodecs/WebCodecsVideoFrame.idl:48-50`): every source is already the page's. No public WebKit API takes an `IOSurface` from the app (not found in `WKWebView.h`, `WKUserContentController.h`, `WKURLSchemeHandler.h`). A video the app serves would pass a lossy codec: not exact (*theory*). |
| **WebCodecs, `ImageBitmap`, a media source** | not a door | each takes bytes the page already holds (*derived* from their constructors, as above); they come after a door, not instead of one |
| **a file handed by the app**: `<input type=file>` answered by `runOpenPanelWithParameters` | **public, iOS 18.4**; works (§Results) | `WK_API_AVAILABLE(macos(10.12), ios(18.4), visionos(2.4))` (`W:Source/WebKit/UIProcess/API/Cocoa/WKUIDelegate.h:295`); the app can open the panel itself, since `evaluateJavaScript` runs with `forceUserGesture:YES` (`W:Source/WebKit/UIProcess/API/Cocoa/WKWebView.mm:1281`). On iOS WebKit **copies each file** the app names: `[WKFileUploadPanel _moveToNewTemporaryDirectory:url … asCopy:YES]` (`W:Source/WebKit/UIProcess/Cocoa/UIDelegate.mm:920`, under `#if PLATFORM(IOS)`), so the page reads a snapshot, one whole-file copy a pick. A worker's read is a `ThreadableLoader` (`W:Source/WebCore/fileapi/FileReaderLoader.cpp:124,129`), so it goes through the page's main thread (*LL* S2). |
| **drag and drop** | not a door | needs a person's touch on the web view (*theory*: no API makes a drop session without one) |
| **`loadFileRequest:allowingReadAccessToURL:`** | out: the origin | the page's origin becomes `file:` (*LSP* §3) |
| **a website data store the app fills** (origin private file system, Cache, IndexedDB) | not offered | `WKWebsiteDataStore` fetches and removes records, and from iOS 26 `fetchDataOfTypes:` and `restoreData:` a "serialized blob" (`W:Source/WebKit/UIProcess/API/Cocoa/WKWebsiteDataStore.h:96,102`), but only of local storage: `if ([dataType isEqualToString:WKWebsiteDataTypeLocalStorage])`, anything else `"This API does not support fetching: "` (`WKWebsiteDataStore.mm:605-611`). Strings, a private format, the whole store at once: no frame route. The files on disk are WebKit's private layout (*LSP* §3). |
| **a WebRTC data channel on the loopback**, its ends in our worker | public (`RTCPeerConnection`, `Exposed=(Window,Worker)` channels, `W:Source/WebCore/Modules/mediastream/RTCDataChannel.idl:32`); **the one door found that skips the page's main thread** (*derived*, tried in §Results) | packets reach the web process off the main thread: `void LibWebRTCNetwork::signalReadPacket(…)` `ASSERT(!WTF::isMainRunLoop());` (`W:Source/WebKit/WebProcess/Network/webrtc/LibWebRTCNetwork.cpp:134-136`); a channel whose end lives in a worker is handed each message by `ScriptExecutionContext::postTaskTo(*m_contextIdentifier, …)`, and only a channel with no context goes by `callOnMainThread` (`W:Source/WebCore/Modules/mediastream/libwebrtc/LibWebRTCDataChannelHandler.cpp:228-236`); a channel moved to a worker in the same process keeps that handler (`RTCDataChannel.cpp:367-368`). Costs (*theory*): the app must speak ICE, DTLS and SCTP (no Apple framework does; a Rust stack would); DTLS and SCTP in both processes; the packets cross WebKit's network process as the WebSocket's do; whether WebKit accepts a candidate on 127.0.0.1 from the app is not read. |
| **`WKWebExtension` native messages** | public, but text | `webExtensionController:sendMessage:(id)message toApplicationWithIdentifier:…` (`W:Source/WebKit/UIProcess/API/Cocoa/WKWebExtensionControllerDelegate.h:188`): a JSON-like `id`, as the script messages (*LSP*); our page would also have to be an extension's |
| **the inspector, injected bundles, remote object registries** | private | `_WKRemoteObjectRegistry`, `WKWebProcessPlugIn` and the inspector's channel are SPI (underscore-prefixed or not in the iOS SDK's headers, *derived* from the public headers' absence); refused at App Review (*theory*) |
| **JavaScriptCore in the app's own process** | public, but not our page | `JSObjectMakeArrayBufferWithBytesNoCopy … JSC_API_AVAILABLE(macos(10.12), ios(10.0))`, "A JSObjectRef Array Buffer whose backing store is the same as the one pointed to by bytes" (`J:Source/JavaScriptCore/API/JSTypedArray.h:151,154`); no `document`, `Worker`, `fetch` or timers (§Results); and on an iPhone no JIT unless the process holds `dynamic-codesigning` or `com.apple.developer.cs.allow-jit` (`J:Source/JavaScriptCore/jit/ExecutableAllocator.cpp:136`), which an App Store app does not (*theory*). So our decoders could run there only as WebAssembly without a JIT, and the painter not at all; the bytes would still have to reach the web view by one of the doors above. |
| **BrowserEngineKit** | public, but not for us | "Create a browser that renders content using an alternative browser engine." (O1); "In apps that aren't browsers, you can embed only an alternative browser engine of which you have ownership" (O1); "Support for alternative browser engines varies by geographic region: To request the entitlements in the EU … To request the entitlements in Japan" (O1); iOS 17.4 (O1's platforms). It replaces WebKit rather than opening it: no door into a `WKWebView`. |

## Not done, and to whom

* iOS 27 on the simulators: done 2026-12-27 (§Results). Not tried: the link of §The named buffer as a link (its ring,
  the page's word for a read, a full memory), the time a write takes to show, an iPhone. *Beside it, 2026-12-27:* the link was
  tried, run 52171714477 ([`iphone-named-buffer-link.md`](iphone-named-buffer-link.md)): exact, a full ring held without an overwrite, the mutant caught; still owed there: a step painted
  while a fill crosses, the time a write takes to show, an iPhone.
* The app's own data-channel peer: owed to the total-cost trial's iPhone arm (above).
* Drag and drop, the inspector and private channels: named, not tried (a finger; refused at review).

## Sources (fetched 2026-12-25 UTC)

* **O1** BrowserEngineKit, <https://developer.apple.com/documentation/browserenginekit> (its JSON form), quoted above.
* **O2** GitHub's runner images, `images/macos/xcode-27-arm64-Readme.md` (image `20261216.0451.1`): "macOS 27.0.1",
  Xcode 27.0 to 27.3, "Simulator - iOS 27.0" to "Simulator - iOS 27.3"; the runner label `xcode-27` (the images'
  `README.md`).
* WebKit and JavaScriptCore at `WebKit-7626.1.17.10.8`, at the lines cited.

## Fixtures and limits

Simulators on GitHub's runners: the simulator runs as a macOS process, so what an iPhone's sandbox and code signing
forbid (JIT in an app's own process, `J:Source/JavaScriptCore/jit/ExecutableAllocator.cpp:136`) may be allowed here;
behaviour that depends on them is labelled. No iPhone, no phone time; the runners' times are between arms only. The
page's clock steps by a millisecond, so each string arm is timed over 16 MiB; even so the yardstick's 16 MiB takes 1 to
11 ms, so its ratios carry about a millisecond's grain. The data channel was between two peers
of one page over the simulator's own addresses, not from the app. One tag of WebKit; what an iOS build ships is closed.
iOS 27: two counted jobs (52155015626; 52163219143 with the frame built once), each one iPhone 16 simulator of iOS 27.2 on one `xcode-27` runner, not shown to be the same machine, so times compare only within a job; five rounds; its WebKit 8625.2.8.10.7
read at the open tag of the same train, `WebKit-7625.2.8.10.7` (*derived*: that tag's `Configurations/Version.xcconfig`
has `MAJOR_VERSION = 625;` … `NANO_VERSION = 7;` (lines 24-28), `SYSTEM_VERSION_PREFIX[sdk=iphone*] = 8` (54) and
`BUNDLE_VERSION_Production = $(SYSTEM_VERSION_PREFIX)$(FULL_VERSION);` (57), so an iOS build is 8625.2.8.10.7); no iOS 27.0 or 27.1 visit; a mapping of 1 MiB and 4 KiB, not a ring.

## For the owner, in plain words

The question was whether the app's networking code can hand each picture to our page's code on the iPhone by sharing
its memory, or by passing it with at most one copy, the way Android's new shared memory allows. On iOS 26 the answer is
no for sharing: nothing public lets the page see the app's memory. On iOS 27 it is yes, one way: we finally ran the
test app on GitHub's iOS 27.2 simulator (the earlier tries had stalled in the test harness, not in the app), and
Apple's "named buffer" shares the app's memory with the page live. The app hands over a piece of memory once; when it
later writes new bytes there, the page sees them, even in text it read before. The piece of memory must start and end on
the system's page boundaries: the simulator's WebKit shares any piece live, but the next WebKit, by its source, copies
one that does not, and a copy would show old pictures without any error. So one shared region can carry every
picture: the app writes a picture into a free slot and tells the page which one, the page reads it and says it is
done, and the app never overwrites a slot the page has not finished; if all slots are full, the app stops reading from
the network until one frees. Two limits: only the page's main thread can read it, not our background worker, and it
arrives as text the page must turn back into bytes, about six times the cost of a plain copy on this machine. A
correction to what this page said before: the shared memory is **not** faster than the app's present way (its web
address scheme). The first run had the test app build each picture anew inside the timed scheme fetch; with the picture
built once, as the product does, the scheme takes 1.12 ms a megabyte and the shared memory 1.19, a tie on this machine.
Built as the real link, with the whole viewer running over it (a later run, 52171714477), the page's main thread paid
more than it pays under the scheme, about 1.3 × in six rounds, when each slot is its own buffer (*corrected
2026-12-28*: it read "about what it pays under the scheme (0.89 and 0.92 ×)", two rounds), and 1.6 to 1.9 × when the page
reads one buffer for the whole ring; each slot's text into bytes, with its hand-off to our worker, cost 2.5 to 3.1 ms a
megabyte there, more than the 1.19 above, which had no hand-off and timed a different job.
What the shared memory still saves is a copy of each picture, not time on this simulator; a phone may differ. A WebRTC
data channel remains the one way that skips the busy main thread. Both are now arms for the trial that counts each
link's total cost; neither ran on a real iPhone. **No decision is asked of you by this row.**
