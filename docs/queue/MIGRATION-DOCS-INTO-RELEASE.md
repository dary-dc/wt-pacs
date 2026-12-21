state: blocked
started: 2026-12-21 19:04 UTC
heartbeat: 2026-12-21 19:11 UTC
by: LSCU1hQm
outputs: claude/migration-docs 1c0607a36, PR 592 (draft into claude/release-v0, not merged)

## Resume

2026-12-21 19:11 UTC: CI does not run on a PR into claude/release-v0 (gate.yml: push to release-*, PRs into main etc.); running scripts/gate.sh --quick --no-browser on 1c0607a36; next: done --state blocked --leave-waiting with the result
2026-12-21 19:06 UTC: PR 592 (claude/migration-docs 1c0607a36): 4 of 8 merged, line doc updated; next: read CI on 1c0607a36, then done --state blocked --leave-waiting (migration-official's code conflict in lab/server-telemetry/src/path.rs)
2026-12-21 19:05 UTC: 4 of 8 merged on claude/migration-docs e9aeee597 (app-shell-options, app-shell-probe-theory, native-migration-theory, migrating-client-design); migration-official conflicts in code (lab/server-telemetry/src/path.rs), so it and the 3 branches built on it are not merged; next: check_links 5 vs 3, then gate, PR
2026-12-21 19:04 UTC: claimed. Next: the brief.

## Result

Blocked 2026-12-21: four of the eight study branches merged; `claude/migration-official` conflicts in code, which the brief makes a blocker.
`claude/migration-docs` from `claude/release-v0` `aa8e4958e`, tip `1c0607a36`, draft PR 592 into `claude/release-v0`, not merged.
Merged `--no-ff`, each with its last review done and no blocker: `claude/app-shell-options` 5e7b8c6dd (PR 575), `claude/app-shell-probe-theory` fc261c2eb (PR 581), `claude/native-migration-theory` 18a08d1a4 (PR 582), `claude/migrating-client-design` d8c27147e (PR 587; its commits from the head-to-head protocol's rows reviewed too).
One docs conflict, `docs/lines/native.md` line 3: both sides kept. Nothing outside `docs/` changed against the release; no study's content edited.
Not merged: `claude/migration-official` 265ba3a7b (last review MIGRATION-PHONE-CELL-FIX-2-REVIEW, no blocker) conflicts in `lab/server-telemetry/src/path.rs`: the release's simplified sampler (`sample(&ConnectionStats, closed)`, `sent_bytes`, `closed`) against the branch's client address per row (`sample(&PathStats, remote)`, tested by `29ed6b663`). It also conflicts in `docs/transport/design.md` and `docs/lines/codecs.md` (documents, resolvable). `claude/migration-by-platform` (PR 577), `claude/network-change-theory` (PR 576) and `claude/migration-mechanics` (PR 579) contain it and add documents only, so they wait with it.
check_links: 3 unresolved on the release, 5 on PR 592; the two new are `lab/switch-client/`, named by `native-migration.md` and the native line doc, which lives on `claude/native-migration-cli` (PR 585). The study's own review counted the same 5. Not edited (rules out editing a study).
Gate: not run; this container lacks the WASM client build the gate's prerequisites ask for, and CI runs no gate on a PR into `claude/release-v0` (it runs on the push after the review merges), so the merging review reads it.
Owner decision: (a) a code row ports the client's address per path row onto the release's sampler (with its test), then the four branches merge; or (b) merge the three documents-only studies without `claude/migration-official`'s lab tool, by cherry-picking their own commits; or (c) take the release's sampler and drop the tool. And whether `lab/switch-client/` (PR 585) lands before the review merges PR 592.
In plain words: half the migration write-ups now sit on the release branch, ready for review. The other half came from an older branch whose measurement tool changed in a way that clashes with the release's own rewrite of that tool; joining them means writing code, which this job may not do, so you choose how.
