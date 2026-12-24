# What the app costs the device, per family: memory and processor on one emulator

Question: does the page kept cost the device enough more than no web view to weigh in [`../README.md`](../README.md)
§Open 5? [`routes-compared.md`](routes-compared.md) §3: the phone's cost is not measured for any way. Protocol written
2026-12-24 by the row that runs it, from the brief its queue row was given by the session that judged the ways (which
wrote the predictions and runs nothing). **Behaviour and ratios only**: an emulator on a CI runner is not a phone, and no
number here is a phone's.

## The decision

| Outcome | Leads to |
| --- | --- |
| The page kept within 1.2 × Compose's on **both** memory and processor | memory and processor drop out of the family choice (§Open 5 is decided on the other rows of `routes-compared.md`) |
| The page kept at least 1.5 × on memory or 1.3 × on processor (the predictions hold) | the phone's own check goes to the owner's list: the same three arms timed and read on a phone |
| Between the two | stated as measured; the phone's check is owed before either family is chosen on cost |

**Predictions** (*theory*, by the session that judged the ways, 2026-12-24, not by this row):

* P1, memory: the page kept's PSS at least 1.5 × Compose's, at peak and after the visit, the web view's renderer most of
  it. Refuted if within 1.2 ×.
* P2, processor: the page kept's processor time at least 1.3 × Compose's over the visit (WebAssembly decoders against
  native ones, [`../../native/README.md`](../../native/README.md) M2). Refuted if within 1.2 ×.
* P3, the browser (this row's, *theory*): the shipped viewer in Chrome at least the page kept's on both, since Chrome runs
  a GPU process and a renderer where the web view runs its compositor inside the app. Refuted if below 0.9 × on either.

## The arms

One Android emulator (`system-images;android-36;google_apis;x86_64`, Pixel 6, 4 GB, `swiftshader_indirect`) on one
GitHub `ubuntu-24.04` runner, the series' servers on the runner, reached at `10.0.2.2`:

* **K, the page kept**: `lab/viewer-shell` at `claude/app-trial-no-socket` `63d2333c8`, the product's page in the image's
  own Android System WebView, its frames over the message port (`LINK=messages`: no socket in the phone), the app's
  WebSocket (`Carrier.kt`, OkHttp) over `adb reverse` to `loopback-relay` on the runner, which holds the QUIC to
  `series-server --raw-quic` (`lab/viewer-shell/serve.sh`). *Corrected 2026-12-24*: this said "the app's QUIC"; K's
  counted processes pay neither QUIC nor TLS, which C's pays, so K's processor time is short of a native part's by that.
* **C, no web view**: `lab/compose-app` at `claude/app-trial-compose` `91cd4ac4e`, Compose with the Rust core by UniFFI
  and native decoders, to its own `series-server --raw-quic`.
* **B, the shipped viewer in Chrome**: the same page tree as K (that commit's `client/`), served by `server/dev-server.py`
  over `adb reverse` (a `localhost` origin, so a secure context), its frames by WebTransport (`client=ts`) to a third
  `series-server` with the certificate's hash; the image's own Chrome.

The three servers run through the whole job, so each visit's runner load is the same.

## The visit

`dbts_a1` (`scripts/demo-series.sh demo dbts_a1`, 56 frames), a cold start each visit (`am force-stop`, `pm clear`):

* K and B: `client/viewer/index.html?check=1&deadline=300`, the page's own check: every frame arrived and matched its
  digest, the frame drawn; read from `check.json` (K) or `globalThis.__viewerResult` by DevTools (B). The page is kept
  15 s after its check (K's own `LINGER`) and read once more.
* C: its `plain` visit (`docs/native/evidence/compose-app.md` §The visit): the first frame, the fill with every digest
  matched, a jump and 10 scroll steps; each kept paint compared by its `verdict.mjs`. Then 15 s held, as K and B.

C's visit paints 11 frames more than K's and B's from frames already decoded: it can only raise C's cost, so it works
against P1 and P2, not for them.

## What is read

A sampler on the runner, every 2 s from the launch to 15 s after the visit's end:

* **Memory**: `dumpsys meminfo -c`, the total PSS (KB) of every process the arm runs: the app's process and every
  process whose name starts with the web view provider's package (K), `com.android.chrome` and its sandboxed and
  privileged processes (B), the app's process (C). Peak: the largest sum sampled; after: the last sample.
* **Processor**: `/proc/<pid>/stat` utime + stime (clock ticks, `getconf CLK_TCK` on the device recorded) of each such
  process at its last sample, less what it had in a sample taken before the launch (`before.jsonl`; a process absent
  from it counts from zero), summed over the visit's processes; a process gone before a sample counts to its last one.
  *Corrected 2026-12-24*: the counted run took no sample before the launch and subtracted the first sample's ticks, so
  a launch that sample caught lost its start; its ratios are re-derived in §Results.
* **Exact**: the arm's own result per visit; a visit not exact is a miss, reported, and not counted.

Every row in `client-cost-emulated/run-<run>-<commit>/rows.jsonl`; the process list of each visit in its row.

## Order and counting

7 rounds; in each, the three arms in an order drawn by `random.Random(20261224 + round).shuffle`. The verdict is the
median over the counted visits of each ratio K ÷ C and B ÷ C (memory at peak, after, and processor), with the range of
the per-round ratios. A ratio is quoted only between arms on this runner in this job.

## Fixtures and limits

* swiftshader paints on the runner's processor, so a GPU's share of a phone's cost is absent and the paint's share of
  processor is larger than on a phone: the ratios are of this emulator, not of a phone.
* The emulator is x86_64: C's native decoders are x86_64 builds, K's and B's WebAssembly the same file as everywhere.
* PSS counts a shared page in proportion: the web view's shared libraries count partly to the app; the system's own
  processes (`surfaceflinger`, `system_server`) are not counted for any arm.
* The sampler's `dumpsys` runs on the emulator for every arm alike.
* One series of 56 frames; a larger series could move the ratios either way.

## Pilots (one round each, not counted)

Protocol at `e1ca95c94`. Three pilots of one round on the job as written, to make it run, none counted:

* run 51501356995 (`b5a68623e`): stopped before any visit, the web view provider's name misread.
* run 51503944924 (`cb625e6de`): K and C exact; B refused, `the downloader failed to start: Opening handshake
  failed.`: the server admits only a page on its own host, and B's page is on `localhost`. Fixed by naming that origin
  with the server's own `--allow-origin` (`e9809c40c`).
* run 51506861310 (`e9809c40c`): all three exact, 56 of 56 frames each. K's processes as counted: the app, the
  provider's renderer, and its `webview_apk` and `webview_service` processes, which the app's web view starts; B's:
  Chrome, its privileged (GPU) process, two renderers and its zygote; C's: the app alone.

## Results (run 51510052099 at `4faf52b55`, 2026-12-24, *measured*)

Fixtures: the emulator as §The arms (`sdk_gphone64_x86_64` Android 16, API 36, emulator 37.3.10.0, 4 014 284 kB of
memory), its Chrome and its Android System WebView both 133.0.6943.137, on one `ubuntu-24.04` runner of 4 processors;
`dbts_a1`, 56 frames; 7 rounds, orders as drawn. **21 of 21 visits exact**: K and B 56 of 56 frames matched by digest,
C's `verdict.mjs` passing first, fill, jump and scroll with every kept paint equal (worst |Δ| 0). No miss. Samples every
2.0 s (median; the longest gap 3.8 s), 12 or 13 a visit.

Each arm over Compose's, per round, the median and the range of 7 rounds (ratios on this runner only):

| | PSS at peak | PSS after the visit | processor time |
| --- | --- | --- | --- |
| K, the page kept ÷ C | **1.98 ×** (1.78–2.12) | **1.56 ×** (1.55–1.68) | **1.71 ×** (1.65–1.80) |
| B, Chrome ÷ C | 2.08 × (1.93–2.11) | 1.62 × (1.60–1.63) | 1.73 × (1.68–1.75) |
| B ÷ K | 1.05 × (0.94–1.18) | 1.04 × (0.97–1.05) | 1.01 × (0.96–1.04) |

*Corrected 2026-12-24* (processor column, re-derived from the committed samples, no rerun; `verdict-rederived.json`
beside the run's own `verdict.json`): the run's `costs.py` subtracted every process's ticks in the visit's first
sample, and in rounds 1 and 5 that sample already held the cold-started Compose app (207 and 219 ticks), in round 2
Chrome (99). Those launches were dropped. Counting the arm's own package from zero (`run.sh` force-stops it before
every launch) and the web view provider's two processes, which outlive the visits, from the first sample as before,
the column was K ÷ C 1.73 × (1.65–3.56), B ÷ C 1.75 × (1.47–3.42), B ÷ K 1.01 × (0.89–1.04).

Where it goes (*measured*, the median share of the peak's sum): K, the web view's renderer 78 %, the app's own process
18 %, the provider's `webview_apk` and `webview_service` 4 %; B, the renderer 74 %, Chrome's own process 18 %, its GPU
process 7 %, its zygote 1 %. C is its one process, whose PSS barely falls after the visit (peak and after within 3 %),
where K's and B's fall by a fifth once the fill ends.

C's processor time lies within 425–461 ticks in every round, K's 748–786, B's 744–801. *Corrected 2026-12-24*: this
said C's was two-valued (about 230 ticks in rounds 1 and 5), not explained; it was the dropped launch above. Every ratio's worst
round still clears the predictions' bars.

**Verdict.** P1 holds: the page kept's memory is 1.98 × Compose's at peak and 1.56 × after, every round above 1.5 × at
peak and above 1.2 × after, the renderer most of it. P2 holds: 1.71 ×, every round at least 1.65 ×. P3 holds narrowly:
Chrome costs what the page kept costs, 1.01 to 1.05 ×, one round's processor at 0.96 ×; the web view saves the device
nothing over the browser. **Scope**: one emulator image, software paint on the runner's processor, one 56-frame series,
cold visits; behaviour and ratios, no phone's number. By §The decision, memory and processor stay in the family choice,
and the same three arms on a phone go to the owner's list.

The cost is the family's, and it is the choice §Open 5 puts to the owner. Two defects of the comparison, not of the
families, were fixed after the run (2026-12-24): the counting above, and the Compose trial's store, which held the whole
series where the page holds 256 MiB (`VIEW_MEMORY`); `dbts_a1` decoded is 217.7 MiB, under both, so this run is not
moved by it, but a larger series would have compared two budgets.

Raw rows: [`client-cost-emulated/run-51510052099-4faf52b55/`](client-cost-emulated/run-51510052099-4faf52b55/)
(`rows.jsonl`, `verdict.json`, `compose-verdict.jsonl`, the devices, each visit's samples and result); screenshots and
logs stay in the run's artifact.

## For the owner, in plain words

On one emulator, keeping our web page inside an app made the app use about twice the memory of the Compose app with no
web page while the study opened, and about one and a half times once it settled, and about 1.7 times the processor
work. Nearly all of it is the web page's own engine, and it is the same as opening the viewer in Chrome: the app with
a web page costs the phone what the browser costs. Every frame was exact in every visit. This is an emulator, not a
phone, so it shows the size of the gap, not what a phone would feel; whether that gap matters on a real phone is the
check now on your list.
