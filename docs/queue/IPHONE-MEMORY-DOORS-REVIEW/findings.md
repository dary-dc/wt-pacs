# IPHONE-MEMORY-DOORS-REVIEW: findings

*Blind review, 2026-12-26, of `claude/iphone-memory-doors` at `5e21bf46f` (PR 954, into `claude/app-docs-gather`), the page
`docs/app/evidence/iphone-memory-doors.md`, against the row's brief and §Reviews of `docs/queue-measure-2026-12-22.md`. The
reviewer wrote none of the work.*

## What was checked, and holds

* **Page before the counted run.** The decision, predictions and protocol at `12d9d110f` (21:17:25 UTC), pushed with
  `4e17596db` (run 51849326285 created 21:17:31, a setup run); the first counted run, 51865418978, at `76922e98e`
  (23:38:29). The protocol section did not change between `12d9d110f` and `76922e98e` (`git diff`: only the doors section
  was filled in). But see B1.
* **Rows are the artifacts'.** `rows.jsonl` of both counted runs is byte-identical to the workflow artifacts
  `memory-doors-26` of runs 51865418978 and 51880252198 (`cmp`).
* **Every number recomputed from the rows.** Medians of the strings table (0.25 / 0.63 / 2.19 / 2.31 / 5.50 / 1.62 on
  26.2; 0.12 / 1.00 / 2.44 / 2.31 / 5.31 / 1.13 on 26.5), `encodeInto`'s 1 556 480 bytes, the held-main-thread rows
  (ping 499–501 ms before the hold's end; file read 27–42 ms after; `fetch` 5–33 ms after; channel 267–436 ms before) and
  the repeat's 8 of 10 (round 1, −332 and −44 ms): all as the page says; 18 of 20 and 0 of 20 hold. Ratios 2.5–8× and
  9–20× recompute (0.63/0.25 to 1.00/0.12; 2.19/0.25 to 2.44/0.12).
* **Mutants.** In both runs: `native` makes every app-filled read "neither at 1000" (JavaScriptCore, file main and
  worker, scheme `fetch`) and leaves the page-made channel exact; `page` makes `loop16` "neither at 0" and the channel
  "neither at 1000". Not rerun by this review (no simulator here); read from the artifacts.
* **Sources.** Re-fetched at `WebKit-7626.1.17.10.8` and matched at the lines cited: `WKUserContentController.h:152` and
  `.mm:258-271`, `SharedMemoryJSBuffer.cpp:49`, `WKWebView.mm:1281`, `UIDelegate.mm:917-921` (under `#if PLATFORM(IOS)`),
  `FileReaderLoader.cpp:124,129`, `LibWebRTCNetwork.cpp:134-136`, `LibWebRTCDataChannelHandler.cpp:228-236`,
  `RTCDataChannel.cpp:61-64,367-368`, `RTCDataChannel.idl:32`, `WKWebsiteDataStore.mm:605-611`,
  `ExecutableAllocator.cpp:136`.
* **The workflow** is on the row's branch only, `contents: read`, no secret, actions pinned by commit.
* **Line doc and budget** on `claude/app-docs-gather` (`aa62b4f8d`) with the branch merged in a scratch tree: merges
  clean; every line doc under 12 288 bytes; `scripts/comment_budget.sh` ok. The full gate was not run by this review.
* **Simpler form.** The app, page and worker are lean for what they probe; nothing to remove.

## Blockers

* **B1. The verdict's one door was never pre-registered.** The data-channel arm (`rtc-send`, `doors-worker.js`) entered at
  `861414b91`, after the protocol; neither §Predictions nor §Protocol names it, before or after the counted runs (step 5
  lists `ping`, the file read and `fetch` only), and the `page` mutant is described as `loop16` alone though it also
  spoils the channel's byte 1000. The verdict ("by the decision's first row it is an arm beside the scheme and the local
  socket") rests on that arm. Fix: write its prediction and what refutes it, and its protocol line (with the mutant),
  dated as an amendment, push, then one counted run of the `macos-26` job; report it beside the two runs read so far.
* **B2. iOS 27's misses are put on the runner; the rows point at the app or the harness.** The page: "three stopped
  answering … and left neither log nor artifact (51849326285, 51856917321, 51880252198)" and "the iOS 27 jobs' stops are
  the runner's"; "owed to a rerun … when the `xcode-27` runner runs it (the app and job are ready)". But run 51856917321's
  `xcode-27` job left an artifact (`memory-doors-27`, not committed): Xcode 27.3, a `timeout` row for iOS 27.0, the app
  launched and wrote nothing. So in 3 of 5 jobs the runner booted the simulator and launched the app, and the app wrote
  **no row at all**, not even the JavaScriptCore row that needs no web view; in 51865418978, `simctl launch` itself did
  not return in its 300 s ("Alarm clock", `iOS-27-0--log.txt`). Nothing shows the runner at fault rather than the app's
  start under iOS 27's SDK or the harness. Fix: commit that artifact; correct the account in place; find where the app
  stops on iOS 27 (simplest first: a row written first thing at launch, before the scene and the web view, and the
  launch's own stdout), or say the cause is unknown and owe it, and the named buffer's P1 with it.

## Majors

* **M1. iOS 26.5's page has `webkit.buffers`.** Every 26.5 page row has `"buffers":"object"` (26.2: `"undefined"`), in both
  runs; the table says "named buffer: not offered … | same". At the tag read, `buffers` is an unconditional attribute of
  `WebKitNamespace` (`Source/WebCore/page/WebKitNamespace.idl:34`, `Exposed=Window`), so the web side shipped before the
  public app API (`ios(27.0)`). Report it; read whether 26.4+ offers the app side only as SPI (then private, no change to
  the verdict) or by another public name (then P1 is testable on the `macos-26` runner).
* **M2. The yardstick is under the clock.** `runArm` sums 16 per-MiB intervals of a 1 ms clock, not one 16 MiB interval
  as §Fixtures says; the copy's rounds read 1 to 9 ms (0.06–0.56 ms a MiB on 26.2), so the ratios carry a factor up to 9
  in the yardstick, and on 26.2 `loop16` (0.56–0.69) is within 2× of some copy rounds. P3's refutation ("any exact arm
  within 2× of the copy") is decided on noise. Fix: time the 16 copies as one interval (or more of them), rerun with B1's
  run, and restate P3.

## Minors

* m1. Verdict: "P2 … holds". On iOS 26 there is no buffer to reach; P2 holds by source (`Exposed=Window`, above), *derived*,
  not measured. Label it so.
* m2. The iOS 27 account: 51862470730's job ended after `simctl launch` hung (6.5 min), not "no row in 5 minutes"; in
  51865418978 iOS 27.0 waited 12 min; 51856917321 ran Xcode 27.3, not 27.1.

## Verdict

Not ready to merge: B1 and B2. IPHONE-MEMORY-DOORS-FIX and IPHONE-MEMORY-DOORS-FIX-REVIEW appended for B1, B2, M1, M2, m1, m2.
