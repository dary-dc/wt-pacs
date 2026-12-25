state: done
started: 2026-12-25 15:31 UTC
heartbeat: 2026-12-25 15:38 UTC
by: xM9VDkH3
outputs: findings docs/queue/LIST-BOUNDED-THEORY-REVIEW/findings.md; claude/list-bounded 754de0bfb (PR 891) not merged; fix rows appended

## Plan

Decided: whether LIST-BOUNDED-THEORY's work (claude/list-bounded 754de0bfb, PR 891) holds; blind, I wrote none of it.
1. Each of the brief's six points re-read against `list-without-a-hold.md`'s rows (recompute JUMP/RETURN/SCROLL/BURST medians A, A*, L from the jsonl); any wrong is a blocker.
2. The corrections in place (`list-without-a-hold.md`, `protocol-metrics.md`): retracted claims corrected, not dropped; nothing claimed past the rows.
3. Defect 4 fix: read planner/lab_levers diff, rerun its tests, redo both mutants, check it changes only lab code.
4. `list-with-a-bound.md`: the theory's arithmetic recomputed; the bound read from what the server can read, no tuned number; protocol pre-registered before any counted run (commit order), arms at their best, deciding metrics only.
5. Gate (`--quick` if docker absent) on the branch; nothing outside the brief changed.
Ends with a findings file and, if no blocker, "ready to merge"; blockers append a fix row and its review.

## Resume

2026-12-25 15:35 UTC: 15:58 UTC: six points recomputed from unheld.jsonl (r40 JUMP 'halves' is A's drop visits: no-drop A 901/1038 vs I 899-901); bound's U=W-T drifts by cumulative header overhead (udp_tx counts whole QUIC packets); fix test + both mutants rerun, fail as claimed. Next: gate --quick on /tmp/wt-lb, findings at docs/queue/LIST-BOUNDED-THEORY-REVIEW/findings.md, fix rows.
2026-12-25 15:31 UTC: claimed. Next: the brief.

## Result

Done, two blockers; not merged. Reviewed `claude/list-bounded` 754de0bfb (PR 891) blind: findings in `docs/queue/LIST-BOUNDED-THEORY-REVIEW/findings.md`.
Rerun: every §1 median recomputes from `unheld.jsonl`; defect 4's refutation holds (the last want naming frame 18 left before it landed, none after); the walk fix's test passes and fails on both named mutants; series-server tests 419 passed with and without lab-levers; comment budget ok. Gate --quick stops at its WASM prerequisite (no wasm32 target; not installed); CI did not run.
B1: point 1's "I halves r40 JUMP" is the relay's drops split across visits: drop-free A 901 / 1 038 ms, I 899–901 (measured); §4's r40 JUMP prediction for L (wins ≈ 0.8) rests on it and should be a tie at best; r40 BURST's loss is the walk's copies (≈ 13 500 derived, 13 832 at the fix, against A's 13 966), r150's stands.
B2: the bound's U = W − udp_tx.bytes drifts: quinn counts whole datagrams, headers and every resend (read), and bbr-bound loses 5–6 % of datagrams (measured, bound.jsonl), so U goes below cwnd for good after a few MB (derived) and L and B become unbounded; the trial would race the unbounded list again.
Kept: points 2, 3, 5, 6; 4 as refuted. Minors m1–m3 (a stale fix description, an ambiguous refutation clause, advocates' texts not committed).
Appended: LIST-BOUNDED-THEORY-FIX and its review; LIST-BOUNDED-TRIAL now needs the fix's review.
For the owner: the list's first loss was mostly not the list's, as the row said, but "it halves the short link's jump" was luck in which runs dropped packets, and the new limit on how far the server runs ahead reads a counter that stops limiting after a few megabytes. Both get fixed on paper before the trial.
