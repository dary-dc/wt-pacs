# PLAN-PARITY-RUST-REVIEW: findings

Blind review of `claude/plan-parity-rust` `da79093cf` (PR 880), page `docs/native/evidence/plan-parity.md`, by a session that
wrote none of it. The three added gesture lists ride on `claude/plan-parity-rust-review` (from `da79093cf`), cases 17 to 19 of
`lab/plan-parity/gestures.json`.

## Theory for the three added cases, written before their run (2026-12-25 14:25 UTC)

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
