state: started
started: 2026-12-22 17:50 UTC
heartbeat: 2026-12-22 17:52 UTC
by: HMDFDEr5
outputs: (none yet)

## Plan

Decided: whether PR 646 (`claude/idle-decoders`, cf833b696) is ready to merge or needs fix rows. By §Reviews, blind:
(1) the page `docs/client/evidence/idle-decoders.md` pushed before the first counted row (git history of page vs rows);
(2) the 24 rows against the page's protocol (arms, order, seed, T, fixtures); (3) the numbers recomputed from the rows
independently of `summary.py`; (4) the verdict and plain prose inside the fixtures; (5) each arm at its best (today's
arm not handicapped by the harness, idle arm's T and restart path fair); (6) code: tests rerun, mutants redone, nothing
outside the brief changed, the simpler form looked for. Ends "ready to merge: branch, commit" or appends fix rows.

## Resume

2026-12-22 17:52 UTC: 18:05 UTC: measurement checked: page 116739af4 pushed 1 min before first row, harness unchanged after it, 24 rows recompute (seeded order matches), no misses. Next: code - tests rerun, mutants redone, a group continued after the pool ends (AV1 G 8), simpler form.
2026-12-22 17:50 UTC: claimed. Next: the brief.

## Result
