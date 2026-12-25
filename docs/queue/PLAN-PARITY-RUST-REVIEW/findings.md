# PLAN-PARITY-RUST-REVIEW: findings

Blind review of `claude/plan-parity-rust` `da79093cf` (PR 880), page `docs/native/evidence/plan-parity.md`, by a session that
wrote none of it. The three added gesture lists ride on `claude/plan-parity-rust-review` (from `da79093cf`), cases 17 to 19 of
`lab/plan-parity/gestures.json`.

## Theory for the three added cases, written before their run (2026-12-25 14:03 UTC, pushed `88768fb73`)

*Theory*, read from `client/view/controller.js` `show`/`wantOrder`, `store.js` `#farthest` and `client/native/src/view.rs`
`Store::want`/`put` at `2b7610d05`; defaults as the rig's (60 frames, window 16, depth 4, 10 ms).

* **R1, a jump during a lost link** (scroll 0 to 8, link lost at 700, jump to 45 at 800, back at 1300). The browser's
  direction is set (+1) by the scroll and kept by the jump (same sign), so its order at 45 is the directional one; the
  Rust's is symmetric. Asked: the same up to the loss, differ from the first ask after the return. Shown: the same,
  45 painted at the same time in both (first ask after the return in both). Covered by "no reading direction" (jump
  mid-scroll, T6) and T8: the loss adds nothing of its own.
* **R2, fast scroll backward from the last frame** (jump to 59, then 40 steps of −1 every 5 ms, 40 ms arrivals). The
  browser's direction becomes −1 at the second step back. The Rust's tie rule puts the later frame first, which is
  *behind* a reader going down. Predicted: the browser paints more frames on the way than the Rust, the gap at least the
  forward case's 4. Covered by "no reading direction", with the tie rule as a sharper form of it.
* **R3, two slices compared, eight frames of memory** (jumps 10, 50, 10, 50, then two steps +1). Jumps alternate in
  sign, so the browser keeps no direction and its order is the rest order, the Rust's own; eviction picks the other
  slice's frames in both. Predicted: asked the same through the four jumps; the browser takes direction +1 at the first
  step after the last jump (a jump counts as a step of its sign), so asked differs from there; shown the same.
  Covered by the jump mid-scroll difference.

## What was checked (2026-12-25)

* **Page before the run.** Theory `3aaefc605` (13:46) precedes the rig and its rows `874caae98` (13:49); the rows are in
  a later commit than the theory, as the rule asks. No run log exists to show no run came earlier.
* **Rows reproduce.** Built here (`ingest/tools.sh` into scratch, `cargo build -p plan-parity`), at `da79093cf`'s plans:
  the 16 rig rows are byte for byte `rows.json`'s, and `wire.mjs --expect wire-rows.json` passes.
* **Numbers recomputed from the rows.** Counts asked in §3's table, all 16, match. Fast scroll: browser painted 0–23 and 40,
  the Rust 0–19 and 40 (the "4 of 24" of §4–§5 is 23 against 19 frames painted on the 39 passed, see m2).
  Past the last frame: browser shows 0, 1 after 59, the Rust stays at 59. Matches.
* **Mutants redone**, each reverted, the tree clean after: browser `AHEAD_PER_BEHIND` 3→2: 7 of the 16 red (+3 of
  the review's); Rust `put` evicting the later frame: 4 red; Rust `want` earlier first: 8 red; wire `inRun >` : 1 red;
  Rust `Asking` depth+1: 1 red; browser `at <= askDepth` in the regrouping: green, as the page says (not covered). All
  as the page states. Two of the review's: browser `#farthest` ignoring the want: 5 of the 16 red; browser turn rule
  off: 2 red (rock, little memory).
* **The re-statement.** `plan-probe`'s `step`/`arrive` match `window.rs` `Look::apply`, `Viewer::run` and `ask` line for
  line for the paths driven (no failed frame, no cine, a frame written at once): stated in the page's limits.
* **Arms at their best.** Same window and depth on both sides; neither handicapped by the rig. Nothing outside the
  brief changed (`lab/plan-parity/`, `lab/Cargo.toml`, the page, `design.md`'s one line, the line doc).
* **Simpler form.** One rig, one wire script, one probe of 111 lines; none simpler gives both lists.

## The three added cases (measured, rows `c4a6e888a`, page §6 on `claude/plan-parity-rust-review`)

* **R1** shown the same (45 at 1310 in both), asked different from index 16. Predicted "same up to the loss": *missed*,
  the 8-step scroll already reached past the symmetric window (as T3). Covered by no reading direction.
* **R2** browser 23 frames painted on the way down, Rust 19: the gap equals the forward case's 4. Predicted "at least 4,
  the tie rule sharper": the bound held, the sharper form is refuted. Covered.
* **R3** asked differs at 19, shown the same. Predicted "same through the jumps": *missed*: two jumps the same way
  (0→10→50) set the browser's direction, kept through the jumps back. Covered by no reading direction.
* **Do the differences found cover them?** Yes for what the rig runs: every difference in the three is the reading
  direction. Not for what the loss does past one dial (B1).

## Findings

* **B1 (blocker for the page's verdict list).** §1 T8 says "the planners do not see the link", and §3's lost-link row
  concludes "the loss adds nothing of its own". *Read* at `2b7610d05`: the browser's controller sees a loss its
  downloader could not mend: after six re-dials a second apart (`downloader.js` `deadlines`), `refused(i, reason, true)`
  asks the frames again a second later for as long as they are wanted (`controller.js` l. 471–484). The Rust window
  dials once when a session ends; a failed dial returns an error from `redialling` (`view.rs` l. 201), which ends the
  process (`window.rs` `on_thread`). A reader in a lift meets it. The rig's stand-in loses and restores the link itself,
  so neither path runs, and §4's price list lacks it. Fix: PLAN-PARITY-RUST-FIX.
* **m1.** The brief's gesture list names "a preset change"; the rig runs two presets from the open, no change mid-session.
  The Rust has no preset, so the case could not part further; say so in the page.
* **m2.** "4 of 24 frames" (§4, §5): the rows give 23 frames painted by the browser and 19 by the Rust on the 39 passed.
* **m3.** §4 "eviction ignores the want … no case parts on it alone": the browser's want-aware eviction shapes 5 of the
  16 cases' lists (mutant above), all with a direction set. "Alone" is right; say it moves the directional cases.
* **m4.** The browser counts a jump as a step of its sign (two jumps the same way set a direction, R3), and a wrap past
  the last frame as a step of −(n−1). T6's "the same from rest" holds for one jump. Reader-visible here: nothing.
* **Gate** on `claude/plan-parity-rust-review`: green at `a4bc1cbdb`, `gate.log` beside this file (`--quick --parts lab,native`;
  the product part needs `wasm-pack`, absent here; four lab checks skipped by name for missing tools). CI did not run.

Not ready to merge: B1 first (PLAN-PARITY-RUST-FIX, then its review).
