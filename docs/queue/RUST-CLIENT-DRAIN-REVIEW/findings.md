# RUST-CLIENT-DRAIN-REVIEW: findings (2026-12-26, blind)

Reviewed: PR 967, `claude/rust-client-drain` at `5e5813c64` (into `claude/ring-fewer-notices` `483587898`, merges clean).

## Checked (each rerun or recomputed here)

* **Protocol before the counted run**: the page and its D1–D4 at `44884b245` (05:49 UTC); setup run 51905225097 started
  05:49:48 at that commit; counted run 51907504565 started 06:11:38 at `9f8380282`. The only change to the page between
  them is the setup section and the switch of the counted quantity to the server's lost packets (GRO batches), written
  before the counted run; D1–D4 unchanged (diff read).
- **One runner, interleaved**: the counted run's measuring job is the one `android` job (runner 1000012704, 06:22–06:39);
  the visits' `startedAt` order in each round equals its seeded `order` (5 rounds, all four arms each:
  `wt own-runtime until-empty quinn`, `until-empty quinn wt own-runtime`, `quinn until-empty own-runtime wt`,
  `until-empty own-runtime quinn wt`, `quinn until-empty own-runtime wt`). Rounds 3 and 5 share an order; `wt` is last in 3 of 5.
* **Rows recompute** from `losses.jsonl` (400 rows, 100 an arm): server's lost packets 8 057 / 35 392 / 31 781 / 41 998,
  ratios 4.39 / 3.94 / 5.21, stepped 28 / 65 / 51 / 74, sent a byte needed (sums) 1.11 / 1.44 / 1.40 / 1.52, carrier
  drops 1 540 / 1 368 / 1 829, wait medians 39.0 / 35.8 / 42.1, per-round table: all as the page states.
* **Arms took effect**: `quic-endpoint` in every `own-runtime` visit's samples (12–14) and no other; the carrier
  process is force-stopped per visit, so the global recv bound of `until-empty` cannot leak into a later arm.
* **Code**: final diff against the base is `losses.py`'s three sums and their test only; the carrier switch, quinn
  patch, `patch_crate.sh`, `android.sh` loop and workflow are gone (diffstat). Workflow at `9f8380282`: push to its
  branch only, `contents: read`, actions pinned. `losses_test.py` passes; 4 mutants redone (sum→max, drops→count,
  median→mean, lost summed over stepped asks only): each fails the new test.
* Comment budget ok; line docs within 12 288 B. Full gate not run: `--quick --no-browser` stops at its prerequisites
  (no built WASM client, `gate.log`); CI did not run on PR 967 (its base is not `claude/release-v0`).

## Blockers

None.

## Minors (a doc's wording; for the gathering row, no fix row)

* m1. The yardstick moved: `wt` lost 8 057 here against 2 975 in `asked-frame-steps.md`'s run 51887324138 (same visit,
  `bbr`, decode off), while `port`/`quinn` matched (35 392 vs 37 145). The page's "the gap is the one the brief starts
  from" is not so: the brief's gap was about 12×, this run's 4.4×. The verdict holds against either yardstick (2× of
  2 975 or of 8 057 is far under 31 781), but the page should say `wt` rose 2.7× and that the cause is not known.
* m2. "quinn's read bound for none" overreaches: two points were run (50 µs and 1 s); no bound between, such as
  Chromium's 2 ms / 32 packets the page quotes. Say "reading until empty makes it worse; no other bound tried".
* m3. `rust-client-drain.md:26` names `patches/quinn-0.11.11-recv-bound.patch` as a path; it is gone after the take-back,
  so `scripts/check_links.py` counts it unresolved (6, base 5; the step is already red on the base). Name it at `9f8380282`.
* m4. The page does not say where the host saturates (emulator on 4 processors, swiftshader); it gives the carrier's
  4–5 % over a visit, which is an average and not a burst's ceiling. The Result's "kept: losses.py's sums" removes
  nothing and does not say why not (it is an additive lab read the page uses: say so).

ready to merge: claude/rust-client-drain, 5e5813c64
