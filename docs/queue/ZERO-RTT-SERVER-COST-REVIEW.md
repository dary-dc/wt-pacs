state: started
started: 2026-12-25 02:25 UTC
heartbeat: 2026-12-25 02:31 UTC
by: BxHb9S8T
outputs: (none yet)

## Plan

Decided: whether PR 857 (`claude/zero-rtt-server-cost` at `3fc01819f`) and its page stand; blind, nothing merged.
Simplest first: (1) replay: read `server.rs`'s early-data gate (which messages may arrive before the handshake, what refuses the rest), its test, and mutate it; check the page's replay bounds against quinn's/rustls's sources quoted verbatim (anti-amplification, token IP binding, ticket reuse window); (2) "tokens alone give it": reread the rows, recompute the counts by `zero_rtt_summary.py` from `rows.jsonl`, check the arm `base+3` against base on the crowded and returning cells, and whether the page's claim stays in its fixtures; (3) protocol pushed before the first counted run (`d75905378` before the rows' commit); arms built from the commits they name; (4) the five tests rerun and two mutants redone; (5) simpler form looked for, nothing outside the brief changed.
Ruled out: a new counted run unless a recomputation fails (then a bounded rerun of the cell in question).
Checked by: the server tests on the branch, the mutants, the recomputed table. Ends "ready to merge: branch, commit" or fix rows with their reviews, findings in `docs/queue/ZERO-RTT-SERVER-COST-REVIEW/findings.md`.

## Resume

2026-12-25 02:31 UTC: 2026-12-25 03:05 UTC: 5 tests rerun green at 3fc01819f; table recomputed (matches); protocol d75905378 before run; mutants pushed (B survives: only the first 0-RTT message gated). Next: findings.md, fix rows appended to docs/queue-measure-2026-12-22.md, done
2026-12-25 02:25 UTC: claimed. Next: the brief.

## Result
