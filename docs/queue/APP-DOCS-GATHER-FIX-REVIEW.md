state: done
started: 2026-12-25 14:11 UTC
heartbeat: 2026-12-25 14:13 UTC
by: 3ScQm1ia
outputs: claude/work-ledger docs/queue/APP-DOCS-GATHER-FIX-REVIEW/; reviewed claude/app-docs-gather aa62b4f8d, PR 877

## Plan

Decided: whether `aa62b4f8d` closes B1 and m1 and nothing else, so `claude/app-docs-gather` can merge. Checks, simplest first:
(1) `git diff 15f..aa62b4f8d --stat` against the fix's parent: only the probe logs and `docs/lines/app.md`;
(2) `git diff --word-diff` on the logs: every change `/Users/runner/` to `~/`, nothing else; no `/Users/runner` left;
(3) `docs/lines/app.md` and PR 877's body: 838 under Stay open with `857e5ee20`, `f49d66796`;
(4) scratch merge onto `claude/release-v0`'s tip: `check_personal_paths.sh` green, `check_links.py` no new unresolved,
the rest of the gate as far as the container runs; CI's run read if any.
Blocker if any fails; else "ready to merge: branch, commit".

## Resume

2026-12-25 14:11 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge: claude/app-docs-gather, aa62b4f8d (PR 877, draft, into claude/release-v0); not merged.
B1 closed: the fix changes the eight probe logs and one line of docs/lines/app.md, nothing else; in the logs the 31 changed lines differ from their parents only in /Users/runner/ written ~/ (word diff, 31 of 31); none left under docs/.
check_personal_paths.sh on the scratch merge onto the release's tip 851d5130c (df512c162, not pushed): exit 0; red on the same logs before the fix (71a22ae33), green on the release alone.
m1 closed: PR 877's body lists 838 under Stay open for 857e5ee20, f49d66796; the line doc says the same.
check_links.py: the release's own 3 unresolved, no new one; comment budget ok; line doc 5 886 bytes.
Not run: scripts/gate.sh stops at its prerequisites (no WASM client built here); CI did not run on aa62b4f8d.
Findings and logs: docs/queue/APP-DOCS-GATHER-FIX-REVIEW/.
For the owner, in plain words: the fix did exactly what was asked. The CI machine's home folder is gone from the app's raw logs, nothing else in them moved, and the check that refused them now passes on the release with the pages merged in. The PR now says 838 stays open, since it still holds the origin change this gathering leaves out. The gathering can be merged into the release; the full gate and CI have still not run on it.
