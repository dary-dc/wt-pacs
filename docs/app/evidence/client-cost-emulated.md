# What the app costs the device, per family: memory and processor on one emulator

Question: does the page kept cost the device enough more than no web view to weigh in [`../README.md`](../README.md)
§Open 5? [`routes-compared.md`](routes-compared.md) §3: the phone's cost is not measured for any way. Protocol written
2026-12-24 by the row that runs it, from the brief its queue row was given by the session that judged the ways (which
wrote the predictions and runs nothing). **Behaviour and ratios only**: an emulator on a CI runner is not a phone, and no
number here is a phone's.

## The decision

*Scope, 2026-12-26*: the page-kept arm held no QUIC client on the device (§The arms), so the outcomes below compare the page
in a web view with Compose, not route A with Compose; the verdict says the same.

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
  own Android System WebView, its frames over the message port (`LINK=messages`~~: no socket in the phone), the app's
  QUIC to `series-server --raw-quic`~~). *Corrected 2026-12-26* (*read* at `63d2333c8`): **the app holds no QUIC
  client.** `Carrier.kt` opens an OkHttp WebSocket to `ws://10.0.2.2:47100/` (l. 50, 131), a `loopback-relay` on the
  runner (`lab/app-client-cost/run.sh` l. 34–36 at `4faf52b55`), which holds the QUIC to `series-server --raw-quic`;
  the app posts each frame to the page over the message port. So the QUIC client's receive, decrypt and memory fell on
  the runner, outside K's counted processes, while C paid its own in its process. K is the page plus a Kotlin
  WebSocket, **not the page kept over our transport inside an app** (route A).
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
| K, the page kept ÷ C | **1.98 ×** (1.78–2.12) | **1.56 ×** (1.55–1.68) | **1.73 ×** (1.65–3.56) |
| B, Chrome ÷ C | 2.08 × (1.93–2.11) | 1.62 × (1.60–1.63) | 1.75 × (1.47–3.42) |
| B ÷ K | 1.05 × (0.94–1.18) | 1.04 × (0.97–1.05) | 1.01 × (0.89–1.04) |

Where it goes (*measured*, the median share of the peak's sum): K, the web view's renderer 78 %, the app's own process
18 %, the provider's `webview_apk` and `webview_service` 4 %; B, the renderer 74 %, Chrome's own process 18 %, its GPU
process 7 %, its zygote 1 %. C is its one process, whose PSS barely falls after the visit (peak and after within 3 %),
where K's and B's fall by a fifth once the fill ends.

C's processor time is two-valued: about 230 ticks in rounds 1 and 5, 425 to 461 in the other five, with no change in its
memory or its result; not explained here. K's lies within 748–786 ticks in every round, B's 676–801. Every ratio's worst
round still clears the predictions' bars.

**Verdict** (*scope corrected 2026-12-26*: K ran no QUIC client on the device, §The arms; every ratio below is the page with
a Kotlin WebSocket ÷ Compose with its QUIC, **not route A's cost**. Route A adds the QUIC client's work to K's processes,
so its ratio would be at or above these, *theory*, not measured). P1 holds: the page kept's memory is 1.98 × Compose's at peak and 1.56 × after, every round above 1.5 × at
peak and above 1.2 × after, the renderer most of it. P2 holds: 1.73 ×, every round at least 1.65 ×. P3 holds narrowly:
Chrome costs what the page kept costs, 1.01 to 1.05 ×, one round's processor at 0.89 ×; the web view saves the device
nothing over the browser. **Scope**: one emulator image, software paint on the runner's processor, one 56-frame series,
cold visits; behaviour and ratios, no phone's number. By §The decision, memory and processor stay in the family choice,
and the same three arms on a phone go to the owner's list.

Nothing here is a defect to fix: the cost is the family's, and it is the choice §Open 5 puts to the owner.

**Recomputed 2026-12-25, other apps' processes out** (*derived* from the rows above; the review of the phone's
commands, its B2). K's samples took every process named `com.google.android.webview…`, and every app's web view bears
that name: two of them (pids 3976 and 4085, the provider's `webview_service` and `webview_apk`) were alive before the
shell started in all 7 rounds, 3.5–4.1 % of every K peak. `costs.py` now leaves out a pid alive before the launch (a
visit's `before.jsonl`, sampled after the force-stops); these rows predate that sample, so each K visit's first sample
stands in for it (it holds those two pids and none of the shell's in all 7 rounds; C's and B's samples name their own
package only and do not move). The ratios that move:

| | PSS at peak | PSS after the visit | processor time |
| --- | --- | --- | --- |
| K ÷ C, recomputed | **1.90 ×** (1.71–2.05) | **1.49 ×** (1.47–1.61) | 1.73 × (1.65–3.56), unchanged |
| B ÷ K, recomputed | 1.10 × (0.97–1.22) | | |

P1 still holds on the recomputed rows (every round above 1.5 × at peak, above 1.2 × after); P3's "Chrome costs what the
page kept costs" holds at 1.10 × at peak. No kill in either reading. §On a phone's bounds are built from these.

Raw rows: [`client-cost-emulated/run-51510052099-4faf52b55/`](client-cost-emulated/run-51510052099-4faf52b55/)
(`rows.jsonl`, `verdict.json`, `compose-verdict.jsonl`, the devices, each visit's samples and result); screenshots and
logs stay in the run's artifact.

## On a phone: the decision table and the commands (pre-registered 2026-12-24, before any phone run)

*Written by the row that builds the phone's commands, which runs nothing on a phone, from the native phone plan's A3
and its review's B2; the table corrected 2026-12-25 by its fix, before any phone run.* The arms, the visit, what is
read and the order above, **as written**, with a phone in place of the emulator; times are this phone's. **This section
reads on the emulator's results above, which are not yet reviewed**: its bounds lean on their recomputed peak ratio
(1.90 ×, worst round 2.05), and move with it if their review moves it.

**The fixtures.** `dbts_a1` as above, 7 rounds, so the phone's ratios stand beside the emulator's; and **`dbts_b_max`**,
the largest demo series by decoded samples (53 × 3328 × 4096, 1.44 GB at two bytes a sample, *derived*), 3 rounds, so
a study's peak is tried. *Limit:* one view of one study, not a study's views opened in turn.

**The decision on the phone** is the native phone plan's A3 table, its bound kept: **above 2.5 ×** is "far above the
emulator's" (`docs/app/decision.md` §4 on `claude/native-transport-decision` at `15ffc0496`), 0.45 above the recomputed worst round
(2.05), so outside the emulator's spread (*derived*). The draft of 12-24 put it at 1.5 × the median, P1's margin for
"heavy"; that margin judges an arm against Compose, not a phone against an emulator, so the plan's bound stands. One
outcome per result, on `dbts_a1`, the page kept ÷ Compose PSS at peak, median of the counted rounds:

| on the phone | leads to |
| --- | --- |
| **a kill** of the page kept, on either series, in any visit (rule below) | **refutes**: §4's refutation holds on Android; the page-keeping route is weighed against a native paint there (counted, never void) |
| no kill, above **2.5 ×** | **refutes** "as the emulator": the phone's ratio is far above it |
| no kill, **2.05 ×** or under | the emulator's figure stands for this phone; the route stands on memory |
| no kill, between | the phone's number replaces the emulator's in §4; nothing else moves |

Processor, PSS after the visit and Chrome ÷ the page kept are reported beside it with **no bound**: no page acts on them
yet. The page kept's own PSS against the phone's memory is reported too, deciding nothing.

`dbts_b_max` decides through a kill only. *Amended 2026-12-24, after the emulator's dry run and before any phone run:*
on it the arms do not do the same work. The page holds at most 256 MiB of decoded frames (`client/view/controller.js`
`VIEW_MEMORY`), 9 of `dbts_b_max`'s 53 at 27.3 MB a frame (*derived*), and its check ends its fill there; Compose holds
all 53 (PSS 1.55 GB at peak on the emulator against the page kept's 0.70 GB, *measured*, one round). So its ratios are
reported as each arm's own work, never as a cost compared; the page's visit is exact when every frame of its window
matched and its status gives the fill's end (`costs.py` `exact_page`). A kill of Compose or of
Chrome is reported; Chrome killed where the page kept was not says the browser holds less than the app.

**What is the arm's** (`costs.py` `arms_own`, *corrected 2026-12-25*): a process whose name starts with the arm's
prefixes, less every pid already alive in the visit's `before.jsonl`, one sample taken after the force-stops and before
the launch; a phone in use keeps other apps' web view processes under the same name. *Limit* (*theory*, not seen on the
emulator): another app's web view process started during the visit (a renderer woken by a notification or a widget) is
not in `before.jsonl` and is counted as the arm's. **The kill rule** (`costs.py`
`kills`): from the launch to the arm's stop, lmkd's `killinfo` naming a sampled pid of the arm, the system's `am_kill`
of the arm's pid, or of its own package (its main process's name: the web view's processes by pid only), for any reason but a spare renderer let go (`isolated not
needed`) or the run's own stop (`stop …`), or the shell's own note that its renderer went. A killed visit is **counted as the refuting outcome**, never
voided, and stays out of the ratios. *Void*, reported and not counted: a visit not exact by digest (as above, a miss).

**Predictions** (*theory*, this row's, before any phone run): P4, no kill of any arm on `dbts_a1`; on `dbts_b_max`
not predicted (whether the page holds every decoded frame at once is not checked here). P5, the page kept ÷ Compose
on `dbts_a1` at or below the emulator's recomputed median (1.90 ×) on memory (the phone paints on its GPU, the emulator in software in the
renderer) and on processor; refuted if above the emulator's worst round.

**What the phone changes**, each said:

1. **The page kept is the kit's** `kept-dbts_a1.apk` and `kept-dbts_b_max.apk` (`KEPT_APK=`), built in CI by the steps
   `run.sh` runs at `63d2333c8`; Compose's is the kit's `compose.apk`, built at `91cd4ac4e` for **arm64-v8a** (and
   x86_64, for the dry run) by its own `decoders.sh` with its four x86_64 target names replaced; SHA-256 in the kit.
2. **No `adb root`**: a phone's build refuses it; every read here is the shell user's (`dumpsys meminfo`, `/proc/<pid>/stat`,
   `run-as` of the two debuggable apps), which the emulator's dry run checks unrooted.
3. **Where the frames go.** The page kept's frames come through the relay over `adb reverse` (USB), as on the emulator;
   Chrome's and Compose's QUIC cannot cross `adb reverse` (TCP only), so they reach the laptop on the Wi-Fi at `ADDR`,
   the address both servers' certificates name, where the emulator used `10.0.2.2`. The network's work falls in the
   same processes as on the emulator (*theory*); the visit's wall time differs between arms and is not compared.
   *Corrected 2026-12-26*: so the arms ran on **two networks**, USB for K and Wi-Fi for the others, and K's QUIC client
   on the laptop, as on the emulator's runner (§The arms). The phone's ratios (1.21 × at peak, 1.82 × processor, the
   ledger's sitting A) are therefore not route A's cost either. *Since 2026-12-27* a kit with our QUIC in the app's own
   process, every arm on one Wi-Fi, has run on the S23: route A 1.33 × Compose at peak and 1.83 × its processor
   ([`../README.md`](../README.md) §Results, A's cost on an Android phone; it read "is queued to replace them").
4. **Chrome is cleared every visit** (`pm clear`, as written): `CHROME=` names the package, and on a phone whose Chrome
   holds anything to keep it is a channel installed for the sitting (`com.chrome.beta`), its version recorded beside
   the WebView's; a version apart from the WebView's is said with B ÷ K.
5. The run sets `hide_error_dialogs` and Chrome's debug app, and clears both at its end.

```bash
# the laptop, this branch at the cell's commit, the kit downloaded and checked (viewer-in-app-shell.md §On a phone)
git worktree add ../kept 63d2333c882059522e7ead0a3fce6481aa0ff9ab
(cd ../kept && cargo build --release -p series-server && (cd lab && cargo build --release -p loopback-relay) \
  && bash client/transport/ts/build.sh --product)
git worktree add ../compose 91cd4ac4ea234e13096a524af6762fb366209ed3
(cd ../compose && cargo build --release -p series-server)
export ADDR=<the laptop on the phone's Wi-Fi> CHROME=com.chrome.beta   # UDP 4434 and 4435 open to the phone
for s in dbts_a1:7 dbts_b_max:3; do
  KEPT_APK=kit/kept-${s%:*}.apk ROUNDS=${s#*:} OUT=phone/cost-${s%:*} \
    lab/app-client-cost/run.sh ../kept ../compose kit/${s%:*}.sbnd kit/${s%:*}.metadata.json kit/compose.apk
  (cd ../compose && node lab/compose-app/verdict.mjs "$OLDPWD/phone/cost-${s%:*}/compose" android) > phone/cost-${s%:*}/compose-verdict.jsonl
  python3 -I lab/app-client-cost/costs.py phone/cost-${s%:*} > phone/cost-${s%:*}/rows.jsonl 2> phone/cost-${s%:*}/verdict.json
done
```

About 70–90 minutes (*theory*: 21 visits of about 2 minutes, 9 of about 4). The emulator's dry run: below.

### Dry run on the emulator

*Measured, behaviour only, no time a phone's*: run 51681425642 at `50d3fc189`, one round of each series on the
emulator of §The arms, the kit's APKs, unrooted; rows in [`client-cost-emulated/dry-run-51681425642-50d3fc189/`](client-cost-emulated/dry-run-51681425642-50d3fc189/)
(the kit's sums there too). Every arm's visit ran and read: on `dbts_a1` 3 of 3 exact, the page kept ÷ Compose
1.96 × at peak, 1.66 × after, 1.52 × processor (one round, inside §Results' ranges but for processor's 1.52, below
its 1.65); on `dbts_b_max` 3 of 3 exact by the window rule, the page kept 9 of 53 frames, Compose 53, the page kept
÷ Compose 0.46 × at peak. No kill: the events logs held `am_kill` of Chrome's spare renderers (`isolated not
needed`) and one of Chrome by the run's own stop, neither counted, which the kill rule's two exclusions come from.
The run before it (51674105573) stopped `costs.py` on a Compose result whose `native` is a list, fixed.

*Rerun 2026-12-25* (run 51691446433 at `78eec708a`, the same emulator image, kit rebuilt, one round each, with each
visit's `before.jsonl` and the corrected `costs.py`; rows in
[`client-cost-emulated/dry-run-51691446433-78eec708a/`](client-cost-emulated/dry-run-51691446433-78eec708a/)): 6 of 6
exact, no kill. The page kept's processes are now its own and one renderer only (`net.wtpacs.viewershell` and its
`sandboxed_process0`; the provider's `webview_service` and `webview_apk` and the earlier renderer, alive before the
launch, out). On `dbts_a1` the page kept ÷ Compose 2.03 × at peak, 1.53 × after, 2.39 × processor; on `dbts_b_max`
0.45 × at peak. One round each, behaviour: no ratio here is counted.

## For the owner, in plain words

*Corrected 2026-12-26:* the app that kept our page here did not run our network code: a helper on the test computer
did that and passed the pictures in. So what follows is the cost of the page alone against a Compose app that did its
own networking, not the cost of the app we would build, which would cost somewhat more (*theory*). *Since 2026-12-27*: that app, our
network code inside it, ran on one S23: about a third more memory than the Compose trial and almost twice its
processor, about what Chrome costs ([`../README.md`](../README.md) §Results).

On one emulator, keeping our web page inside an app made the app use about twice the memory of the Compose app with no
web page while the study opened, and about one and a half times once it settled, and about 1.7 times the processor
work. Nearly all of it is the web page's own engine, and it is the same as opening the viewer in Chrome: the app with
a web page costs the phone what the browser costs. Every frame was exact in every visit. This is an emulator, not a
phone, so it shows the size of the gap, not what a phone would feel; whether that gap matters on a real phone is the
check now on your list.
