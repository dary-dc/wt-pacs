state: started
started: 2026-12-22 00:11 UTC
heartbeat: 2026-12-22 00:16 UTC
by: DoKASMTQ
outputs: (none yet)

## Plan

Decides: which mechanisms in `deploy/`, `scripts/`, `.github/`, the gate and the image builds at `claude/release-v0`
`aa8e4958e` earn their cost. Reading only; no code edited, nothing deleted.
1. List every mechanism in the four areas (file by file at that tip), skipping what `docs/paths-inventory.md`,
   the product-and-lab page, `docs/queue/COMPLEXITY-AUDIT-report.md` and `docs/reviews/` already say, and citing them.
2. Per mechanism: what it does; cost (lines incl. tests, states, options, defects from `git log --grep` and fix commits);
   benefit (the failure it stops or the number, labelled measured/derived/theory/source, with its condition);
   simplest replacement and what is lost; the cheapest experiment where evidence is missing.
3. Correctness, data-loss and security guards judged by the failure they stop, never by speed.
4. Order by cost over benefit; at most 15 rows in full, the rest one line each; push the page
   `docs/queue/COMPLEXITY-BUILD/page.md` here as it grows. Checked by: every cost line recomputable by a command in the page.

## Resume

2026-12-22 00:16 UTC: 01:05 page.md pushed. Next: line doc update, then ledger.py done
2026-12-22 00:14 UTC: 00:45 gate-steps.tsv pushed (CI step times). Findings so far: perf-nightly times nothing since 11-04 (BRANCH frozen); io_uring deploy surface vs measured tie. Next: Containerfile wasm stage, image.yml dev image, write page.md
2026-12-22 00:12 UTC: 00:25 plan pushed; reading release-v0 aa8e4958e (worktree /tmp/wt-rel). Next: CI step times from gate run logs, then page.md
2026-12-22 00:11 UTC: claimed. Next: the brief.

## Result
