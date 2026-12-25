state: done
started: 2026-12-25 13:54 UTC
heartbeat: 2026-12-25 14:00 UTC
by: mkRTj5yJ
outputs: docs/queue/APP-DOCS-GATHER-REVIEW/findings.md on claude/work-ledger; reviewed claude/app-docs-gather 71a22ae33, PR 877; fix rows appended

## Resume

2026-12-25 14:00 UTC: 14:03 UTC: findings pushed (B1 personal-path step red on the merged tree, m1 838 listed as replaced), APP-DOCS-GATHER-FIX and its review appended; next: ledger.py done --state done
2026-12-25 13:56 UTC: 14:08 UTC: merges read against parents (only conflict files and the declared origin hold-out differ from a mechanical merge); replaced PRs' heads all ancestors, nothing lost but the declared origin change; workflows push-only to own branches; next: scratch merge onto release 851d5130c, links, gate
2026-12-25 13:55 UTC: 13:58 UTC: each merge's 2nd parent = its reviewed commit; nothing under client/server/ingest vs 2b7610d05; next: the conflict resolutions, the held-out origin change, pages' numbers, replaced PRs by content, links, workflows, gate
2026-12-25 13:54 UTC: claimed. Next: the brief.

## Result

Done, one blocker: not ready to merge. Reviewed `claude/app-docs-gather` `71a22ae33` (PR 877), blind: `docs/queue/APP-DOCS-GATHER-REVIEW/findings.md`.
Merges (*measured*, `git merge-tree` against each merge): the six second parents are the named reviewed commits; each merge differs from the mechanical one only in its conflict files and the declared origin hold-out. Nothing under `client/`, `server/` or `ingest/` changes.
Pages: every file is byte-equal to one reviewed commit's version, except the line doc, `docs/app/README.md`, `MainActivity.kt` (clean merges, read against both sides) and the two scripts (the union, `bash -n` clean). So no page's number moves.
Replaced PRs, by content: all 15 heads are ancestors of the gather. Nothing they changed is lost but 838's held-out origin listing. The nine workflows run only on a push to their own branch, `contents: read`, actions pinned. Links: only the release's own 3 unresolved.
It merges cleanly onto the release's new tip `851d5130c` (scratch, not pushed).
B1: on that merged tree, the gate's personal-path step exits 1: 31 hits, the macOS runner's home in raw probe logs from `claude/app-features-by-route`. The release alone passes it.
m1: the PR lists 838 as replaced, though its origin change is in no PR into the release.
APP-DOCS-GATHER-FIX and its review are appended. The gate stops at its prerequisites here (no WASM client built), so its repo steps were run by hand: `repo-steps.log`. CI did not run on `71a22ae33`. The line doc is left to the fix row, on the branch it owns.
For the owner: the gathering is right. It holds exactly the reviewed app pages, with no product code, and nothing was lost. One thing stops it: some copied test logs spell out the build machine's home folder, and the release's own check refuses that. It is a one-commit fix (the release fixed the same case the same way). Also keep PR 838 open until its origin change has its own way into the release.
