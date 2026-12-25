# LINK-TOTAL-COST-REVIEW: findings (blind, 2026-12-25)

Reviewed `claude/link-total-cost` at `a2eec047e` (PR 908) against its brief, its plan and §Reviews of
`docs/queue-measure-2026-12-22.md`. Not merged (the row's table line).

## Checked, holds

* **Protocol first.** `4ec2a20e3` (16:59) and `39b9a39d6` (18:19) are ancestors of both counted runs' commits; run
  51829363867 started 18:29:11 at `46a70137a`, run 51834925817 at 19:15:11 at `3ab256512` (`gh api actions/runs`).
  Between `46a70137a` and the tip the page lost only its "Not run" Results placeholder: no protocol line changed.
* **Recomputed.** An own script (not `read.py`) over every committed `visits.tar.gz` (40 + 40 Android visits, 20 iOS):
  each visit's processor seconds a GiB in the fills' window matches `rows.jsonl` within 0.01, and the medians and
  per-round ratios match the page's tables (Android run B: `ws` 1.019, `port` 1.221, `shared` 1.431 decode off;
  1.00, 1.11, 1.17 on; run A and iOS likewise). The "price" lines (2.3 s, +93 MiB; 4.6 s, +89 MiB) recompute.
* **No process left out.** Android: every sample carries the app, the web view's renderer(s), `webview_service` and
  the relay; WebView's network service and GPU run in the app's process, so they are in its ticks; no pid vanishes
  inside a window. iOS: each visit has exactly one `Shell`, WebContent, Networking and GPU process, and the relay.
  Not counted on either, for every arm alike: the system's own processes (system_server, the kernel's share outside
  the arm's threads). The server is shown and not summed, as the page says.
* **Kit and `10.0.2.2` (sitting A, A3).** The kit's APK still compiles `Carrier.RELAY = "ws://10.0.2.2:47100/"`, but only as
  the fallback of `intent.getStringExtra("relay")` (`MainActivity.kt:136`); `android.sh` (the kit's command, the same
  in CI and on the phone) always passes `--es relay ws://127.0.0.1:47100/`. CI's Android job ran the kit's own APK
  with that command: OkHttp's reader thread in the samples is named `0.0.1:47100/...` in every port and shared visit
  (`0.2.2:47100/...` had it dialed the default). Had the extra been missing, nothing listens on the runner's
  loopback for the emulator's 10.0.2.2, so every `port` and `shared` visit would have ended a miss by name; see m3.
* **Ring fix** (`3ab256512`): the skipped tail now stays owed until the page credits the write after it
  (`n + skip`), in `Carrier.kt`, `app-session.ts` and the fake app alike; correct by reading, and run B's 5 of 5
  exact decode-on visits agree. **Workflow**: push to its branch only, `contents: read`, every action pinned, no secret.
* **Code tests.** `read_test.py` 8 of 8 pass; mutants killed: the server counted, the UI thread dropped, the
  renderer's main thread dropped. Line doc 6 526 bytes on a scratch merge into `claude/app-docs-gather` (clean).

## Blocker

**B1. The "app's UI thread" numbers are both main threads summed.** `read.py` `main_ticks` adds the app's UI thread
and every `CrRendererMain`; the page's P3, Verdict, Defects and plain words, and LINK-CARRIER-OFF-MAIN's brief, quote
that sum as the UI thread's: "`port` puts 2.32–2.58 s a GiB on the app's UI thread at decode off against `wt`'s
0.46–0.49 (5 ×)". Read apart from the same samples (decode off, median of 5, the two runs): the app's UI thread
`port` 1.93–2.18 s a GiB, `shared` 2.48–2.63, `wt` and `ws` 0.06–0.07; the renderer's main thread 0.37–0.45 in every
arm. P3 still holds (`port` about 30 × `wt`, not 5 ×; `wt`'s 0.06–0.07 is just over the 0.05 predicted), and the
derived share becomes about a seventh to a sixth of the UI thread (1.93 × 0.073, 2.18 × 0.077), not a sixth to a
fifth. It blocks because LINK-CARRIER-OFF-MAIN decides on "the main threads a GiB": with the sum, the renderer's
unchanged 0.4 hides part of whatever moving the carrier off the UI thread gains.

## Minors

* **M1. A window can start before the app is first sampled.** Run A, `1-shared-d0` (each run's first visit): the
  samples come about 9 s apart, the app first appears 18 s after `startedAt`, so `spent` counts its start-up from zero
  inside the window: ratio 1.54 against 1.14–1.17 in the other rounds. The medians move by at most 0.01 here, but the
  phone's kit runs `ROUNDS=2`, where one such visit moves a median of two. In the fix row.
* **m2.** `read_test.py` does not catch the window's end taken at the last sample instead of the first after the
  last frame (`later[-1]` survives): its fixture has one sample after `endedAt`. In the fix row.
* **m3.** The CI job stays green when every visit is a miss (`read.py ... || true`; misses only in `verdict.json`).
  The kit's dry run would have shown a `10.0.2.2` relay as 20 misses by name, not as a red job. Wording only, no row.
* **m4.** Not run here: the gate's WASM client (no `client/transport/wasm/pkg`, no wasm-pack in this container), the
  type-check and the contract (no node_modules). The comment budget passes; CI's gate did not run (no PR into the
  release). Gate log: `gate.log` here (stops at the prerequisites).

## Fix rows appended

LINK-TOTAL-COST-FIX and LINK-TOTAL-COST-FIX-REVIEW (B1, M1, m2), and a line under LINK-CARRIER-OFF-MAIN's brief: its
decision reads the app's UI thread alone.
