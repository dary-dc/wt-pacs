# PAGE-FAILURES-SHOWN-REVIEW, 2026-12-25 (blind: this session wrote none of the work)

Reviewed: `claude/page-failures-shown` 0a6d99cc0, draft PR 883 into `claude/release-v0` (851d5130c). Not merged (the row's rule).

Fixtures and limits: one Linux container, node 22.24.0, Playwright's Chromium (`/opt/pw-browsers/chromium-1243`), SwiftShader;
the check's own series (3-frame grey HTJ2K, the depth-cut AV1 view); decoder vendor fetched by `fetch_openjph.sh`, `fetch_xxh3.sh`.
Behaviour only; no phone, no Safari, no Firefox, no real GPU.

## Claims rerun (measured)

* `client/viewer/failure-check.mjs`: 3 of 3 pass.
* `client/transport/cache.test.mjs`: ok. `downloader.test.mjs`: 23 of 24 ok; the first run, beside a release `cargo build`,
  printed `1 failed`, its FAIL line lost to `tail`; not reproduced in 23 more, 12 of them six at once (m2).
* Gate: stops at prerequisites, `client/transport/wasm/pkg` missing (no wasm32 target, no wasm-pack; nothing installed): `gate.log`.
  CI did not run: no check runs on 0a6d99cc0 (no pull_request trigger for `claude/release-v0` yet).

## Mutants redone (`mutants.log`), each failing its test

* M1 `cache.js` a refused remove takes the store off disk → *a refused remove* fails (2 checks).
* M2 `paint-worker.js` restored without `prepare()` (new: the author mutated only the loss) → "the picture is not back exact", worst 252.
* M3 `viewer.js` `withheld` drops the mark → "the slice is not marked NOT EXACT".
* M4 `head.js` the dialling link's catch removed → "the transport file's refusal went unhandled".

## Scope

Only tests, `client/viewer/failure-check.mjs`, one line of `run_check.sh`, two lab check modules (`lab/viewer/check-page.js`
`?check=lost`, `check-view.js` `loseContext`), the evidence page and the line doc. No product file changed; no new lever in the
product. Comment budget ok.

## How each failure reads to a reader (measured, screenshots here)

1. Refused frame: status text `… · filling · error: frame 0: 163048`. Wrong: a number, frame 0 for slice 1, `filling` for good (author's 1–3).
   **And not seen** (new): at 412 px touch the bar is hidden and the slice reads `1 / 3 · …` for good (`refused-412.png`); at 800 px the
   status shows 507 of 1610 px, the error past the cut (`refused-800.png`); at 1920 px it is on screen.
2. Failed check: seen, a red mark (`failed-check-800.png`), but it reads `NOT EXACT — htj2k gave X, not Y; htj2k gave X, not shown`:
   "X, not shown" (new). Status says `received 2, exact 2, not exact 1` of 3: consistent once "received" means kept, a reader may count 4.
3. Painter lost: `error: worker: painter: the WebGL2 context was lost` reads right while lost; stays after the restore (author's 4, confirmed).
4. Dialling link to an unknown series: `loading…` for good and two unhandled `metadata answered 404` page errors (author's 5, confirmed;
   the check filters page errors to the transport file's, as its comment says).
5. AV1 view without its exact series: `error: refused: /series/cut/metadata answered 404`, lossless button hidden: true, but a path and a
   status code where a reader wants "no lossless copy of this series" (m3).

## Verdict

No blocker in PR 883: the blocks it claims are reached, its tests fail on their mutants (four redone, one new), nothing outside its brief.
New readings 6 to 8 added to PAGE-FAILURES-SHOWN-FIX's brief (not started): a failed frame shown in the mark, the check's mark wording,
the visible text asserted at 412 and 800 px, the downloader test's lone failure.
Minors: m1 the evidence page's §Found read the status line's text, not the screen (carried into the fix row); m2 the lone downloader
failure (in the fix row); m3 the missing pair's message is a path and a code; m4 `failure-check.mjs` is the seventh check with its own
server set-up (pre-existing pattern, no shared helper asked for now).

Ready to merge: `claude/page-failures-shown`, 0a6d99cc0 (once the gate runs green on it; it did not run here).
