# Which of the app's links costs a reader least on a phone, in the whole app?

**Protocol, written 2026-12-27 before any run of it**, by the row that built its kit, from the brief the app-routes session
wrote. The kit: `lab/page-whole/phone/`, workflow `route-a-phone-kit-2` (artifact `route-a-phone-kit-2`: the APKs;
`route-a-phone-kit-2-dry-run`: the emulator's rows). Nothing here has run on a phone. The dry run's section, at the end,
is an emulator's: behaviour and order only, no time a phone's.

## Why a second sitting

The S23 run of 2026-12-27 ([its record](https://github.com/dary-dc/wt-pacs/blob/claude/work-ledger/docs/queue/PHONE-ROUTE-A-COST-2026-12-27.md) on the work ledger) answered what it asked and
cannot tell two links apart. *Derived*: its fill was 67.8 MB (0.063 GiB); by the links sitting's processor a GiB, decode
on (`PHONE-LINKS-2026-12-26.md`: `journal` 30.9, `port` 33.7, `ws` 43.3, `wt` 40.4 s a GiB, two rounds each), transport
and link are about 2–2.7 s of its 7.75 s, the links' gap about 0.8 s, and its rounds spread by 0.37–1.10 s. It also set a
debug build of the app (`assembleDebug`) beside the browser's release build, cleared the browser before each visit (a
first run every time) and read memory every 2.2 s. This sitting changes each of those, and nothing else is claimed from it.

## The decision

Which link route A's Android app keeps for the page: shared memory with its journal (`page-kept-whole.md` §1's choice,
the port its fallback), the port alone, or the loopback WebSocket; the page's own WebTransport and a browser beside them
as the references a reader would otherwise have.

| outcome (each difference against `journal`, paired by round) | it leads to |
| --- | --- |
| no link resolved from `journal` in any part (below the sensitivity's δ, or rounds of both signs), **and the fill's δ under the smallest predicted gap this row rules on, `port` − `journal`, 2.8 s a GiB** (§Predicted) | the port alone is enough on this phone: the journal's three conditions (`page-kept-whole.md` §1) are not paid for; a row to drop shared memory is proposed to the owner |
| as above, with the fill's δ at or over 2.8 s a GiB | **not resolved at this size**: nothing is proposed |
| `port` or `ws` above `journal` by more than δ in the fill or the paint, every round | §1's choice holds, the port as the fallback |
| `ws`, `port` or `wt` below `journal` by more than δ, every round | §1's choice is reopened with this run's figures beside it |
| `journal` beside the browser | given as seconds of processor a study and MiB against the phone's free memory; **the owner sets what is significant** (no pass-or-fail ratio: the 1.5 and 2.5 of the earlier run had no derivation) |
| an arm outside its predicted interval (§Predicted) | a part is not understood: explained before anything is concluded |
| the sensitivity arm not seen as its known cost (its error over the predicted δ_max below) | the run resolves nothing at that size: no difference under its error is read |

*Amended 2026-12-28, before any counted run, after a blind review*: the first row read "no link resolved from `journal`
in any part (below the sensitivity's δ, or rounds of both signs) | the port alone is enough on this phone: …; a row to
drop shared memory is proposed to the owner", and the fill had no δ. δ_max for the fill (a tenth of `journal`'s 28–36,
about 3.1 s a GiB) is over the 2.8 s a GiB the row rules on, so a run passing δ_max could be blind to that gap; the row
now needs the fill's δ under the gap, and the second row is new.

## Arms

All in one packaged app, `lab/page-whole/android` (`net.wtpacs.pagewhole`), the product's viewer whole, our Rust in the
app's process; the link chosen at start (`MainActivity.kt`):

| arm | the link | proved by (`read.py` `proved`, `on_the_wire`) |
| --- | --- | --- |
| `journal` | `app-session.ts` on shared memory and its journal | the app's facts: link `journal`, the ring written; the server's capture: `wt-pacs/1` |
| `port` | `app-session.ts` on the message port | link `messages`, no ring, arrays posted; `wt-pacs/1` |
| `ws` | the loopback WebSocket to the app's relay | asked `ws`, a relay session opened, nothing posted; `wt-pacs/1` |
| `wt` | the page's own WebTransport in the web view | asked `wt`, no relay session, nothing posted, no ring, the page not over a socket; `h3` alone |
| `burn` | `journal`, plus a known cost (§Sensitivity) | as `journal` |
| `browser` | the same page from the laptop in **Chrome Beta** (`com.chrome.beta`), its own WebTransport | DevTools answers as that package; the page not over a socket; `h3` alone |

`run.sh` refuses any browser but `com.chrome.beta`, `.dev`, `.canary` or `org.chromium.chrome`: the stable channel is
never driven, cleared or named. The series' server runs on the laptop; the phone reaches it over Wi-Fi (`ADDR`). The
capture of the server's side (`CAPTURE=`) needs tshark on the laptop; without it the proof is the app's side alone, and
the result says so.

## The visit

Each arm, each round, two visits in a seeded order (`random.Random(20261227 + round)` over arm × visit):

* **`whole`**: the viewer (`/client/viewer/index.html?post=…&trace=sawtooth-filled&cine=10`), read in five parts on the
  device's clock: **start** (the `am start` to the first exact picture, `firstShown`), **fill** (to the study's last
  frame, `issuedAt + fillMs`), **scroll** (the lab's sawtooth, 25 slices a second, from the fill's end:
  `lab/viewer/trace.js`), **cine** (10 s at the series' rate, on the view worker's clock), **idle** (30 s, the page open,
  nothing asked).
* **`cost`**: the link-cost page (`lab/link-total-cost/page.js`, the shipped downloader, decode on) asking every frame
  again until **1 GiB** has arrived (`BYTES`), its fills' window bracketed by 6 s of idle as `link-total-cost.md`'s visit is.

The page posts its lab result to `collect.py` on the laptop, every arm the same way; the app's facts (what carried the
bytes, the burn's own clock) are read after, outside the count.

## What is read

* **Processor by process**, every **0.5 s** (`sample.sh`, on the device: one `cat` a process each tick, the process list every fourth):
  utime + stime of each of the arm's processes and each of their threads. The app arms: the app (its web view's GPU
  work runs there: `VizWebView`, `Chrome_InProcGp`, `RenderThread`) and its own web view renderer, the one whose name
  ends `:<the app's pid>_<n>` in the same sample (another app's live web view is left out). The browser: its
  browser process, its GPU process and its renderer. A part's figure is linear between the samples at its bounds.
  The **reader's own cost** is the sum. **The kernel's network time**: a process's own system calls are in it; the
  receive path's softirq is not (it runs on whatever was interrupted, or `ksoftirqd`): the device's whole softirq over
  each part is given beside, as **out**. The sampler's own cost is its children's time, in each visit's last line.
* **Memory**: each process's RSS at every sample (the peak a part, by process); PSS by `dumpsys meminfo -c` every 2 s
  (`lab/app-client-cost/sample.py`), the visit's peak. A sampled peak only under-reads.
* **Painting**: **asked** is the page's own (the trace's steps, cine's ticks); **painted** is the draw's GPU fence
  (`settle=fence`, `client/paint/README.md` §When a paint has executed) and cine's draw log (`client/view/clock.js`);
  **shown** is SurfaceFlinger's present of that layer's frame, from one of two of its Perfetto sources in the same trace
  (`frames.pbtxt`, read by `frames.py`), chosen per layer: the one that saw more of the layer's frames, the frame timeline
  on a tie. The **frame timeline**: "Was the frame early, on time or late" (perfetto.dev, *FrameTimeline*), which
  "requires Android 12(S) or higher"; a frame from it is **late** unless "On-time Present"; one **dropped** ("Dropped
  Frame") or with no display frame is not shown, and is counted apart at the time the app had it ready. Its instant is the
  end of the display frame the app's frame went out in (`cast(d.name as int) = a.display_frame_token`, `d.layer_name is
  null`): the app layer's own slice ends at "`max(gpu time, post time)`. **Post time** is the time the app's frame was
  posted to SurfaceFlinger" (perfetto.dev, *FrameTimeline*), a refresh or so before the screen shows it. The **frame
  tracer** (`android.surfaceflinger.frame`): each buffer's present fence, by layer; a frame from it is **untimed** (no
  expected present to be late against). On the app's window the two instants agree within 1 ms for every frame the tracer
  saw (run 52210837512, below). The scroll's and the cine's frames are counted apart.
  *Corrected 2026-12-28*: this said the timeline's frame was "the display's present of the frame" and that a frame was
  "**dropped** when the timeline drops it", while the reader took the app layer's own end as its present and counted a
  dropped frame as shown; the reader now takes the display frame's end and counts a dropped frame apart.
  *Why two, from the sources (2026-12-28):* SurfaceFlinger traces no timeline frame without a vsync id ("No packets can be
  traced with a missing token", `FrameTimeline.cpp`), and its tracer names a layer only for a buffer sent with a dequeue
  time (`Layer.cpp`, `bufferData.dequeueTime > 0` before `traceNewLayer`). Chrome turns its SurfaceControl path off when
  the hardware EGL is "swiftshader" or "emulation" (`gpu/config/gpu_finch_features.cc`, `IsAndroidSurfaceControlEnabled`),
  so on the emulator its page reaches the `SurfaceView` through a buffer queue with no vsync id: the tracer sees it, the
  timeline does not. With SurfaceControl on (Android 13 and up on a phone's GPU), Chrome sets the vsync id on its
  transactions (`ASurfaceTransaction_setFrameTimeline`, `ui/gl/gl_surface_egl_surface_control.cc`) to layers named
  `<package>/ChromeNativeWindowSurface` and `ChromeChildSurface`, which the package's filter keeps: *theory, not seen on a
  phone*. A web view's frames are its app window's, in both. `dumpsys SurfaceFlinger --latency` is not used: on that
  layer it gave the refresh alone (run 52188828695). The processor of the painting threads by name. **Read from the drawing
  buffer only**: nothing. Exactness is each frame's digest where the frame is held (`lab/viewer/levers.js`), not the
  screen; no screenshot is compared.
* **Each part's processor, paint threads, peak RSS and softirq**, first picture ms, the cost visit's s a GiB; then by
  arm the median (range) and each arm's paired difference from `journal` by round (`read.py` `table`).

A visit is a **miss** when its page is not exact, its arm not proved, a window cannot be bounded, or it starts with a
thermal status above 0. Misses are reported, never dropped silently.

## Builds

**Release, not debuggable**, for every app arm: `assembleRelease`, signed with a key made by `build.sh`, with
`<profileable android:shell="true" />`. The source: "Debuggable apps incur significant and varied performance
degradation and aren't useful for measuring timing accurately. This element is strongly recommended for local
performance measurements" (developer.android.com, *&lt;profileable&gt;*). R8 is off in both builds (the lab's classes
stay whole). **Debug beside release, once**: `SITTING=debug`, arms `journal` (release) and `debug` (the same link, the
debug build), each visit after a fresh install of its build. Its difference answers what the earlier run's debug build
cost (its `Jit thread pool` took 0.8–1.0 s of 1.6–2.1 s by the first sample); it is not mixed into the links' table.

## Fairness

* **The same start**: no `pm clear` of any arm (it makes the browser's next start a first run). One uncounted warm visit
  of each arm and each visit first, so every counted visit is a second use; after every visit its page's storage and
  cache are emptied by DevTools (`Storage.clearDataForOrigin`, `Network.clearBrowserCache`) and the browser's tab closed,
  outside the count. The browser's DevTools is on the kit's own socket (`--remote-debugging-socket-name`), never
  `chrome_devtools_remote`, which every Chrome channel opens and the phone's own Chrome may hold; every DevTools call
  first reads `/json/version` and does nothing unless its `Android-Package` is the arm's (*added 2026-12-28*). Each visit starts after both apps are stopped and 5 s quiet.
* **The same screen and canvas**: brightness fixed (128, manual), kept on, upright; the web view's height set to the
  browser's page height in device pixels, read in the browser's warm visit (`heightPx`); every visit's viewport and
  canvas are kept (`view.json`).
* **No dialog over any arm**: windows of another app are closed by Back before each visit, the count kept.
* **Thermal state read** before and after each visit; each visit waits up to 5 minutes for status 0 and a battery under
  38 °C, the wait kept.

## Sensitivity, shown first

The `burn` arm is `journal` with a thread in the app's process (`lab-burn`, `Lab.kt`) spending **100 ms of processor
each second** for the whole visit and holding **64 MiB** written. Its cost is known by its own clock and by its thread's
ticks in the samples. Each part's `burn − journal`, paired by round, against the burn thread's ticks in that part: the
largest error over the rounds is **δ, the smallest difference this run resolves** in that part; it is written by
`read.py` beside the arms' differences, each burn visit paired with `journal`'s of its own round. Memory's δ is the
error against 64 MiB. The fill's is in s a GiB, as its figures are: the burn thread's ticks in the cost visit's fill over
that visit's GiB, against `burn − journal`'s s a GiB; `read.py` then says whether it is under the 2.8 s a GiB of the
decision's first row (*added 2026-12-28*, with that row's amendment). *Predicted*: at most a tenth of the part's
`journal` figure; a δ above it is reported as the outcome's last row.

## Predicted, each arm, from its parts

*Derived*, before the run, from the two S23 sittings (one phone, 2026-12-26 and 2026-12-27, one series); every source a
debug build and the server on the phone or a first-run browser, so each interval is wide, its width part guess:

| arm | the fill, s a GiB, decode on | start to the opening fill's end, s |
| --- | --- | --- |
| `journal` | 28–36 (links sitting 30.9, its two rounds ±8 %, ±15 % for Wi-Fi in place of loopback: the 15 % assumed) | 5.8–6.6: the earlier (a) 7.63–8.18 with the loopback socket, less 0.8–1.0 for the debug build's compiler, less 0.78 for the link over 0.063 GiB |
| `port` | 30–40 (33.7) | 6.0–6.8 |
| `ws` | 38–51 (43.3) | 6.6–7.4 |
| `wt` | 35–47 (40.4; three of its four counted visits stalled there) | 6.5–7.4: the earlier (b) 7.50–8.21, less the compiler |
| `browser` | 35–47 (as `wt`: the same QUIC) | at most 7.31 (the earlier Chrome at the fill's end, first runs), the second use's saving not known |

Memory: `journal`'s 15 s reading about 680 MiB (*derived*: the earlier (a) 642, plus the links sitting's journal − ws
peak, 41); the browser's about 735 (its earlier reading). **Paint per frame has no phone source**: no interval is
predicted; the scroll and the cine are read and given.

## Bearable, from the phone

* **Memory**: no source gives a size Android leaves an app before it ends it; it depends on the phone's other work. The
  kit records `MemTotal`, `MemAvailable` and the low-memory killer's properties; each arm's peak is given against
  `MemAvailable` before its visit. Not set here: **the owner's**.
* **A paint**: one refresh, read from the device (`dumpsys display`); a frame shown later than its on-time present is late.
* **Energy a study**: not measured by this kit, no source: **the owner's**.

## Budget and commands

*Derived*: a visit about a minute on the phone (1 GiB at the earlier Wi-Fi's rate, 30 s idle, 10 s cine), twelve a round,
the warm visits a round: **5 rounds about 80 minutes**, screen on, plus the debug sitting's 3 rounds about 15.

```bash
# On the laptop, the branch checked out; the phone on its cable, on the same Wi-Fi; Chrome Beta installed and opened once.
gh run download <run> -n route-a-phone-kit-2 -D kit          # the APKs and their sums
cargo build --release -p series-server
scripts/demo-series.sh demo dbts_a1                           # demo/dbts_a1.sbnd and its metadata
python3 -m venv /tmp/frames && /tmp/frames/bin/pip install perfetto
ADDR=<the laptop's Wi-Fi address> PYTHON=/tmp/frames/bin/python CAPTURE=<its Wi-Fi interface> OUT=phone \
  lab/page-whole/phone/run.sh demo/dbts_a1.sbnd demo/dbts_a1.metadata.json kit
ADDR=… SITTING=debug ROUNDS=3 OUT=phone-debug lab/page-whole/phone/run.sh demo/dbts_a1.sbnd demo/dbts_a1.metadata.json kit
```

`phone/table.txt` is the table; `phone/rows.jsonl` a row a visit. The run's rows are committed whole.

## The dry run on an emulator (2026-12-27)

*Behaviour and order only; no time, processor second or MiB here is a phone's.* Fixtures: one API 36 x86_64 emulator
(`sdk_gphone64_x86_64`, 4 GiB, software GL), WebView 162.0.8232.0 from a Chromium snapshot, its own browser
(`org.chromium.chrome` 162, in place of Chrome Beta, which an emulator does not carry), one series `dbts_a1`, the server on
the runner, one round, `BYTES` 256 MiB, rows in [`links-on-a-phone/`](links-on-a-phone/).

* **Run 52177998678** (`246b55e1f`): the kit built (release not debuggable and profileable, debug debuggable, both
  ABIs); every visit ran. Its defects, each fixed before the next run: the app's results outlived a visit (no `pm clear`
  any more), so every app cost visit read the first one's; exactness read as a number where the client counts by codec;
  the two builds' keys refused the debug sitting's install; the capture empty; the web view's canvas 1079 × 1575 against
  the browser's 1079 × 1916 at the same viewport (the page's safe-area insets under the system bars); the sampler's own
  children 9.6 s a 60 s visit at 0.25 s.
* **Run 52182774965** (`cfd424fa0`): 24 visits, warm and counted, every one exact. Each app arm's own evidence names its
  link (`journal` the ring written, `port` arrays posted and no ring, `ws` and `wt` as asked); `wt` was refused by the
  proof because the relay's log is appended across visits and the `ws` visit's sessions were in it (fixed: every app
  file removed before a visit); the capture empty again (tshark as root cannot write into the work tree: fixed, its own
  folder). Read with the app's side alone (`table-app-side-proof.txt`), the table is whole: 10 of 12 visits.
  * **The sensitivity arm is seen**: `burn − journal` in the idle part 3.21 s against its thread's 3.03; in the start
    0.55 against 0.45; the fill's peak RSS 63.4 MiB against 64. In the cine 0.53 against 1.11: the cine saturates this
    emulator's processors (the app's `RenderThread` 6.2 s of 10), so a known cost is not seen whole there; on the
    emulator a cine difference under about 0.6 s is not resolved.
  * **The canvas is the browser's**: 1079 × 1914 in the web view, 1079 × 1916 in the browser.
  * **Painting**: cine asked 100 frames in each arm; the web view painted 100 (1 to 3 late), the browser 88 (51 late).
    The frame timeline saw the web view's frames (65–71 in the cine, every one late on this emulator) and none of the
    browser's page, whose frames are drawn by its GPU process. SurfaceFlinger's `--latency` on that layer, tried in run 3,
    gives its refresh period and no frame (a buffer-queue layer, `(BLAST)`): removed, and the browser's shown frames
    left to a fix row.
  * **The sampler**: 4.2–6.6 s of its children's processor a visit at 0.5 s and the process list every fourth tick.
    It is the same in every arm, outside every arm's figures, and given in each row (`sampler_s`).
* **Release beside debug** (`SITTING=debug`, same run): 4 of 4 exact and proved; the debug build's start 4.39 s against
  the release's 3.45 (+0.94, one round), its fill's peak RSS +36 MiB; the earlier run's debug build was 0.8–1.0 s by
  its first sample. One round on an emulator: *a direction, not a figure*.
* **Run 52188828695** (`86cb8ecf2`), the kit as it stands but the frame reader removed after it: **12 of 12 counted
  visits exact and proved on both sides**, the server's capture `wt-pacs/1` for every app link and `h3` alone for `wt`
  and the browser; 4 of 4 in the debug sitting. Its table ([`table.txt`](links-on-a-phone/dry-run-52188828695/table.txt)),
  one round, an emulator: what the kit reads, never a ranking.
  * Sensitivity: idle 3.14 s seen against 3.04 known (error 0.10), start 0.36 against 0.48 (0.12), the fill's peak RSS
    60 MiB against 64 (3.8); scroll 0.10 against 0.43 and cine 0.23 against 0.99, where this emulator's processors are
    saturated. *On the emulator* the parts it can resolve are start and idle at about 0.1 s and memory at about 4 MiB;
    scroll and cine resolve nothing under their errors. A phone's δ is its own run's.
  * Painting: cine asked 100 frames; the web view arms painted 100 (0 or 1 late), the browser 98 (56 late); the frame
    timeline saw 70–75 of each web view arm's frames shown (every one late on this emulator) and none of the browser's.
  * The debug build's start +1.06 s over the release's (one round; run 2's +0.94).
  * The sampler's children 4.4–6.6 s a visit.

**What the dry run leaves to the phone**: every figure; whether the S23's processors saturate in the cine as the
emulator's do (if they do, the cine's δ will say so); which source a phone's browser page is read from (theory says the
timeline, §What is read).

**Corrected 2026-12-28**: this paragraph said a reader of the browser's shown frames was owed, its options "Chrome's own
Perfetto producer for system tracing (its compositor's frame events in the same trace), the layer's buffer statistics in
`dumpsys SurfaceFlinger`, or the page's own `requestAnimationFrame` presentation times". None of the three was needed:
SurfaceFlinger's own frame tracer names each of that layer's presents (§What is read, run 52202897580 below).
* **Run 52194751341** (`6d56f8d28`, the kit as it stands; its artifact `route-a-phone-kit-2` is the kit to take, each
  build signed with a key made for it, so the APKs' sums differ from run to run): 12 of 12 exact and proved on both
  sides, 4 of 4 in the debug sitting. The sensitivity's errors moved from run 3's: start 0.18 s, idle 0.12 s, memory
  10 MiB. One round each, so the run-to-run spread is that size on the emulator; a phone's δ comes from its own rounds.
* **Run 52202897580** (`8445c3c0c`, the frame tracer added; its rows re-read with `frames.py` at the commit that adds
  this section): 12 of 12 exact and proved, 4 of 4 in the debug sitting; its table is the same re-read (shown is in the rows). Its
  rows: [`rows.jsonl`](links-on-a-phone/dry-run-52202897580/rows.jsonl) (re-read), `rows-as-run.jsonl` (the reader as
  pushed, which merged the two sources by a present within 1 ms: on this emulator the two sources' presents of one frame
  are 2 to 237 ms apart (median 20: the timeline's was the app's ready instant, corrected in §What is read), so it counted each web view frame twice, and was replaced), `frames-by-source.txt`.
  * **The browser's page is shown**: its `SurfaceView` layer, 154 and 181 frames a visit in the tracer against 1 in the
    timeline; scroll 37 and 41 frames shown, cine 85 and 88 of 100 asked (100 and 94 painted), all untimed.
  * The web view arms are read from the timeline as before: scroll 15–20, cine 66–72 of 100 asked, every one late on
    this emulator. On their app window the tracer counted 0 to 3 frames fewer than the timeline in every visit: the two
    sources agree on what they both see.
  * **Mutant**: the tracer's `SurfaceView` layers filtered out, the same traces re-read: the browser's scroll and cine
    shown 0 and 0 in both rounds ([`rows-browser-layer-out.jsonl`](links-on-a-phone/dry-run-52202897580/rows-browser-layer-out.jsonl)).
  * Fixtures: one round, an API 36 emulator (SwiftShader), the Chromium snapshot's browser; behaviour only, no figure
    is a phone's. The traces are in the run's artifact `route-a-phone-kit-2-dry-run`, not committed.
* **Run 52210837512** (`af9680cfd`, the reader as it stands, in the workflow): 12 of 12 and 4 of 4 exact. Browser
  scroll 39 and 38 shown, cine 88 and 91 of 100 asked (98 and 95 painted), all untimed; web view arms scroll 17–20,
  cine 67–73, from the timeline. Same fixtures as above. Rows: [`rows.jsonl`](links-on-a-phone/dry-run-52210837512/rows.jsonl),
  re-read from the artifact's traces with `frames.py` at the commit that adds this sentence; as run:
  [`rows-as-run.jsonl`](links-on-a-phone/dry-run-52210837512/rows-as-run.jsonl).
  * *Corrected 2026-12-28*: the web view arms' cine read "68–73" here, timed at the app's ready instant (§What is read).
    Timed at the display frame's end, three windows move by one frame (round 0 `burn` cine 68 → 67, round 1 `journal`
    cine 70 → 69, round 1 `wt` scroll 20 → 19); the browser's counts, the table and the misses are unchanged; no frame
    was dropped or without a display frame. On the app's window, of 1069 timeline frames, 1053 have a tracer present
    within 1 ms of their display frame's end, as many as the tracer saw in each visit; none within 1 ms of the app's ready
    instant, which is 1.9 to 237 ms earlier (medians 17.0–20.7)
    ([`sources-agree.txt`](links-on-a-phone/dry-run-52210837512/sources-agree.txt)). Measured, the same fixtures.
  * Run 52202897580's web view counts above were read on the app's ready instant; its traces were not re-read.
* **The fill's δ, recomputed** (*derived*, 2026-12-28, by the amended `read.py` from the committed rows): run 52188828695
  known 8.53 s a GiB, seen 7.85, δ 0.68; run 52194751341 known 5.38 (1.36 s over 0.253 GiB), seen 2.22, **δ 3.16, over the
  2.8 s a GiB of the decision's first row**: that run could not have told `port` from `journal` in the fill, and its
  section above did not say so.
* **Run 52206690095** (`fbf3f0ac0`, the kit with the browser's DevTools on its own socket; rows in
  [`dry-run-52206690095/`](links-on-a-phone/dry-run-52206690095/)): 12 of 12 exact and proved on both sides, 4 of 4 in the
  debug sitting. The only DevTools socket open with the browser started is `@wtpacs_kit_devtools_remote`; on it,
  `cdp.py` with the browser's package answers `org.chromium.chrome`, and with `com.android.chrome` refuses (exit 3)
  ([`devtools.txt`](links-on-a-phone/dry-run-52206690095/devtools.txt)). The app arms' DevTools answer as the app's
  package, so their calls pass the same check. Each app arm's renderer counted is its own (`:<the app's pid>_0`). The
  fill's δ 1.28 s a GiB (known 5.32, seen 4.04): under 2.8, so read as resolved; with the two runs above, one round
  each, δ moved 0.68 to 3.16 on this emulator, so a single round decides nothing there. A phone's δ is its own rounds'.
  Its first attempt, run 52203878176 (`954d33765`), stopped at the first browser cost visit: the package check ran
  before the just-launched browser listened; `cdp.py` now waits up to 30 s for an answer before it refuses.
* **Run 52317762382** (`6406546b0`, the kit at the joined app branch `claude/app-routes-joined-2`, its workflow
  `route-a-phone-kit-2-joined`, `route-a-phone-kit-2.yml` with only its trigger changed; rows in
  [`dry-run-52317762382/`](links-on-a-phone/dry-run-52317762382/)): 12 of 12 exact and proved, 4 of 4 in the debug
  sitting, none missed, no crash in the log; the browser's DevTools only on the kit's socket, its package answered and
  `com.android.chrome` refused (exit 3). **The phone runs this kit and no other**: `page-whole.apk` sha256
  `07a1e9937db0fd3201fbbb28697b31bf187317e2985616934a747785eed21083`, `page-whole-debug.apk`
  `af0e532c0d255df14d6ff99a27b8f29d6f618affd9f17e3005fa924d2de22c6e` (artifact `route-a-phone-kit-2` of that run;
  [`kit-sums.txt`](links-on-a-phone/dry-run-52317762382/kit-sums.txt)). Same fixtures as above: one round, an API 36
  emulator, WebView 162.0.8232.0 made the provider, the Chromium snapshot's browser; behaviour and order only, no figure
  is a phone's.
