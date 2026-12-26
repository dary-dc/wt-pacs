# ASKED-FRAME-STEPS-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of ASKED-FRAME-STEPS-FIX (session `F7aKxNKS`) on
`claude/ring-fewer-notices`: the fix's commits `cd1853763..496798dc1` (`b5637b92b`, `c0bc22468`, `8ea56f9d3`,
`496798dc1`), PR 940. The branch's tip `483587898` adds RING-FEWER-NOTICES-FIX's two commits, not reviewed here. Read
against its brief, the findings it answers (`docs/queue/ASKED-FRAME-STEPS-REVIEW/findings.md` B1, B2, m1) and the queue's
§Reviews. 2026-12-26. No blocker.

## What holds (checked)

* **The rows recompute.** `losses.py` at `496798dc1`, rerun on every run's committed `visits.tar.gz` and `path.jsonl.gz`
  (runs 51878189783, 51880852303 with `gro/`, 51884170613, 51887324138, 51896160970 with `congestion/`), gives every
  committed `losses.jsonl`, `gro-losses.jsonl`, `cc-losses.jsonl` and verdict byte for byte. In the verdicts only
  `sent_per_byte_needed` (renamed from `…_median`) and, in three runs, `socket_drops_in_asks` changed.
* **Every corrected "a byte needed" recomputed** from those rows as server `sent_bytes` over the asks' `bytes`, summed per
  cell (derived), and each matches the page to two places: setup run 1 (1.12, 1.31, 1.12, 1.41, 1.37), the GRO run's
  table (1.07, 1.58, 1.50, 1.56, 1.77; GRO off 1.46, on 1.37), the first A/B (1.38, 1.20, 1.35, 1.18), run 51887324138's
  protocol (1.38 1.46 1.41 1.44 off; 1.04 1.35 1.42 1.37 1.36 on) and A/B (1.51, 1.20, 1.41, 1.17), run 51896160970's
  protocol (1.04 1.17 1.21 1.16 1.21 off; 1.19 1.18 1.16 1.13 on) and A/B (1.47, 1.17; on 1.41, 1.13). S2's
  "1.16–1.21" and its split (stepped 1.31–1.61 against fast 1.09–1.12), P4's fast 1.1–1.3 and stepped 1.1–1.5, the
  Verdict's 1.51→1.20 and 1.47→1.17, the plain words' 13–21 % against 35–51 %, `ring-fewer-notices.md` §Rerun 2's
  1.35–1.46 against 1.04–1.05 and `docs/native/design.md`'s 1.13–1.21 all follow from the same sums. The old medians
  quoted beside them are each the median of the visits' medians the old rows held.
* **B2's read against a straddling post.** The old parser on the same files gives 21 disagreements in setup run 1's 120
  carrier asks and 58, 41, 36, 11 in the counted runs, as the findings said; the new parser, 0 of all 2 520 carrier asks
  (the carrier's `SO_MEMINFO` count, read hop 4 to hop 6 inside the window, equals the device's app-socket count). The
  server's per-ask counts and the carrier's are unchanged in every row. The per-arm drop sums move by at most 53 (run
  51887324138, `shared` on, 1 234 → 1 287), the page's figures; 60 of that run's moved drops land in a visit's first ask,
  and those asks agree with the carrier too, so they are the ask's own. `android.sh` now writes the stamp after the
  `cat` (the loop checks the stop file before the read, so every read has its stamp).
* **Tests and mutants.** `losses_test.py` 4 passed. Mutants redone, each caught: the old stamp-before-read parser (2
  tests fail), each read timed 30 ms early (2), the median back in the summary (1), the stepped asks left out of the sum
  (1). Comment budget ok on `losses.py` and `android.sh`.
* **m1.** `ring-fewer-notices.yml`'s `CONGESTION` is `bbr` unless the commit says `[bbr-bound]`; the A/B's own arms are
  untouched; the page says so where the run under the bound is described.
* **Nothing else moved.** Outside `docs/native/evidence/` the change is `losses.py`, `losses_test.py`, `android.sh`, the
  workflow's one line, one line of `docs/native/design.md` (1.04–1.08 → "every Rust-client arm still … 1.13–1.21") and
  two of `docs/lines/native.md`. On the pages every changed number is a sends figure or a device drop sum the findings
  name, each corrected in place with the old figure kept; no wait, step count, visit count, lost-packet sum or verdict
  other than S2 changed.
* **Gate.** `scripts/gate.sh --quick --no-browser --brief` stops at its prerequisites here too: `missing
  client/transport/wasm/pkg/transport_wasm_bg.wasm` (`gate.log` beside this file). No CI check ran on `496798dc1`.

## Minors (no fix row)

* m1: in the committed runs each device read is timed by the next read's stamp, up to one period (~70 ms) after the
  read ended. Harmless here (a window closes at least 300 ms after its frame is whole, and the carrier agrees in every
  ask), but the relay's and Chromium's counts carry it with no second count; the page names the stamp in a parenthesis
  only. Runs from `android.sh` at `b5637b92b` on have no such lateness.
* m2: `docs/lines/native.md` now carries result figures (1.13–1.21×), which `CLAUDE.md` keeps out of line docs; a pointer
  would do.
* m3 (the fix's own note): the RUST-CLIENT-DRAIN brief still quotes the medians under its 12-26 note; the coordinator's.

## Ready to merge?

ready to merge: claude/ring-fewer-notices, 496798dc1 (not merged by this row; the tip's later commits are
RING-FEWER-NOTICES-FIX's, under their own review).
