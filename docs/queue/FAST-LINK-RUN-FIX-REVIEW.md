state: done
started: 2026-12-23 01:29 UTC
heartbeat: 2026-12-23 01:35 UTC
by: DjR28n2g
outputs: docs/queue/FAST-LINK-RUN-FIX-REVIEW/findings.md at 4fc1b6bca; reviewed claude/fast-link-run 2d42a6871, PR 683; ready to merge

## Resume

2026-12-23 01:35 UTC: findings pushed (docs/queue/FAST-LINK-RUN-FIX-REVIEW/findings.md): no blocker, ready to merge claude/fast-link-run 2d42a6871; next: line doc, done
2026-12-23 01:32 UTC: regenerated summary/floors byte for byte; mode table recomputed (matches); 13 mutants: 11 killed, split250 equivalent, 300·40 modes untested; m5 killed. Next: page/design.md diff read, findings
2026-12-23 01:29 UTC: claimed; reviewing claude/fast-link-run 5ea67b6e7..2d42a6871 against FAST-LINK-RUN-REVIEW findings; next: regenerate, recompute modes, mutate tests
2026-12-23 01:29 UTC: claimed. Next: the brief.

## Result

Done, blind, of `claude/fast-link-run` at `2d42a6871` (draft PR 683, into `claude/fast-link-design`): **no blocker; ready to merge: `claude/fast-link-run`, `2d42a6871`** (not merged here). Findings: `docs/queue/FAST-LINK-RUN-FIX-REVIEW/findings.md`.
B1 closed: §7's mode table recomputed independently from the rows (`modes.py` here), all 14 rows match; the split is robust (fast F0 170–237 ms, slow 351–652). B2 closed: quinn-proto 0.11.19's BBR window quotes matched in the crate; floors.txt, §2's table and summary regenerate byte for byte; P2/P3 post hoc recomputed; 20 Mbit/s fit −2.83 % to +1.55 %. B3 closed: the Linux v6.8 quotes matched; drops called send batches. m1–m5 closed, each number recomputed.
Mutants: 14 of 16 killed, incl. `5ea67b6e7`'s summary.py and floors.py and m5's cell-less draw; split at 250 ms is equivalent on these rows; "modes at 1000 · 40 only" survives (n2).
Minors, none moves a verdict: n1 §7's "at 1000 · 150 no arm shows two starts" is too strong (WT′ one visit ~450 ms late, WS one ~1.2 s late, H3's F0 in three groups a round trip apart); n2 no test of 300 · 40's mode rows; n4 this branch's design.md §Decided still says quinn's default window is 12 000 B (for the coordinator); n5 "+1.6 %" is +1.55 %.
Not run: the full gate (stops at the missing WASM build, which needs an install); CI ran only the fast-link planner. The fast-link, floors, summary, ceiling steps and the comment budget pass. The transport line doc lives on the reviewed branch, not this row's, so it was not edited.
In plain words: the fix does what the review asked; I recomputed the two-start numbers from the raw rows and they match, the sources say what the page quotes, and the new tests catch what they were written for. The branch can be merged; five small wording/test points remain.
