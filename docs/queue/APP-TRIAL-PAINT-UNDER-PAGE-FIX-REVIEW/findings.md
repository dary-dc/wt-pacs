# APP-TRIAL-PAINT-UNDER-PAGE-FIX-REVIEW: findings

Reviewed blind (2026-12-23): `claude/app-trial-paint-under-page` at `788531844` (draft PR 776 into
`claude/app-trial-no-socket`), against `APP-TRIAL-PAINT-UNDER-PAGE-REVIEW/findings.md` and the fix row's plan. Nothing merged.
Not rerun here: the iOS simulator job (this container is Linux). The CI run's artifact was read instead.

## Closed

* **B1.** `lab_lock_follows_root()` returns `[]` on the branch and on a scratch `--no-ff` merge onto
  `claude/app-trial-no-socket` (no conflict). `lab/Cargo.lock` changes only the 14 crates the finding named, to the root's
  versions (wgpu and its crates 30.0.2 → 30.0.1, indexmap 2.15.0 → 2.14.2, allocator-api2 0.2.22 → 0.2.21,
  android_system_properties 0.1.7 → 0.1.6, litrs 1.1.0 → 1.0.1). No manifest changed. `cargo metadata --locked` on
  `lab/` resolves. `cargo tree --locked -i wgpu --target aarch64-apple-ios-sim` gives `wgpu v30.0.1` under `app-painter`.
  The counted run's commit `129122e24` contains `f4cc6a0aa`.
* **M1.** Check 2 now holds `SCROLLED = 12 * 16 // 8`. Check 3 holds `⌊2·count/3⌋` before the return and 1 after it.
  Mutants redone here on a copy of a run-51441785520 row (`verdict_mutants.py`): an empty scroll and a scroll of 23 fail
  check 2; a jump to 5, and return jumps to 37 and to 2, fail check 3; a show answered "away" fails check 7; two repaints
  fail checks 6 and 7. The unchanged row passes.
* **M2.** The artifact `paint-under-page-ios` (id 17711754032, run 51441785520, push, success, head `129122e24`) holds
  40 PNGs: 20 screens and 20 read-backs. Its `rows.jsonl` and `verdict.json` are `cmp`-identical to the committed ones.
  The branch's `under_verdict.py` run over a copy writes a `verdict.json` byte-identical to the run's.
* **Checks 4 and 5 recomputed** independently (`picture_checks.py`: PIL and numpy, every pixel, where the verdict samples
  every second one). Every trial and drop visit has picture-through 1.00000 with a largest difference of 0. The opaque
  mutant gives 0.00000 and 255. Controls drawn: slider 0.139–0.142, button 0.096–0.097, number 0.062–0.073. The
  verdict's are 0.139–0.141, 0.088 and 0.063–0.072. Each recomputed share is ≥ 0.05, so check 5 has the same outcome;
  the button differs only by the sampling. The read-backs are not blank: 255–256 colours, with σ ≈ 104. *Before* and
  *return* differ on 50.6 % of the pixels.
* **M3, M4, m1–m3** corrected in place, and the protocol is unchanged: above *Results*, the page is identical to
  `9f3996188`. The counts are 352 = 266 + 14 + 72, a 12-line header, and 1749 = 1136 + 422 + 191, each recomputed by
  `wc -l`; `reference.js` is imported by `controller.js:505`. Check 7 and the verdict now say only that one exact
  repaint was shown on return and that nothing was asked while away. Drop mutant: 17/25, 18/27 (18.6) and 18/26, 19/28
  (26.2), as the page says.
* **Nothing else changed.** Since `b4c042aba` the diff touches `lab/Cargo.lock`, `under.sh` (3 lines removed),
  `under_verdict.py`, the evidence page, its run folder and the line doc. `comment_budget.sh` ok. `docs/lines/native.md`
  is 11 184 bytes on the merged tree. `release.md` is 12 676 bytes, already over on the parent.

## Minor

* m1: `under.sh` builds the app without `--locked`. Nothing to do for this result: `--locked` resolves to the same lock,
  and the gate's drift step guards the lock.

## Not run here

* `scripts/gate.sh --quick --no-browser` on the merged tree stops at its prerequisites: there is no
  `transport_wasm_bg.wasm`. `cargo-audit` is absent, and CI runs no gate on this branch or its PR's base. The commits
  after the run (`788531844`) are docs and rows only.

Verdict: no blocker. **ready to merge: claude/app-trial-paint-under-page, 788531844** (into `claude/app-trial-no-socket`,
at the owner's word). No fix rows.
