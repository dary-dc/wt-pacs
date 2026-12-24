# MEMORY-BUDGET-FROM-DEVICE-FIX-REVIEW: findings (2026-12-24)

Blind review of `claude/memory-budget-from-device` at `acc6f2a7b` (draft PR 820 into `claude/release-v0`) against the brief
(B1 closed, each number recomputed, nothing else changed) and B1, m1-m4 of `MEMORY-BUDGET-FROM-DEVICE-REVIEW/findings.md`.
Reviewer wrote none of the work. A design, docs only: nothing to rerun or mutate.

## Scope

`git diff --stat 74254bdf1 acc6f2a7b`: the evidence page, `docs/native/design.md` Open 6, `docs/lines/native.md`; no code.
`claude/release-v0` is still at `c5089e005`, the branch's base, so the merge is a fast-forward: `docs/lines/native.md` 11 649
bytes (limit 12 288); `scripts/check_links.py` 3 unresolved at base and tip, the same 3. No queue, campaign or lever name in
the added lines (the removed "this queue's file" was one).

## B1, recomputed from the code at the tip (*derived*; the native code is unchanged since `c5089e005`)

Inputs: `window.rs` `--budget` `64 << 20`, `--credits` 4, N = `min(3, cores)`; jobs and decoded channels `a.credits`;
`transport.rs` `Windows::default` 6 / 15 MiB; `view.rs` `decoders`: a credit reserved, then a job taken and held while it
decodes (so K + N coded frames); `decode.rs` `payload` collects `out: Vec<i32>` of n samples beside the scratch, `copies()`
= 1 + av1. `dbts_b_max` 3328 × 4096, 10 of 16 bits (`docs/FIXTURES.md`), so P = 13 631 488, s = 26.0 MiB, 4P = 52.0 MiB;
painter 26 + 2560 × 1600 × 4 × 3 = 26 + 46.9 = 73 MiB.

* (a) AV1 copy: N × 4P = 156 MiB, in §2's table, §3's `U` as `d·N·4P`, the floor as `d·4P`. Right.
* (b) floor 15 + 52 + 26 + 73 + 208 = 374 MiB; on AV1 + 52 = 426 MiB; coded frames: T's one + 2c = three. Right.
* (c) coded frames (K + N) = 7, eight with T's. Right.
* Moved with them: exact 15 + 156 + 104 + 73 + 64 = 412 ("some 410"), 64 / 412 = 0.155 ("a sixth"); AV1 412 + 156 = 568
  ("some 570"), 64 / 568 = 0.113 ("a ninth"); rule 5: one decoder frees 4P = 2s, on AV1 8P = 4s ("two frames' worth, four
  on AV1"); "What it removes" 156 MiB. All right.

## Minors m1-m4: each taken in a line

m1 rule 3 (a fetch without `--cache`); m2 "freed once its cache write ends"; m3 iOS's share set apart, an arm in §5;
m4 Open 6 lists the three options with what theory predicts.

## New minor (none blocks; gathered as the file's rules say)

* **n1.** §7's bold recommendation still says "at the cost of re-decoding frames it let go", which m1's fix makes true only
  with `--cache`; at the default it is a fetch. One clause.

## Verdict

B1 closed; every number on the page recomputed from the code and agrees; nothing outside the brief changed. No blocker.
Ready to merge: `claude/memory-budget-from-device`, `acc6f2a7b`. Not merged (the row's output).
