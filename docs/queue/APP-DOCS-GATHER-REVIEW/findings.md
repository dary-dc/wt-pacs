# APP-DOCS-GATHER-REVIEW: findings (2026-12-25, blind)

Reviewed: `claude/app-docs-gather` `71a22ae33` (PR 877, draft, into `claude/release-v0`), against the brief of APP-DOCS-GATHER and its Result.
Scratch merge onto the release's present tip `851d5130c` (it moved from the gather's base `2b7610d05` by PR 873): clean, tree `1209adf42`, not pushed.

## What was checked, and how

1. **Each merge against its parents and its reviewed commit** (*measured*, `git merge-tree` of each merge's two parents against the merge
   commit). The six second parents are the named commits: `d7297b7b0`, `3c600f750`, `15723b1fc`, `65330a87b`, `1a046b39a`, `1b848dfc9`.
   A merge differs from the mechanical merge only in its conflict files (`docs/lines/app.md` in five, `lab/viewer-shell/serve.sh` and
   `android/run.sh` in the last) and, in `c32267e61`, the declared hold-out (`origin.rs`, `docs/WIRE.md`, `deploy/README.md`, each
   equal to the base). `71a22ae33` touches only `docs/lines/app.md` and two comments in each of the two scripts.
2. **Nothing under `client/`, `server/` or `ingest/` changed**: `git diff 2b7610d05 71a22ae33 -- client server ingest` is empty.
3. **The pages' numbers unchanged by the merge**: every file the gather changes is byte-equal to its version at one reviewed commit, but
   five: `docs/lines/app.md` (the line doc, rewritten), `docs/app/README.md` (a clean three-way merge; its two changed passages are
   byte-equal to `15723b1fc`'s and `65330a87b`'s), `MainActivity.kt` (a clean merge of 844 and 847), and the two scripts (the union
   read line by line against both sides; `bash -n` passes on both).
4. **Replaced PRs by content**: the head of each of 707, 823, 831, 832, 838, 844, 847, 848, 853, 864 to 868 and 870 (read by `gh api`)
   is an ancestor of `71a22ae33`; for each, no file it changed is back at the base in the gather, but 838's three held-out files.
5. **Workflows**: nine added, none changed; each `on: push` to its own study branch only, `contents: read`, no secret, every action
   pinned by commit.
6. **Links**: `scripts/check_links.py` on the scratch merge: 3 unresolved, the same 3 as the release alone (`docs/av1/queue.md`,
   `docs/cloud-queue.md`), none in `docs/app` or `docs/native`.
7. **Gate**: `scripts/gate.sh --brief` stops at its prerequisites here too (no WASM client built; building it installs a target and
   tools, which a worker does not do): `gate.log`. Its repository steps run by hand on the scratch merge: `repo-steps.log`.
   CI did not run on `71a22ae33` (no check run, no workflow run).

## B1 (blocker): the gate's personal-path step is red on the merged tree

`scripts/check_personal_paths.sh` on the scratch merge exits 1; on the release alone it passes. 31 hits, all in raw logs that
`claude/app-features-by-route` brought: `docs/app/evidence/features-by-route/probe/{51702958574,51706396155,51711966549,51716190582,
51720677422,setup-51715508713}/*.log`, each the macOS runner's home directory spelled out (its `work/wt-pacs/` checkout and its `Library/` simulator data).
APP-DOCS-GATHER's Result names the links, the sizes and the budget as checked, not this step. A merge into the release turns its gate red.
The release's own fix for the same case is `97e74926f` (the runner's home as `~/`).

## m1: PR 877 says it replaces 838, but 838's origin listing is not in it

The body lists 838 under **Replaces**, and its "No product change" paragraph says the origin listing stays on `claude/app-features-by-route`
"for a release merge"; no open PR carries that branch into the release (838 is into `claude/app-options`). Closing 838 as replaced would
leave the reviewed origin change (`857e5ee20`, `f49d66796`) in no PR.

## Other, no action

* The two comments cut from `serve.sh` (`app-session.js` only where built) and `run.sh` (why `adb reverse` is retried) took a reason with
  them; within the budget's intent, said here only.
* The lab tests the gather brings (`lab/app-client-cost/costs_test.py`, `lab/viewer-shell/android/bench_read_test.py`,
  `lab/viewer-shell/channels/read_test.py`) pass from their folders; the gate does not run them.
