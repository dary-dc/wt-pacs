state: done
started: 2026-12-22 19:23 UTC
heartbeat: 2026-12-22 19:26 UTC
by: jkBexJMm
outputs: docs/queue/SENT-BYTES-FIX-TEST-REVIEW/findings.md (216439b0e); reviewed claude/sent-bytes-fix 56e6a4ddd, PR 658; not merged

## Plan

Decided: a blind code review of `claude/sent-bytes-fix` from 1ccc0726a (the reviewed tip) to the row's 56e6a4ddd; nothing merged (brief).
1. Scope: `git diff 1ccc0726a 56e6a4ddd --stat`: only `delivered_window.rs`'s tests, `docs/transport/design.md`, the page's §9, line doc.
2. B1, m1: the two new tests read against the claim; rerun; each mutant redone one at a time (max→min, last round, floor removed) plus the earlier survivors' table.
3. m3–m5: the wording against the findings and the page's table (recompute 1795/870 etc.).
4. `cargo test -p series-server`, `comment_budget.sh`; gate as far as the container allows.
5. Simpler form looked for. Ends "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-22 19:25 UTC: 19:40 tests green (5), seven mutants redone, all killed; next: m3-m5 wording vs page table, full cargo test, comment_budget, result
2026-12-22 19:23 UTC: 19:30 plan pushed d020a75b1; diff 1ccc0726a..56e6a4ddd read (tests + wording only); next: cargo test, mutants one at a time on delivered_window.rs
2026-12-22 19:23 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: `claude/sent-bytes-fix`, `56e6a4ddd` (PR 658, into `claude/sent-bytes`; m6: a full gate on the merged tree first).
Scope: 1ccc0726a..56e6a4ddd changes two tests in `delivered_window.rs` (no code line), one clause of `docs/transport/design.md`'s bbr item, two sentences of the page's §9, the line doc's PR 658 row. Nothing else.
B1 closed: `a_smaller_round_leaves_the_best` (100 then 50 packets inside the ten: window 200 packets). m1 closed: `one_packet_delivered_gives_the_floor`.
Mutants redone here, one at a time: max → min and the last round, killed by the B1 test; the floor removed, killed by the m1 test; the four killed before (gain 2.5, app-limited counted, no pop_front, cap ignored) still killed.
m3–m5 recomputed from the page's table (derived): CPU 2.06/1.99 × `bbr-delivered`'s, 4.03/3.46 × `bbr-bound`'s; 6 points = 10 % of 0.60; "none of 20 visits per form" matches the 0 overflow counts. Right.
`cargo test -p series-server` green (172 + 8 + 1 + 5); `comment_budget.sh` ok. Fixture: this cloud container. Not run: `scripts/gate.sh` stops at its WASM prerequisite (gate.log); no CI check on `56e6a4ddd`.
Line doc not edited: `claude/sent-bytes-fix` is the fix row's branch; its PR 658 row still says "its fix review owed" (the merge updates it).
Findings: `docs/queue/SENT-BYTES-FIX-TEST-REVIEW/findings.md`.
For the owner: the earlier review found one test that did not check what its name claimed; the two new tests do, and each fails when the code is deliberately broken in the way it guards. The three reworded sentences now match the measured table. Nothing blocks the merge but a full gate run on the merged tree.
