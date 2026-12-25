# OLD-WEBVIEW-SLIDER-FIX-REVIEW: findings, 2026-12-25

Blind review (this session wrote none of OLD-WEBVIEW-SLIDER, its review or its fix) of `claude/app-features-by-route`
`f28624dd2..a141bcea8` (ac8646ef2, 4ac2b29c1, 238c4b50a, a141bcea8; PR 838, draft, into `claude/app-options`), against
the brief, the fix's plan in the queue file and §Reviews. The branch has since moved to `fe9e12eaa` (WKWEBVIEW-HASHES-UNTRUSTED's
Protocol 5 run); that commit touches none of §Item 13, §Protocol 6, Results 6, Verdict 6 or C8/C9 but the line doc's dated line.

**Verdict: no blocker. Ready to merge: `claude/app-features-by-route`, `a141bcea8`** (into `claude/app-options`, PR 838).

## What was re-read, and how

* **The correction in place** (part 1). `probe.md` §Item 13's heading, verdict, plain words and limits struck through
  and corrected, not dropped (`docs/adr/disk-access.md` §2's form); the table's three added preview rows agree, version by
  version and date by date (`ro.build.date`), with `probe/old-webview/review-versions.txt` and the review's B1 table;
  `previews.txt`'s Last-Modified dates are the zips', not the builds', and the page quotes the builds'. m1 (codenames
  tried) and m2 (tags named in the limits) closed. `features-by-route.md` C8, n36 and its row, and the plain words corrected
  in the same form; the line doc in step.
* **Pre-registered before the run.** §Protocol 6 is in `4ac2b29c1`, an ancestor of `238c4b50a`, the push that started run
  51723279595 (created 04:17:50 UTC); it is the workflow's only run (`gh api .../workflows/old-webview-slider.yml/runs`),
  so no unreported setup run. The heading's mistyped 04:45 is corrected in place to 04:15 in `a141bcea8`.
* **The image's WebView in the run's log** (*measured*, the run's rows): `device.txt` emulator-5556 reads
  `ro.build.version.codename=VanillaIceCream`, SDK 34, fingerprint `AP31.240119.018`, provider
  `com.google.android.webview 120.0.6099.193`; every `wv120` load's user agent is `Chrome/120.0.6099.193`, Android 14
  (the preview reports 14). `preview-source.properties` is `Pkg.Revision=1`, `google_apis`, x86_64. The controls read
  133.0.6943.137 (stock API 36) and 162.0.8232.0 (snapshot 1779747) the same two ways, before each load.
* **Each cell against its pre-registered line**, recomputed from `loads.jsonl` and, for the slider, from the page's own
  value trace in `rows.jsonl`:
  * *Slider drags* (`|v90 − v30| ≥ 0.4 × 79 = 31.6`): wv120 43, 49, 42; wv133 48, 48, 47; wv162 45, 63, 47: pass 3/3 on
    every arm, so the cell's *theory* (fails on 120) is refuted as the page says. The trace shows a drag, not a jump: on
    wv120-1 the value goes 67 → 44 → 24 → 14 during the 10 → 90 % swipe (touchdown near the top reads high), on wv133-1
    16 → 37 → 65 → 69. The reversal is in the values and in the screenshots (`wv120-1-2-slider.png` 58 / 80 with the thumb
    near 30 % of the height, `wv133-1-2-slider.png` 22 / 80 at the same place; both drawn upright).
  * *Picture steps* (`|vp − v30| ≥ 5`): 20, 20, 17; 20, 20, 20; 18, 20, 19: pass 3/3 on every arm, as predicted.
  * *Inset edge to edge* (> 0): 0, 0, 0 on wv120 and wv133; 24, 24, 24 on wv162: as predicted. `*-4-edge.png` shows
    the bar's buttons under the gesture handle on 120 and 133 and above it on 162, as Results 6 says.
* **Nothing outside the brief changed**: the workflow is new, push-to-branch only with a `paths` filter, `contents: read`,
  no secret, actions pinned by commit; the app shell probe gains only the `edge` extra the protocol names; no product file.
* **Is any arm below its best**: no; each arm runs its image's or the snapshot's WebView as named, same runner, interleaved
  in the seeded order.
* **Gate**: on a scratch merge of `a141bcea8` into `claude/app-options` (no conflict), the comment budget and the line-doc
  size step pass; `scripts/gate.sh --quick --no-browser` stops at its prerequisites (no
  `client/transport/wasm/pkg/transport_wasm_bg.wasm`; this container has no wasm target and installs nothing), log in
  `gate.log` here. CI's gate did not run.

## Minors (none blocks)

* m1: `wv162` round 2's 10 → 30 % swipe stayed at its touchdown's value (the trace: 71, 7, 8, then the picture's swipe from
  10); Results 6 quotes `v30 = 8` without remark. The cell holds either way (the 10 → 90 % swipe carries it), but a swipe
  that did not drag is a miss to report.
* m2: Verdict 6 and C8 say "the reverse of 124 and later"; only 133 and 162 were run, so 124 to 132 is *theory*.
* m3: the plain words say "a finger can drag it to any slice"; the swipes reached 7 to 14 and 56 to 57 of 79, so the drag
  along the series is measured and the ends are not.

## For the owner, in plain words

The fix did what its review asked. The page that wrongly said no emulator carries the old web engine is corrected where it
stood, and the run on that engine (120, from an early Android 15 test build) was planned in writing before it ran. I checked
the run's own log for the engine's version, recomputed every cell from the raw rows and looked at the screenshots: the
slider on 120 stands upright and drags, but runs from bottom to top; a finger on the picture steps the slices everywhere;
and in an app drawn to the screen's edge, engines 120 and 133 put our buttons under the gesture bar while 162 does not. Three
small wording points remain, none changing a result. The branch can merge as it stands at a141bcea8; your choice is still
whether an upside-down slider on engines 120 to 123 is acceptable or the oldest supported engine moves to 124.
