# LINK-TOTAL-COST-FIX-REVIEW: findings (blind, 2026-12-25)

Reviewed `claude/link-total-cost` at `59ec723c4` (PR 908) against LINK-TOTAL-COST-FIX's brief and plan, the findings
it answers (`docs/queue/LINK-TOTAL-COST-REVIEW/findings.md`) and §Reviews of `docs/queue-measure-2026-12-22.md`.
This session wrote none of the work. Not merged (the row's table line).

## Checked, holds

* **B1 closed.** `read.py` now reads `ui_thread_s` (the thread of the process named the package whose tid is its pid)
  and `renderer_main_s` (every `CrRendererMain`) apart, per visit and a GiB in the verdict. *Recomputed* with an own
  script (single samples: the last at or before `startedAt`, the first at or after `endedAt`; not `read.py`'s
  accumulation) over every committed `visits.tar.gz`: runs 51829363867 (40 Android, 20 iOS), 51834925817 (40) and
  51845614987 (40): 140 of 140 visits match `rows.jsonl` in both fields to 0.01, and the medians match `verdict.json`
  and the page's tables. Decode off, UI thread a GiB: `port` 2.18 and 1.93, `shared` 2.62 and 2.48, `wt` and `ws`
  0.06–0.07; renderer's main 0.37–0.44 in every arm (the page's numbers; the earlier review's "2.63" was rounding,
  2.623 here). The derived share (1.93 × 0.073 GiB/s ≈ 1/7, 2.18 × 0.077 ≈ 1/6) recomputes.
* **M1's miss is the only one.** Across all 140 visits, only run 51829363867's `1-shared-d0` has no app process
  (`net.wtpacs.viewershell`, on iOS `Shell`) in its last sample before `startedAt`; `rows.jsonl` marks it alone with
  `window_starts_without_app`. So `android.sh` rightly gains no uncounted visit.
* **LINK-CARRIER-OFF-MAIN's run** (51845614987, committed on the branch before the fix) was read again the same way,
  as the brief asked; its table's UI thread and renderer columns recompute.
* **Tests and mutants.** `read_test.py` 10 of 10 pass. Mutants redone, each killed: the UI thread read in any process;
  all of the app's threads as the UI thread; every thread as a renderer's main; the M1 miss dropped; the M1 test as
  "no process at all"; the window's end at `later[-1]` (m2); the verdict's renderer field dropped; the UI thread read
  from the renderers.
* **Nothing outside the brief.** `ef67a53ec..59ec723c4` touches `read.py`, `read_test.py`, the four runs' rows and
  verdicts, `link-total-cost.md` and `docs/lines/app.md` only. The LINK-CARRIER-OFF-MAIN brief on the ledger quotes the
  apart numbers. Simpler form: none seen; the two functions are the shortest that read the two threads.
* **Gate.** Stops at the prerequisites here (no `client/transport/wasm/pkg`, no wasm-pack); on a scratch merge into
  `claude/app-docs-gather` (clean): comment budget ok, `docs/lines/app.md` 6 824 bytes, `check_links.py` 3 unresolved,
  the same 3 as on the target. CI did not run (the commits are `[skip ci]`, no PR into the release). `gate.log` here.

## Minor

* **m1.** iOS's `verdict.json` gives `ui_thread_s_per_gib` and `renderer_main_s_per_gib` as 0.0: the iOS sampler
  records no threads, so these are not read, not zero. The page says "Main threads (Android only)" and quotes none for
  iOS, so no claim is wrong; predates the fix (the old `main_s` was 0.0 too). Wording only, no row.

## Verdict

No blocker. Ready to merge: `claude/link-total-cost`, `59ec723c4` (not merged here, as the row says).
