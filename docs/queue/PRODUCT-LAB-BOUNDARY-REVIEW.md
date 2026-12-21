state: done
started: 2026-12-21 22:50 UTC
heartbeat: 2026-12-21 22:55 UTC
by: vxEtBbDj
outputs: findings on claude/work-ledger docs/queue/PRODUCT-LAB-BOUNDARY-REVIEW/; reviewed PR 598 e4c90544a, not merged

## Plan
Brief: the row line ("blind; its own sweep first, then each row re-read in the code; not merged") and §The seven reviews.
1. Own sweep at PR 598's base (`claude/release-v0` + `claude/paths-inventory`), before opening §Product and lab: Cargo
   features and members, product files that import/load/run `lab/`, lab fields compiled into the default build, `lab/`
   files importing product internals, candidates living in `lab/`. Pushed as `sweep.md` before reading the section.
2. Then read §Product and lab on `claude/product-lab-boundary`: each B-row re-read in the code (what crosses, image
   reach, what breaks, git evidence, the proposal's cost); rows my sweep found that it lacks; rows it has that I lack.
3. Checks redone, not read off: check_lab_absent.sh, check_telemetry_absent.sh, the `strings` claim if the container
   builds the default binary, the broken-lab-tools claim (B15), check_links.
4. Findings (blocker / major / minor / nit) in `docs/queue/PRODUCT-LAB-BOUNDARY-REVIEW/findings.md`; a blocker appends
   the FIX and FIX-REVIEW rows. Not merged either way. Rules out: changing the PR's branch.
Note: the claim printed nothing of the work; its status file's Result was read at the due check (not blind to it).

## Resume

2026-12-21 22:55 UTC: findings.md pushed: no blocker, M1 M2; next: line doc note, then done
2026-12-21 22:52 UTC: sweep.md pushed (15 crossings, S1-S15); check_lab_absent + telemetry_absent running at e4c90544a in /tmp/claude-0/pr; next: read §Product and lab, compare, re-read each row
2026-12-21 22:50 UTC: plan pushed; next: own sweep at the release tip + paths-inventory
2026-12-21 22:50 UTC: claimed. Next: the brief.

## Result

Done, no blocker; not merged (the row's line). PR 598 (`claude/product-lab-boundary` e4c90544a) read blind: own sweep first (`docs/queue/PRODUCT-LAB-BOUNDARY-REVIEW/sweep.md`), then each of B1-B16 re-read in the code. Findings: `docs/queue/PRODUCT-LAB-BOUNDARY-REVIEW/findings.md`.
Redone, measured: check_lab_absent.sh OK; check_telemetry_absent.sh OK; `strings` finds the three names B5/B6 state; the dev-feature server builds; B15's broken imports fail as stated; B6's patch is in every build; B13's import confirmed.
Second search: re-found every row but B10 and B13 (B13's path is built as "lab" / "host", never written `lab/`).
M1: B1's evidence names the wrong commit. The release side of today's clash is `d8c177f07` (12-09, a lab-host change to the sampler and server.rs), not V0-SIMPLIFY-SERVER `a7a6e2d02`, which does not touch the crate. Both sides were lab instruments.
M2: the proposed gate grep for `lab/` paths would pass on B13's import, so it cannot hold that crossing as written.
m1: with the full history (8 848 commits, not 1 156), B7's cost happened once (`2a36c526e`, a closed arm's patch re-ported in a product change) and B6's patch rode a security upgrade (`3828400d4`). m2: B7's patch count. m3: two quotes not verbatim. m4: the server's banner, read by lab tools, has no row. n1-n3: small counts.
Fixtures: none; one tree, text search and the existing checks. No line doc edited: the line doc sits on the reviewed branch, which is not this session's to push.
In plain words: the inventory is sound and its proposals stand. Fix two things before the owner reads it. The clash it cites came from a lab measurement change, not a product rewrite. And the gate search it proposes would miss the deploy agent's import, because that import builds the path without ever writing "lab/".
Owner decision: none new; correct M1 and M2 (a few sentences in §Product and lab) before reading B1 and the gate check.
