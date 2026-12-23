state: done
started: 2026-12-23 22:17 UTC
heartbeat: 2026-12-23 22:21 UTC
by: JQFjPHMZ
outputs: docs/queue/APP-TRIAL-PAINT-UNDER-PAGE-FIX-REVIEW/findings.md at 31c1893d3; ready to merge: claude/app-trial-paint-under-page, 788531844; PR 776 not merged

## Resume

2026-12-23 22:19 UTC: B1 drift empty on branch, wgpu 30.0.1 under --locked; M2 artifact 17711754032 rows/verdict cmp-identical to 788531844, verdict recomputed identical, checks 4/5 recomputed independently (PIL, every pixel). Next: scratch merge onto claude/app-trial-no-socket, M1 mutants, M4/M3 wording.
2026-12-23 22:17 UTC: claimed; reading the fix at 788531844 against findings.md. Next: B1 drift check, M1 mutants, M2 recompute 4/5 from the CI artifact's read-backs.
2026-12-23 22:17 UTC: claimed. Next: the brief.

## Result

Reviewed blind `claude/app-trial-paint-under-page` at `788531844` (PR 776, draft, into `claude/app-trial-no-socket`). There is no blocker. **ready to merge: claude/app-trial-paint-under-page, 788531844** (not merged). No fix rows.
B1 closed: `lab_lock_follows_root()` is empty on the branch and on a scratch `--no-ff` merge with no conflict. Only the 14 crates moved, to the root's versions. `cargo tree --locked` gives wgpu 30.0.1 under app-painter, and the counted run's commit contains the lock fix.
M1 closed: verdict mutants redone on a copy of a row (`verdict_mutants.py`). An empty or 23-slice scroll fails check 2. A jump to 5, or a return jump to 37 or 2, fails check 3. A show answered "away" fails check 7. The unchanged row passes.
M2 closed: artifact 17711754032 holds 20 screens and 20 read-backs as PNG. Its rows and verdict are `cmp`-identical to the committed ones, and the verdict recomputed from the PNGs is byte-identical.
Checks 4 and 5 were recomputed independently with PIL over every pixel (`picture_checks.py`). Picture-through is 1.0 with a largest difference of 0 on every trial visit, and 0.0 with 255 on the opaque mutant. Every control share is ≥ 0.05; the button's 0.096 against the verdict's 0.088 comes from its sampling every second pixel.
M3, M4 and m1–m3 are corrected in place: 352, 12 lines, 1749 = 1136 + 422 + 191, each recomputed with `wc -l`. The protocol above *Results* is identical to `9f3996188`, and nothing outside the brief changed.
Minor m1: `under.sh` builds without `--locked`. Nothing to do: `--locked` resolves to the same lock, and the gate's drift step guards it.
Not run here: the gate stops at its prerequisites (no WASM client build), cargo-audit is absent, and the iOS job needs macOS. Fixtures: dbts_a1, iOS 18.6 and 26.2 simulators, behaviour only.
In plain words: the fixes do what the first review asked. The app now uses the client's exact graphics library, the checker catches wrong numbers, and anyone can redo the pixel comparison from the kept images. I redid it myself and got the same answer. It can be merged when you say so.
