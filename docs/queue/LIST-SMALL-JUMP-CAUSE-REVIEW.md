state: started
started: 2026-12-26 20:16 UTC
heartbeat: 2026-12-26 20:19 UTC
by: DgMK2RkJ
outputs: (none yet)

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
