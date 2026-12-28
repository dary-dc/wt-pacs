state: done
started: 2026-12-28 00:00 UTC
heartbeat: 2026-12-28 00:04 UTC
by: 1fJSx7qv
outputs: ledger 83713ed6a3 (findings); reviewed claude/controllers-same-start 9e5fdd45a7, PR 1081

## Plan

Blind review of CONTROLLERS-SAME-START-FIX (PR 1081, `claude/controllers-same-start` at `9e5fdd45a7`, ledger `c4b418846e`).
1. CI read on the PR's tip: gate (product), gate (lab), gate-passed; the deploy job's red read again (flake or not, from its log and from a rerun's history only; no rerun asked).
2. B1: the README's ledger path, `check_links.py` run here on the tip.
3. m1: the no-verdict marks recomputed from the rows with the parent review's `recompute.py` plus a pair floor of 5; the mutant (floor 0) redone on `summary.py`.
4. The verdict (losses BB 8, B 11, C 24, C12 28) recomputed; m2–m4 read on the page against the rows; m5 read in the two docs.
5. Nothing outside the findings: `git diff b030766a5b 9e5fdd45a7 --stat` and the ledger diff of `c4b418846e`.
Ends "ready to merge: branch, commit" or fix rows; merges nothing.

## Resume

2026-12-28 00:01 UTC: m1 recomputed (no_verdict.py: 6 cells, same arms as summary; mutant floor 0: 0 marks, B 13), summary.py reproduces the committed summary; next: page diff c4b418846e, m5, CI read on PR 1081
2026-12-28 00:00 UTC: claimed. Next: the brief.

## Result

ready to merge: `claude/controllers-same-start`, `9e5fdd45a7` (PR 1081, draft into `claude/release-v0`). No blocker. Findings: `docs/queue/CONTROLLERS-SAME-START-FIX-REVIEW/findings.md` (ledger `83713ed6a3`).
CI on the tip (run 52188799048): gate (product), gate (lab), parts and gate-passed are green, with 0 links unresolved. deploy is red at `telemetry-check.mjs:90`: one scroll step's paint was not recorded within its 250 ms window. That job's inputs are untouched by the branch (its diff is `docs/` and `lab/controllers-same-start/` only). The same job passed on `b030766a5b`. Not rerun. Whether the check flakes is *not shown*. The check's timing is owed to the client line.
m1 (*measured*): the no-verdict marks were recomputed apart (`no_verdict.py`). There are 6 cells on `w4d` and `wifi`, the same arms as the summary's (the fix's "10" counts summary lines). `summary.py` reproduces the committed summary byte for byte. Mutant (pair floor 0) redone: 0 marks, B 13 lost.
The verdict is unchanged (*measured*): BB 8, B 11, C 24, C12 28 reads lost; `bbr-bound` then `bbr` go to the phone.
B1, m2–m5 held. Nothing outside the findings changed. The line doc is 12 240 bytes on a scratch merge.
Fixtures: one 4-core cloud container, a userspace relay at or under 35 Mbit/s, headless Chromium, one 16-frame synthetic series; no phone.
For the owner, in plain words: the fixes do what the first review asked, and the conclusion stands. The only red check measures a deploy's timing that this branch does not touch. The branch is ready to merge.
