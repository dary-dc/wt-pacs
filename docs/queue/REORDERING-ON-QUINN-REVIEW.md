state: done
started: 2026-12-26 04:58 UTC
heartbeat: 2026-12-26 05:02 UTC
by: A5FgSuYi
outputs: claude/work-ledger 3809444e0 (findings, fix rows); reviewed claude/reordering-on-quinn 140a087d9, PR 960, not merged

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

Done 2026-12-26. Blind review of `claude/reordering-on-quinn` 140a087d9, PR 960: two blockers, not merged; REORDERING-ON-QUINN-FIX and its review appended. Findings: `docs/queue/REORDERING-ON-QUINN-REVIEW/findings.md`.
Holds: the protocol was pushed (03:56:46 UTC, 61407b5fc) before the run (03:57) and unchanged after; 168 rows, 24 arms x 7 rounds as the page says; every median and ratio of §7 recomputed from rows.tsv; Cubic arms really Cubic, thresholds really reached quinn; the lever test passes and fails on three mutants; CI green on 140a087d9.
B1: the verdict and the plain prose say reordering costs BBR nothing at ±2 ms; the rows show it sends 1.16 datagrams per one needed (7 of 7 rounds), which a packet threshold of 12 brings to 1.01.
B2: the pre-registered end smoothed RTT is not reported; with a raised threshold BBR ends 40-60 ms higher on the reordering links (7 of 7 rounds, no overlap), so "at no cost measured" holds on clean and 1 % lossy links only.
Minors: P4's "within 3 %" is 3.4 %; design.md's time-threshold line holds for Cubic only.
The verdict "leave it, provisionally" stands; the fix is the page corrected from the committed rows, no rerun.
For the owner: the reordering study is sound and its numbers check out, and its advice (change nothing for now) stands. Two things it says are too kind: under light reordering our default controller wastes about a sixth more data, and the setting that cures the waste also lets the delay grow by about half a round trip on those links. The page will be corrected to say so before it is merged.
