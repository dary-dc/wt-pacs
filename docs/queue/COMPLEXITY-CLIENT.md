state: done
started: 2026-12-22 00:12 UTC
heartbeat: 2026-12-22 00:19 UTC
by: G2Pxx8sN
outputs: claude/work-ledger 7d3ea4345, docs/queue/COMPLEXITY-CLIENT/page.md, no PR

## Plan

Decided by the brief: a skeptic's page, no code edited, `docs/queue/COMPLEXITY-CLIENT/page.md` on this ledger branch.
Tree: `origin/claude/release-v0` at `aa8e4958e` ("the release's tip"); areas `client/viewer`, `client/view`,
`client/transport`, `client/contract`.
1. Read what is on file (paths inventory, product/lab page, COMPLEXITY-AUDIT-report, `docs/reviews/`) to repeat none of it.
2. List each mechanism in the four areas (caches, buffers, retries, fallbacks, options, state machines, messages, checks).
3. Per mechanism: lines (code and tests, by `wc`), states/options, defects from `git log` (fix commits touching it),
   benefit with its label and condition from `docs/` evidence; simplest replacement; cheapest settling experiment.
4. Order by cost over benefit; 15 rows in full, the rest one line each. Correctness/data-loss/security judged by the failure it stops.
Checked by: every number cites a file, commit or doc; nothing unsourced unlabelled.

## Resume

2026-12-22 00:15 UTC: 00:50 contract inventory in; transport and view+viewer inventories running; next: synthesize page.md on work-ledger
2026-12-22 00:13 UTC: 00:35 three read-only subagents inventory transport, view+viewer, contract at aa8e4958e; next: synthesize page.md (docs/queue/COMPLEXITY-CLIENT/page.md on work-ledger, worktree /tmp/wt-ledger)
2026-12-22 00:13 UTC: 00:25 plan pushed; on-file read (audit report, paths-inventory at claude/product-lab-boundary); next: mechanism inventory of the four areas at release-v0 aa8e4958e (worktree /tmp/rel), then page.md at docs/queue/COMPLEXITY-CLIENT/page.md on work-ledger
2026-12-22 00:12 UTC: claimed. Next: the brief.

## Result

Done: `docs/queue/COMPLEXITY-CLIENT/page.md` (work-ledger 7d3ea4345), read at `claude/release-v0` aa8e4958e; nothing built, run or edited.
15 rows in full, ranked cost over benefit; about 30 more in one line each, most of them "pays, proof on file".
Top of the list: the QUIC/WebSocket race (no caller: only the contract loads it); `startOnNeed` (off, its own run failed it);
the clock's three lab sources (theory only); the preset aliases and the `?view=` refusal; `PROGRESS_MS` (no number, caused a flake);
the 15 s per-ask waiter (mostly covered by the 3 s stall watch).
Larger, container-measured only, each with the experiment that would settle it: keep-ahead, the level delivery, `readMin`,
`recycleAtBytes` (decided kept), the two queues, `askDepth` 4, the 256 MiB window (labelled Assumed), the coded-frame cache,
and seven dispatch-rig clauses that duplicate `downloader.test.mjs`.
Found in passing: `docs/ARCHITECTURE.md:1812` says WASM `dialMs` is not built; `session.rs:32` has it (3fa735cb8).
Limits: no client number was measured on a phone link; defect counts are from commit messages, and the merges that re-imported the files hide older defects.
No line doc changed: the output is on the ledger, with no output branch.
Owner: decide what "significant" means (COMPLEXITY-SUMMARY's draft); COMPLEXITY-DEFENCE argues the other side next.
