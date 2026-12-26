state: done
started: 2026-12-26 20:16 UTC
heartbeat: 2026-12-26 20:21 UTC
by: DgMK2RkJ
outputs: claude/work-ledger 7266ef4ac (findings); reviewed claude/list-small-jump 336701659, PR 1027

## Plan
Blind review (§Reviews of queue-measure-2026-12-22.md) of claude/list-small-jump 336701659, PR 1027, the row's own commits aedff3378..336701659.
Decided: ready to merge into claude/list-bounded, or fix rows. Checks, in order:
1. The page's §1/§2 (15b75448a) and §3 predictions (87cb6748a) pushed before the first counted rows (41fd900b6, 2edd28dc7): git log order.
2. The rows are what the page says (arms, links, rounds, voids); the numbers recomputed from rows/small-jump-*.jsonl with jump_line.py and by an independent script.
3. Claims inside the fixtures (one container, headless Chromium, userspace relay; lab-only rank).
4. Code: lab_levers.rs Ranks::take and link.rs stamps read; server tests rerun; the rank test mutated (old rule restored) and fails; nothing outside the brief changed; simpler form looked for; the stamps off the product path.
5. PR base: what merging brings beyond the row (list-every-gesture's commits).
Findings to docs/queue/LIST-SMALL-JUMP-CAUSE-REVIEW/findings.md; blockers append a fix row and its review.

## Resume

2026-12-26 20:19 UTC: rows recomputed (all ratios and medians match); order page-before-rows held; tests built at 336701659. Next: cargo test lab_levers + mutant (old take), then findings.md (begin unexplained: no row appended; r150 extension after reading).
2026-12-26 20:16 UTC: claimed. Next: the brief.

## Result

done: ready to merge: `claude/list-small-jump`, `336701659` (PR 1027 into `claude/list-bounded`; not merged). Findings `docs/queue/LIST-SMALL-JUMP-CAUSE-REVIEW/findings.md`.
Checked: both pages pushed before their first counted rows (15b75448a 18:37 < 18:40 row; 87cb6748a 19:08 < 19:09 row); arms rotated each round; every median and ratio recomputed by an independent script equals the page's (r150 LR/LR-before 0.780, 0.677-0.930; r40 0.542, 0.480-0.702).
Code: server lib tests 234 pass; the old rank rule restored makes the renamed test fail; stamps lab-only; comment budget ok; merges cleanly into the base, line docs within size.
F1 (rule's action): the begin is 75-1 090 ms past the one way at r150 in every arm, today's included, unexplained: rows LIST-JUMP-BEGIN-CAUSE and its review appended (not before 12-26 21:00).
Minors for the gathering row: m1 the unplaced-frame branch untested (a mutant survives; a simpler form drops `unplaced`); m2 "ties today at r150" where the interval is 0.83-1.54; m3 the r150 extension was decided after its interval was read (the verdict does not move); m4 rows labelled `dbts_b1` for the synthetic series.
Not run: the gate past its prerequisites (no WASM toolchain here), CI (does not run into `claude/list-bounded`); PR 1027 also carries PR 951's commits.
No line doc changed: a review has no output branch of its own.
