state: done
started: 2026-12-22 17:21 UTC
heartbeat: 2026-12-22 17:22 UTC
by: eNcHFGsg
outputs: docs/queue/SENT-BYTES-PAGE-FIX-REVIEW/findings.md; ready to merge claude/sent-bytes ff95d10b7, PR 633

## Plan

Decided: blind review of `claude/sent-bytes` from `79fb22b18` (SENT-BYTES-REVIEW's read) to the fix's tip, PR 633; nothing merged.
Checks, in order: (1) the diff touches only the page, `design.md`, `checks.test.mjs` and the line doc; §1–§8 byte-identical;
(2) B1: the 40 ms counts recomputed by my own script from `lab/htj2k-transports/rows/counted/c40-run-*.jsonl` and compared
with `design.md` and §9; (3) M1, m1–m5 read against the findings' words, m1/m4 figures recomputed from the sent-bytes rows;
(4) m6: the test run, the `lost` term dropped and the test seen failing, other mutants of the same line; (5) comment budget.
Ends "ready to merge: claude/sent-bytes, <commit>" or appends fix rows.

## Resume

2026-12-22 17:22 UTC: findings pushed (docs/queue/SENT-BYTES-PAGE-FIX-REVIEW/findings.md): all closed, ready to merge ff95d10b7; next: ledger done
2026-12-22 17:21 UTC: claimed. Next: the brief.

## Result

Done. Ready to merge: `claude/sent-bytes`, `ff95d10b7` (PR 633, draft; not merged here). Blind; findings in `docs/queue/SENT-BYTES-PAGE-FIX-REVIEW/findings.md`.
* Nothing else changed: 3 commits, 4 files (the page, `design.md`, `checks.test.mjs`, the line doc); §1–§8 untouched; no product code; comment budget ok.
* B1 closed. 40 ms counts recomputed by my own script from `lab/htj2k-transports/rows/counted/c40-run-*.jsonl` (plain, offered ÷ crossed toward the client): WT 6/20 max 2.00, WT′ 5/20 2.09, H3 4/20 2.06, WS and H2 0/20; as `design.md` and §9's correction print.
* M1 closed (P7 refuted, favourably). m1 (0.0846) and m4 (59.5 / 38.9 / 20.4 Mbit/s, WT plain) recomputed from the rows; m2, m3, m5 worded as asked.
* m6 closed: 24 pass; the `lost` term dropped (and × 0) fails only the new test; an equivalent rewrite passes.
* Nits, no fix row (wording, no cost to reader, server or network): n1 the c40 ratios are packet counts (those rows carry no bytes), unsaid; n2 "a quarter to a third" is 4–6 of 20, a fifth to under a third; n3 m4's rates don't name the arm.
* Fixtures: committed rows only (runners, 20 Mbit/s, 150 ms and 40 ms forms, no random loss, `dbts_b1`); no run. Gate not run (container lacks the WASM package); no product code changed.
* Line doc on `claude/sent-bytes` not edited (not this row's branch); its "correction's review owed" is closed by this result.
For the owner, plainly: the corrected page now tells the truth about 40 ms — about one in four or five fast-link QUIC loads still sends twice what it needs — and nothing else moved. It can be merged when you choose.
