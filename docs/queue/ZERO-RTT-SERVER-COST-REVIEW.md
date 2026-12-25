state: done
started: 2026-12-25 02:25 UTC
heartbeat: 2026-12-25 02:32 UTC
by: BxHb9S8T
outputs: findings docs/queue/ZERO-RTT-SERVER-COST-REVIEW/ at 7d05b3d0e; PR 857 reviewed at 3fc01819f; fix row ZERO-RTT-SERVER-COST-FIX

## Plan

Decided: whether PR 857 (`claude/zero-rtt-server-cost` at `3fc01819f`) and its page stand; blind, nothing merged.
Simplest first: (1) replay: read `server.rs`'s early-data gate (which messages may arrive before the handshake, what refuses the rest), its test, and mutate it; check the page's replay bounds against quinn's/rustls's sources quoted verbatim (anti-amplification, token IP binding, ticket reuse window); (2) "tokens alone give it": reread the rows, recompute the counts by `zero_rtt_summary.py` from `rows.jsonl`, check the arm `base+3` against base on the crowded and returning cells, and whether the page's claim stays in its fixtures; (3) protocol pushed before the first counted run (`d75905378` before the rows' commit); arms built from the commits they name; (4) the five tests rerun and two mutants redone; (5) simpler form looked for, nothing outside the brief changed.
Ruled out: a new counted run unless a recomputation fails (then a bounded rerun of the cell in question).
Checked by: the server tests on the branch, the mutants, the recomputed table. Ends "ready to merge: branch, commit" or fix rows with their reviews, findings in `docs/queue/ZERO-RTT-SERVER-COST-REVIEW/findings.md`.

## Resume

2026-12-25 02:31 UTC: 2026-12-25 03:05 UTC: 5 tests rerun green at 3fc01819f; table recomputed (matches); protocol d75905378 before run; mutants pushed (B survives: only the first 0-RTT message gated). Next: findings.md, fix rows appended to docs/queue-measure-2026-12-22.md, done
2026-12-25 02:25 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/zero-rtt-server-cost` at `3fc01819f` (PR 857): not ready to merge; one code fix, three page fixes. Findings, sources quoted and mutants: `docs/queue/ZERO-RTT-SERVER-COST-REVIEW/findings.md`, `mutants.diff`.
Rerun: the five tests and the refusal's test green; the table recomputed from the 225 rows, identical; protocol `d75905378` pushed before the run, unchanged after.
Replay (source): a ticket resumes once (rustls `session_storage.take`, no early data with stateless tickets), a token once and only from its IP (quinn-proto `token.rs`); the page's bounds stand.
B1: the gate lifts when the handshake future resolves `false`, which quinn sends when the connection ends uncompleted, as a replay's always does (theory: harmless today, sends fail; the rule's purpose is later messages). Its test gates only the first early message: mutant B survived.
Tokens alone: confirmed, one round trip on a crowded server only (3.03 to 2.03), crowded by one address's half bound.
M1: changes 1 and 3 are endpoint-wide, not native-only: WebTransport's tickets allow early data and browsers get tokens (safe; the browser's gain not measured), against "WebTransport unchanged" and "none for a browser".
M2: 256 ticket places, two a handshake: a reader's gain lasts about 128 dials server-wide (derived), not in the verdict.
M3: the unresolved 262 kB `early` cell is a returning phone on a new address; owed before adoption.
Appended: ZERO-RTT-SERVER-COST-FIX and its review. CI did not run (no code pushed by this row).
For the owner: the measurements are right and the replay costs are bounded as claimed, and tokens alone do save a round trip on a busy server. The safety rule has one hole to close (a one-line change and a better test), and the page should say that the changes touch the browser path too and that, on a server with many readers, a reader's saved ticket lasts only about 128 other visits. Nothing is merged; whether to take 0-RTT stays yours, after the fix row.
