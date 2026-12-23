# SAFARI-PAINT-HOLD-FIX-REVIEW: findings

Blind review (session `LuJzvCfa`, which wrote none of the work) of `claude/safari-paint-hold` at `211db4c56`, draft PR 731
into `claude/safari-stepping-stall` (its tip `8914c043f` is already merged in), against SAFARI-PAINT-HOLD-FIX's brief, its
§Reviews and `CLAUDE.md`. 2026-12-23.

## What was checked, and how

* **Page before each counted run.** The workflow `safari-paint-hold.yml` has exactly three runs (`gh api …/workflows/…/runs`),
  each triggered by the push of its pre-registration commit: 51288884642 on `6ba0d23ad` (committed 08:39:51, run created
  08:39:55), 51291379017 on `3b839fea0` (08:53:20 / 08:53:24), 51293963914 on `fb4fb5493` (09:07:07 / 09:07:12). No run was
  dropped. **Holds.**
* **The rows are the runs'.** All six artifacts downloaded: every committed `held.jsonl`, `handoff.jsonl`, `handoff.txt`,
  `*.log`, `where.txt` and `summary.txt` is byte-identical to the artifact's; only the screenshots were left out.
  `summary.txt` regenerates byte-identical with `held_summary.py`; `beats.txt` regenerates identical for `preserve-1`, and
  for `beats-1` differs only by the `lost at …` clause the script gained in `3b839fea0`. **Holds.**
* **The numbers recomputed.** §8 (view worker 15.04–16.45 s, other workers 0.12–0.46 s, Chrome 0.24–0.62 s, one slow post,
  `after postMessage` 442 ms at 15.05 s), §9's table (but see m1) and §10's table (all six cells) recomputed from the rows:
  they agree, to a rounding (`500ms` last step from 15.42 s, written 15.41).
* **Code.** `node client/paint/check.mjs --zoom1` here (headless Chromium, software GL): every cell, the limit and the
  restore probe pass. `check.mjs mutants`: the four restore mutants caught, as claimed. `controller.test.mjs` 79/79,
  `view-worker.test.mjs` 3/3, `scripts/comment_budget.sh` ok, every line doc under 12 288 bytes. Two mutants of my own:
  M1, m2.
* **Gate** not run: `scripts/gate.sh --quick` stops at its prerequisites (`client/transport/wasm/pkg/transport_wasm_bg.wasm`
  missing; building it needs the wasm32 target and binaryen, which this container lacks and the procedure forbids
  installing). CI runs no gate on this branch. Same limit as the fix row.
* **Nothing outside the brief.** Product change: `paint-worker.js` (`prepare()`, `webglcontextrestored`) and `view-worker.js`
  (repaint on restore) only; `beat.js` is not imported by any committed product file (`beats.sh` applies it on the CI
  checkout alone). The workflow is push-to-branch only, `contents: read`, actions pinned by commit. The bitmap hand-off is
  proposed, not built (structural, `CLAUDE.md` §Code), and its row appended held: within the brief's "or the page says why
  not".
* **Arms at their best.** `500ms-preserve` flips one flag on a copy that is otherwise the product (with the restore), served
  beside it and interleaved; the stand-in runs the product's painter unchanged in both arms. No arm below its best found.

## Blocker

**B1. "The restored context does not hold again" is claimed past its rows.** In all 16 Safari rounds of run 51291379017
the restored context carried **exactly one paint**: the view worker's `draws` counter (2 per paint) reads 4 before the loss
and 6 at the round's end in every round, watched 13.8–18.4 s after the loss; no step was sent after the restore (`500ms`'s
seven steps all leave in the first 3 s; `one` has one). §8 itself says the hold follows "a paint, the first or the second".
So no round could show a hold after a restored context's second paint. Yet the claim is made as measured in three places:
§9 ("The restored context does not hold the thread again in any round … about 15 s once per context, not the rest of the
session"), `docs/client/design.md` ("The painter repaints once the context is restored, which does not hold again
(*measured*, 8 of 8)") and §12 for the owner ("it does not freeze again in that session (seen in every round)"). §11's
decision rule leans on it ("the restore (built) bounds the runners' wait and nothing more is owed"). If a restored context
holds again after its next paint, the reader on these runners waits ~15 s every one or two steps, and the restore is not
enough. *Fix:* measure it (an arm that, after the restore, steps seven more times 500 ms apart and watches 30 s; both
images, interleaved with `500ms`), or scope all three sentences to "one paint on the restored context, watched ~15 s".
Appended: SAFARI-PAINT-HOLD-FIX-2 and its review.

## Major

**M1. The view worker's repaint on restore is guarded by no test the gate runs.** Replacing
`const restored = () => ((lastPainted = null), controller.repaint());` with `() => {}` in `client/view/view-worker.js`
passes `view-worker.test.mjs`, `controller.test.mjs` and `check.mjs` (run here). That callback is what puts the reader's
frame back; only the Safari CI run shows it. *Fix:* a view-worker test with a stub painter whose `start` hands back the
restore callback: calling it repaints the current frame, uploaded anew. Mutate it.

**M2. The view worker is not held "until Safari gives up the context".** `design.md`'s new line says so, and §8 says the
first beat came "at the loss (its status shown within 0.4 s)". In the rows the worker beats first and the loss follows:
0.00–0.52 s later in `beats-1` (8 rounds: 0.44, 0.40, −0.01, 0.52, 0.00, 0.00, 0.00, 0.36) and 0.00–0.63 s in `preserve-1`
(16 rounds), 0.32 s or more in 14 of 24; in the stand-in the first held paint completes 0.01–0.54 s before the loss (6 rounds). This is
the previous review's B1, which the same page's §6 now states ("the hold ends on a fixed ~16 s … not at the loss");
`design.md` reintroduces the old reading. *Fix:* "runs nothing for about 15 s after a paint, then Safari drops the
context 0–0.6 s later"; §8's "within 0.4 s" to "0.52 s". The "at the frame's hand-off" in `design.md` is *derived* (§8) and
supported on a stand-in (§10), not measured on the product: label it so.

## Minor

* **m1.** §9's table: "`one`, `one-preserve` … draws after the loss in 5 of 8". `beat_summary.py` gives 6 of 8, and the
  counter at the round's end gives 8 of 8 (4 → 6 in every round): the summary's test compares the first and last beats
  after the loss, so a repaint before the first post-loss beat reads "none". The pre-registered criterion ("in `one`, the
  view worker draws again after the loss") holds 8 of 8; the page reads it off `500ms` instead and counts "8 of 8 `500ms`
  rounds" (that is `500ms` and `500ms-preserve`, 4 + 4) "against none of 8 before the handler" (§8 had 4 `500ms` and 4
  `one`). Fix the count, the reading and the denominators.
* **m2.** The restore probe does not cover `prepare()`'s `gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1)`: made conditional on a
  first start, the probe still passes (run here), because its 4 × 4 8-bit frame has 4-byte rows. A frame whose row is not
  a multiple of 4 bytes would upload skewed after a restore with that mutant. An odd width in the probe's frame closes it.
* **m3.** Simpler form: after a restore `source` is null, so `upload()` re-uploads whatever `same` says and `fresh` forces
  the window pass. `lastPainted = null` in the view worker and `cached.table = null` in `prepare()` change nothing (`cached.table = null` removed, `check.mjs` passes, run here;
  `lastPainted` is outside every local test, M1); one of them may go, or a comment says which is the guard.
* **m4.** After a recovered loss the viewer's status keeps "error: worker: painter: the WebGL2 context was lost" while
  frames paint again, and the report offer (`askOnce`) is raised. *Why nothing is to be done in this row:* the loss is a
  real event the reader's report should carry, and whether the status clears on a restore is a choice for the owner;
  noted for the bitmap hand-off's design (§11).

## Verdict

One blocker (B1), two majors (M1, M2), four minors. Not ready to merge; not merged (the row's rule). The rest holds: the
pre-registrations preceded their runs, the rows are the runs', and every number but m1's recomputes.
