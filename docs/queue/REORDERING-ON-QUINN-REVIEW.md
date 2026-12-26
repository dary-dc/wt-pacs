state: started
started: 2026-12-26 04:58 UTC
heartbeat: 2026-12-26 04:59 UTC
by: A5FgSuYi
outputs: (none yet)

## Plan

Decided by §Reviews (blind; measurement checks) and the brief of REORDERING-ON-QUINN; not merged.
1. Pre-registration: the protocol commit 61407b5fc precedes the first counted row's commit; the protocol unchanged after it.
2. Rows: the committed rows.tsv/summary.raw match what the page's protocol says (arms, rounds, seeded interleave, misses).
3. Recompute every number in the page's results and Result line from the raw rows with an independent script.
4. Claims inside fixtures (lab relay, link parameters); theory/derived/measured labelled; sources quoted verbatim (spot-check against source).
5. Any arm below its best (e.g. Cubic's arms really Cubic; thresholds really applied); code: the two lab levers' tests rerun and mutated; nothing outside the brief changed (diff vs claude/release-v0); the simpler form.
6. Verdict: blockers append fix rows and their review; else "ready to merge: branch, commit". Findings in docs/queue/REORDERING-ON-QUINN-REVIEW/findings.md.

## Resume

2026-12-26 04:59 UTC: pre-registration checked (pushed 03:56:46, run 03:57); every median recomputed from rows.tsv; findings: BBR r2 sends 1.16x yet the verdict says costs nothing; p12 raises BBR's end RTT 95->139 ms at r2; P4 'within 3%' is 3.4%. Next: cargo test --features lab-levers lab_lever_loss_thresholds in /tmp/wt-rq/server, mutate, then findings file.
2026-12-26 04:58 UTC: claimed. Next: the brief.

## Result
