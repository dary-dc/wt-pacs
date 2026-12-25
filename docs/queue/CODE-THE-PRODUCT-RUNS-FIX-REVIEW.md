state: done
started: 2026-12-25 04:50 UTC
heartbeat: 2026-12-25 04:52 UTC
by: bFR4XpwG
outputs: claude/code-the-product-runs, 62bb787a5, PR 858 (reviewed, not merged); docs/queue/CODE-THE-PRODUCT-RUNS-FIX-REVIEW/findings.md

## Resume

2026-12-25 04:51 UTC: B1 holds: repro's return i*2 unrun under the fixed preload (old: run); committed cache.js 80/91, viewer.js 411/429; test passes, 3 mutants killed. Next: guard red on a dead owner, M2 forms, gate steps, findings in docs/queue/CODE-THE-PRODUCT-RUNS-FIX-REVIEW/.
2026-12-25 04:50 UTC: claimed. Next: the brief.

## Result

done 12-25: no blocker; ready to merge: `claude/code-the-product-runs`, `62bb787a5` (PR 858, draft into `claude/release-v0`); not merged.
B1 (measured): the review's repro under the fixed preload reports `return i * 2` not run (one key, `remember` never run); under `b1caadc78` it was run, on a second key (m1). The preload's test passes and fails on three mutants (no subtraction, no unrun function, a key not the length).
Rows (read, summed): `cache.js` 80 of 91, `viewer.js` 411 of 429 in `page-both.tsv` (each was 100 % with functions never run); total 4 060 as the page says. The visits were not rerun here.
B2, M2 (measured): the guard red on a dead owner, green as committed, the mutant (owners file counted) passes it; `WTPACS_READ_PATH`, `networkChange`, `readMin` each red unowned; the `cfg.x` and `x: undefined` mutants let their case through.
Nothing outside the findings changed (no `client/`, `server/`, `deploy/` file). Gate stops at its prerequisites (no WASM client); by hand green but `check_links.py`'s three links, the same as `claude/release-v0`. CI did not run.
Minors for the coordinator: LAB-FLAGS-OWNED's and UNCALLED-CODE's briefs do not name the settings their owners lines now give them; M4 (`--advise-tile-names`, PR 648's run with no row) still open. `docs/queue/CODE-THE-PRODUCT-RUNS-FIX-REVIEW/findings.md`.
For the owner: the corrected coverage tool now counts only lines that really ran, and the build check now really checks who owns each unused setting. Both checked by breaking them on purpose. Nothing for you to decide here; the branch is ready to merge when you choose.
