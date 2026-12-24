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
  QUIC to `series-server --raw-quic`.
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
  process at its last sample, summed over the visit's processes; a process gone before a sample counts to its last one.
* **Exact**: the arm's own result per visit; a visit not exact is a miss, reported, and not counted.

Every row in `client-cost-emulated/rows.jsonl`; the process list of each visit in its row.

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

## Results

None yet: the counted run is the next push.
