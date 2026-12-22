state: started
started: 2026-12-22 00:11 UTC
heartbeat: 2026-12-22 00:26 UTC
by: DAUvuEse
outputs: claude/work-ledger, docs/queue/COMPLEXITY-DECODE/page.md, no PR

## Plan

Decides: which mechanisms in decode, paint, the workers and the frame memory earn their cost (skeptic's page; no code change).
1. Pin the release tip (`claude/release-v0` aa8e4958e); list mechanisms from the code, not from the inventories.
2. Read what is on file (`docs/paths-inventory.md`, product/lab page, `docs/queue/COMPLEXITY-AUDIT-report.md`, `docs/reviews/`) to repeat none of it.
3. Per mechanism: what it does; cost (lines incl. tests via wc, states/options, defects via `git log -S`/`--grep`);
   benefit from `docs/**/evidence` with its label and condition; simplest replacement; cheapest experiment.
4. Order by cost over benefit; 15 rows in full, the rest one line; correctness/data-loss/security judged by the failure stopped.
5. Push `docs/queue/COMPLEXITY-DECODE/page.md` on `claude/work-ledger`; checked by re-running every line count and git query quoted.

## Resume

2026-12-22 00:26 UTC: page pushed (docs/queue/COMPLEXITY-DECODE/page.md); next: line doc, then ledger.py done
2026-12-22 00:21 UTC: two of three evidence reads in (pool/exactness, AV1), spot-checked; waiting on HTJ2K/paint/view worker; then write page.md
2026-12-22 00:14 UTC: mechanisms listed (about 30); three read-only evidence reads running (pool/exactness, AV1, HTJ2K/paint/view worker); next: write docs/queue/COMPLEXITY-DECODE/page.md
2026-12-22 00:13 UTC: plan pushed (ef2471873); reading code at claude/release-v0 aa8e4958e (work tree /tmp/rel); next: evidence per mechanism, then docs/queue/COMPLEXITY-DECODE/page.md on claude/work-ledger
2026-12-22 00:11 UTC: claimed. Next: the brief.

## Result
