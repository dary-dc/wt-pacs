# UNDER-PAGE-WHOLE-REVIEW: findings (blind, 2026-12-25)

Reviewed: `claude/under-page-whole` at `e26cc3de0` (draft PR 906 into `claude/paint-under-page-android`), against its
brief, the queue file's §Reviews and `docs/native/evidence/under-page-whole.md`. The reviewer wrote none of the work.

## What was checked, and how

* **Pushed before the counted run.** The protocol is in `6a2a73422` (15:15), its settle rule and dialog answer in
  `b5dbbfdf3` (17:04); the counted run CI 51821556002 is at `de4753718` (17:25), which changes only `whole.sh` and
  `verdict.py` (the change's network named, its longest gap counted). No line of §Protocol changed after the run; §The
  way changed once after it (the three kept files reworded: `voi.js`, `reference.js` never asked), a correction, not a
  prediction. CI 51821556002: `series` and `android` success, `ios` failure, as the page says (the one failed scroll).
* **The rows are what the page says.** Recomputed from the committed `rows.jsonl` and `verdict.json`: every row of the
  gesture table (Android, all 9 trial visits alike); on demand's counts; iOS cine 16–18 shows; the iOS failure (iOS 26.2,
  round 1, `whole`: 25 `shown` for 24 shows, the extra one slice 1 repainted after the step's `size`, 1.27 s after its
  show); the 11 refused preloads and the 20 files answered (21 with `index.html`); the change visits' Wi-Fi off at
  1.38/1.75/2.10 s into the fill, longest gap 30 032/30 033/29 998 ms, fill 32.3–32.6 s, "view ended: connection lost:
  timed out" then "view dialled" 3 ms later in each round.
* **The verdict re-derived.** `verdict.py` at `e26cc3de0`, run over the committed rows with each mark's screen comparison
  taken from `verdict.json` (the shots are not committed): all 27 states reproduce (9 + 12 trial, 6 mutant).
  **Mutated**: the paint count's check made always true leaves `drop` SURVIVED on all three runtimes; the picture's
  threshold set to 0 leaves `opaque` SURVIVED on all three. The app-side mutants ran in CI only (no emulator or
  simulator here); their rows show `drop` at painter 84–87 for 98–102 shown painted, `opaque` at 0–0.001 % through.
* **Rerun here.** `lab/viewer-shell/whole/page-check.mjs 851d5130c` (the page's half against its stand-in, headless
  Chromium): all 7 checks ok. `cargo test` of `lab/app-painter` cannot build in this container (`client/native`'s
  build needs `ingest/.build/payload/libdecode.so`, made by `ingest/tools.sh`); not installed, CI's build read instead.
* **Source quoted.** The two wry sentences are on docs.rs's `wry` page as quoted (read 2026-12-25).
* **Outside the brief.** `lib.rs` (the trial's paint split into `draw`, four FFI calls added), `Painter.kt`,
  `AssetServer.kt` (a request log), the manifest (one activity): additive; the trial's own path is unchanged but for
  `frame` now set by its caller. `docs/native/design.md` one line, the line doc. Nothing else.

## Every control of the release's viewer (`851d5130c`: `client/viewer/index.html`, `viewer.js`, `touch.js`), against the page's table

| control | in the table |
| --- | --- |
| slider `#slice`; keys ←→↑↓, PageUp/PageDown, Home/End; wheel; one-finger scroll | yes |
| `#finger` (slices / window); one-finger window drag; mouse drag (window; pan by shift or second button) | yes |
| pinch, two-finger pan; `+`, `=`, `-`; ctrl-wheel | yes |
| `r`, `h`, `v`, `i`; `0`, Escape | yes |
| `#cine`; space | yes |
| `#lossless`; `l` | yes |
| `#status` / `#quality` tap unfolds the bar; `#number`; `#mark` | yes |
| `#full`; `f` | yes, but see m4 |
| `#list` (`?series=`) | yes |
| `#report`, `#sending`, `#ask-send`, `#ask-keep`, `?telemetry=1` | yes (not carried) |
| `?strip=1`; `?overlay=1`; the renderer label | yes |
| **a tap on the picture brings the bar up** (tap mode, `touchOn(... tapped: panelOn(barEl))`) | **no** (m3) |
| **`#credit`**, the demo's credit link | **no** (m3) |
| **`?delivery=`** (`view` or `level`) | **no** (m3) |
| **a dialling link's fields** (`port`, `n`, `size`, `bits`, `lossy`, `fp`; `View.dial`) | **no** (m3) |
| **`?preset=`** (the brief's "a preset change") | as the `on-demand` visit, not as a row (m3) |

## Findings

No blocker: outcome A holds on what was run, inside its fixtures (an emulator and two simulators, loopback, DOM-dispatched
gestures, behaviour only).

**M1 (the app's view; carried to UNDER-PAGE-WHOLE-FIX, see below).** An ask in flight when a session ends is not asked
again until some *other* ask: (a) `exact` is deduplicated by `exact_asked` and `asked` (`whole.rs` 98, 168), and the exact
session is redialled only by a new `Ask::Exact`, which re-asks the pending ones but `i` (363); so a reader on slice *i*
whose lossless frame is in flight when the exact session ends sees "fetching lossless…" for good, and pressing Lossless
again sends nothing. On demand, `pending` is re-asked only at a redial, made only by the next `Ask::View` (348), so the
slice under the hand stays unpainted while the reader holds still. (b) Every `s.ask(i).await?` and `s.fill(..).await?`
(320, 323, 327, 346, 364, 374) returns from `serve` on an error: one ask on a session that has died but not yet said so
ends the app's view for the visit (`ended`, one `failed`), with no redial. Neither path was exercised (the change visit
asks nothing during its stall). *Theory*, from the code.

**m1.** "23 of the 24 trial visits" (the page's §Results and the row's Result): iOS ran 12 trial visits (2 runtimes × 2
visits × 3 rounds), 11 passed; 23 of 24 is the count of marks (before and return).
**m2.** "the page sent 102 messages, 12 506 bytes … the app sent 115 events, 23 420 bytes, 100 of them `shown`": 102 is
the return mark's count, 12 506 the before mark's bytes (101 messages); at *before*: 101 / 12 506 and 115 / 23 420 /
100; at *return*: 102 / 12 528 and 117 / 23 841 / 102. One mark should be named.
**m3.** The table lacks the five rows above. In B by the code (*theory*): the tap is the page's own (`panelOn` toggles a
class); the credit link the page's own navigation; a dialling link's fields are ignored, since the app's transport file
sets `wt_url` and `dialChecked` then returns no dial (the adapter has no `View.dial`; were it reached, the page would
refuse at connect); `?delivery=level` is not carried (`whole.rs` decodes the view series only); a preset is chosen by the
link, so a "change" is a new visit, as run. The driver brings the bar up by adding its class (`drive.js` `panel()`), so the
tap itself, the phone's way to the controls, was not exercised.
**m4.** `#full`'s row, "the page's own (Fullscreen API in the web view)", is unlabelled theory and likely not so:
neither carrier enables it (`WholeActivity.kt` sets no `WebChromeClient.onShowCustomView`; `Whole.swift` does not set
`isElementFullscreenEnabled`), so the button is hidden or does nothing (`fullscreen.js` hides it when
`!document.fullscreenEnabled`). Not carried, unless a carrier hook is added; either way unexercised.
**m5.** `verdict.py`'s cine check passes at `shown >= shows - 1`, looser than the protocol's "each painted"; no counted
visit used the slack (every non-on-demand cine had `shown == shows`).

## Action

M1 is the same redial UNDER-PAGE-WHOLE-FIX rewrites ("asking again what is owed"), which is running: a clause is added to
its brief and to its review's, marked as from this review, rather than a third row on the same lines of `whole.rs`.
m1–m5 are wording and table rows: minors for the row that gathers them (§Rules of this file), no fix row.

Not merged (the brief: "not merged"). Reviewed at `claude/under-page-whole` `e26cc3de0`.
