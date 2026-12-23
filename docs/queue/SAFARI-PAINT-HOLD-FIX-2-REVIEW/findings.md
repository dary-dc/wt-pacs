# SAFARI-PAINT-HOLD-FIX-2-REVIEW: findings

Blind review (session `PvfCDEvq`, which wrote none of SAFARI-PAINT-HOLD-FIX, its review or FIX-2) of
`claude/safari-paint-hold` `211db4c56..33a0ae081`, draft PR 731 into `claude/safari-stepping-stall`, against FIX-2's
brief, `docs/queue/SAFARI-PAINT-HOLD-FIX-REVIEW/findings.md` and §Reviews. 2026-12-23.

## What was checked, and how

* **Page before the run.** `safari-paint-hold.yml` has four runs in all; the only new one, 51299294269, was triggered by
  the push of `8cb166661` (committed 09:34:52, run created 09:34:57), the commit that adds §13 with its three outcomes.
  The later commits (`ac9ab64a1`, `33a0ae081`) touch no path the workflow watches, so no run was dropped. §13's
  pre-registered text is unchanged after the run but for the appended result. **Holds.**
* **The rows are the run's.** Both artifacts (`macos-15`, `macos-26`) downloaded: every committed file in
  `rows/restore-1/<image>/` but the two summaries is byte-identical to the artifact's (screenshots left out).
  `beat_summary.py` and `held_summary.py` regenerate both `beats.txt` and `summary.txt` byte-identical, and the
  regenerated `beats.txt` of `beats-1` and `preserve-1` too. **Holds.**
* **B1 closed by measuring it.** Arm `after-restore` against `500ms`, 2 rounds each, seed 1224 (order 500ms, after-restore,
  after-restore, 500ms), both images, beat.js loaded, as the brief asks. Recomputed from the rows, every cell of §13's
  table holds: lost 15.07–15.74 s, drawn again 15.62–16.68 s, steps again from 15.79–16.71 s, the first painted
  0.02–0.05 s later, the view worker's longest silence from them 15.03–15.53 s in 4 of 4, asks written 15.12–15.14 s
  after the first re-step, other workers' longest silence 0.11–0.31 s, the last frame painted 31.38–34.35 s. The
  *Refuted* outcome holds as pre-registered; §9, §11's rule, §12 and `design.md`'s line now say so, and the bitmap
  hand-off is called owed on these runners. **Closed.**
* **M1 closed.** `view-worker.test.mjs` 4/4 (stub painter through a module resolve hook). Mutants redone here: `restored`
  made `() => {}`, `lastPainted = null` dropped from it, and the callback not passed to `start`: each fails the new test.
  `controller.test.mjs` 79/79.
* **M2 closed.** `design.md`: "Safari drops the WebGL2 context 0–0.6 s after it runs again", the hand-off labelled
  *derived* and shown on a stand-in; §8: "0.00–0.52 s after that beat (one at −0.01 s)", matching the rows.
* **m1 closed.** `beat_summary.py` now counts from the last beat before the loss: 16 of 16 Safari rounds of `preserve-1`
  draw after the loss (`one`, `one-preserve` 8 of 8), none of `beats-1`'s 8; §9's table and text say so.
* **m2 closed.** The probe's frame is 5 × 3 (5-byte rows). `node client/paint/check.mjs --zoom1` passes here (headless
  Chromium, software GL); `check.mjs mutants` catches all five restore mutants, the new alignment one included.
* **m3 closed.** `cached.frame = cached.table = null` removed from `prepare()`: after a restore `source` is null, so the
  next paint always uploads, sets `cached.frame` and runs the window pass; `lastPainted = null` stays and is now the
  guarded one (M1's test asserts `same: false`).
* **Nothing else changed.** Files: the workflow (its own, push-to-branch only, steps now `beats.sh` and the two arms;
  permissions and pins unchanged), `check.html`, `check.mjs`, `paint-worker.js` (one line removed), the view-worker test,
  `held_asks.py` (the arm), `beat_summary.py`, the evidence page, `design.md`, the line doc and the rows. Chrome's path
  is untouched. `scripts/comment_budget.sh` ok. A scratch merge onto `claude/safari-stepping-stall` is clean and every
  line doc is within 12 288 bytes.
* **Gate** not run whole: `scripts/gate.sh --quick` stops at its prerequisites (`transport_wasm_bg.wasm` missing; the
  container lacks the wasm32 target and binaryen, and the procedure forbids installing). Log: `gate.log` here. Same
  limit as the two rows before.

## Minor (doc wording only; for the end-of-file gathering row, no fix row)

* **n1.** §13's table, `after-restore`'s "steps after it": "the first painted 0.02–0.05 s later, the other six never".
  In `summary.txt` steps 3 to 7 of the eight never paint and the eighth (the last) paints at 31.38–34.35 s, as the next
  column says: "the next five never; the last 12.6–15.3 s after it was sent".
* **n2.** §13's first bullet, "**A restored context holds again: refuted**", reads as the opposite of the finding: it is
  the pre-registered *Holds* outcome that is refuted. "*Holds* refuted: a restored context holds again" says it.

## Verdict

No blocker, no major. B1 to m3 closed as the findings ask; §13 pushed before its run; nothing outside the brief changed.
Ready to merge: `claude/safari-paint-hold`, `33a0ae081` (into `claude/safari-stepping-stall`). Not merged (the row's rule).
