# WINDOW-HELD-CAUSE-FIX-REVIEW · findings · 2026-12-22

Blind review (§Reviews, `docs/queue-measure-2026-12-22.md`) of WINDOW-HELD-CAUSE-FIX on `claude/window-held-cause`
`31811238f..4b82eb978` (`6df47570a` script and summary, `4b82eb978` page, design.md T3, line doc), draft PR 655, against
`docs/queue/WINDOW-HELD-CAUSE-REVIEW/findings.md`. The reviewer wrote none of the work or of the review it answers.
No new run; fixtures as the page names them (the three cause forms, 3 rounds a arm, one cloud container and relay).

## Checked

* **The summary reruns.** `python3 -I lab/transport-waste/cause_summary.py lab/transport-waste/rows/cause-*.jsonl` at
  `4b82eb978` reproduces `cause-summary.txt` line for line (only the files' order differs).
* **B1 closed.** Each ask's queue/admit/wire segments, all 18 visits, equal those of the review's
  `cause_summary_nearest.py` on the same rows. Mutant: restoring the first-row match (`next(...)`) changes 14 summary
  lines and brings back the −72 ms wire segment; the fix's smallest wire segment is 105 ms. The single-row asks' residuals
  from their visit's offset recompute to −0.81..+0.63 ms (*derived*, every visit), as the page's §Alignment says.
* **B2 closed.** The 20M paragraph, verdict, design.md T3 and plain words now split W's extra far-ask wait into admit
  (+390 ms: W 1 126–1 153 against D 714–765, the ask waiting for room in a ~1.3 MB window smaller than the 2.15 MB frame,
  its size not its re-set, cwnd 0.33–0.35 MB over the 3 s before) and wire (+485 ms, fill bytes beside it; W delivered
  6.9–7.2 MB during the wait against D 3.6–5.7), with the bounded variant's effect on admit labelled *theory* (none).
  Every number found in the regenerated summary or labelled *derived*.
* **m1–m4 closed.** 5M-loss: W fill `write_us` 23.57–25.10 s against D 13.87–13.96 s, loss ÷ sent 0.04/0.51/0.04 against
  0.01, both reported against (1)'s prediction; the fill's 4.96–4.98 Mbit/s replaces "4.4" (1.78 MB → 2.9 s); the
  summary adds frames written twice in MB, the fill's rate sent not lost, cwnd over the 3 s before the far ask; the path
  bytes' join is named as not reproducible from the branch. 20M fill gap 2.7 s = 36.25 − 33.58 (recomputed).
* **Scope.** Only the page, the script, its output, the line doc and design.md's T3 cell changed; `server/` untouched;
  comment budget ok. The verdict (no rerun; memory stays at quinn's 10 MB) is unchanged, as the brief allowed.

## Findings (none blocks)

* **n1** design.md's T3 cell is outside the brief's "page, script, output, line doc" list; CLAUDE.md §Keeping it true
  requires it in the same commit, and the change is the one clause B2 moves. Accepted.
* **n2** 5M-loss's *theory* "W's cwnd being the higher" rests on medians 0.10/0.21/0.10 MB against 0.09: only round 1
  differs clearly. Labelled theory; a word ("in round 1") would make it exact.
* **m5 (carried)** PR 655 stacks on PR 651 (open) and conflicts with `claude/release-v0` in `docs/lines/transport.md`
  (`mergeable_state: dirty`). No CI gate ran on `4b82eb978` (not on a `claude/release-*` branch). This container's
  `scripts/gate.sh --quick` stops at its prerequisites (no `wasm-pack`: the WASM client is not built), as the worker's
  and the first review's did; log `gate.log` here. Lab and docs only.

## Verdict

No blocker. **Ready to merge: `claude/window-held-cause`, `4b82eb978`** (after PR 651, the line doc's conflict resolved
at merge).
