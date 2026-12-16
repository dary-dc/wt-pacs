state: done
started: 2026-12-16 15:38 UTC
heartbeat: 2026-12-16 16:11 UTC
by: qV6JQbZw
outputs: claude/release-v0 388d2fde0 (merge of PR 547), 9f9ef9612 (line doc); CI gate owed (push run 49838567103 red at apt)

## Plan
Decided: blind review of PR 547 (`claude/preset-names` c5cd36d7d, base a20cafc55) against PRESET-NAMES's brief; merge into
`claude/release-v0` `--no-ff` only with no blocker (predecessor IDLE-WORKER-FIX-REVIEW is done).
1. Read the diff (15 files): only renames of the presets, the old-name test cases, the line doc. Anything else is a finding.
2. Search each old name (window, read-ahead, as preset words) in client/, lab/, docs/ on the branch: left only as history.
3. Check the claim: presets.test.mjs fails with an alias for an old name, and with the old default (mutate), on the merged tree.
4. Merge at release-v0's tip `--no-ff`; conflicts in `docs/lines/` keep both sides, in code a blocker.
5. Gate on the merged tree (steps the container cannot run named); push; read CI's run on `claude/release-v0` (red = blocker).

## Resume

2026-12-16 15:59 UTC: 2026-12-16 15:59 UTC: push gate 49838567103 on a86e450c7 red at its apt step only (packages.microsoft.com 403, not this tree); waiting on the same commit's pull_request gate 49838586497 (past apt); then done.
2026-12-16 15:53 UTC: 2026-12-16 16:40 UTC: gate on 9f9ef9612 cancelled by a later push (DEPLOY-CMD-REVIEW merged on top, a86e450c7); waiting on gate run 49838567103 on a86e450c7, which carries this merge; then done.
2026-12-16 15:47 UTC: 2026-12-16 16:15 UTC: waiting on CI gate run 49837117436 on 9f9ef9612 (in progress); result drafted; then done.
2026-12-16 15:46 UTC: 2026-12-16 16:12 UTC: no blocker; release-v0 moved to 80c6114db (DEMO-LICENCES-FIX-2-REVIEW) during the review, merge redone clean at 388d2fde0, checks re-run green; line doc 9f9ef9612 pushed. Next: read the push's CI gate run on 9f9ef9612, then done.
2026-12-16 15:45 UTC: 2026-12-16 16:05 UTC: no blocker; PR 547 merged into claude/release-v0 --no-ff at 4f2b50a9a (tip was e96de243f, clean), pushed; logs pushed. Next: line doc on claude/release-v0, read the push's CI gate run, then done.
2026-12-16 15:42 UTC: 2026-12-16 15:58 UTC: gate --brief stops at prerequisites (no WASM client build); subset green here (comment budget, links, TS client build+tests, type-check, every node unit test, crafted.mjs in Chromium). Building series-server for check.mjs --phones and level-check (TS client). Next: push the merge, read CI.
2026-12-16 15:39 UTC: 2026-12-16 15:50 UTC: diff read (renames, old-name tests, line doc: nothing else); old names left only as history or the server's disk read-ahead; merged locally at release-v0 e96de243f clean (4f2b50a9a); presets tests 14/14, 4 mutants killed (mutants.log, not yet pushed). Next: scripts/gate.sh --brief on the merged tree, push, read CI.
2026-12-16 15:38 UTC: claimed. Next: the brief.

## Result

Done, no blocker. PR 547 (`claude/preset-names` c5cd36d7d) merged into `claude/release-v0` `--no-ff` at `388d2fde0` (tip was `80c6114db`: DEMO-LICENCES-FIX-2-REVIEW merged during the review, so the merge was redone there, clean); line doc `9f9ef9612`. CI: no full gate has run on this tree yet. The push run on `9f9ef9612` was cancelled by DEPLOY-CMD-REVIEW's merge on top (`a86e450c7`). On `a86e450c7`, push run 49838567103 failed at apt setup (packages.microsoft.com 403, before any of the tree's code ran). PR 509's merge-preview run 49838586497 failed at the link check on `docs/worker-start.md`'s six paths, as SHELVE-REVIEW recorded (from `main`, not this change). Neither failure comes from this merge. Owed: a re-run of 49838567103's failed job, or the next push's gate (not re-run here: this row's rules do not name it); the image run 49838567119 is green.
Nothing else changed: against `a20cafc55` the diff is the four presets' renames in labels, saved values, `?preset=`, the telemetry report, the page checks, `lab/read-ahead/` (arms keyed F/P/V, old rows keep their names), the glossary, defaults, the telemetry ADR, `client/README.md`, `trace-presets.txt`, the old-name test cases, the line doc. As the brief asked.
Old names left (searched in client/, lab/, docs/): `?window=v0` (the lab's alias, kept by the brief), `oldArms` in `lab/view-dk/trace.mjs` and `dk-exact.mjs` (history), evidence and queue docs, the server's disk read-ahead (ruled out by the brief), the VOI window (another meaning).
Claim checked (measured, blind, on the merged tree): presets tests 14/14; four mutants killed (an old name kept as a preset, twice; the old default; the saved name unchecked) and one page mutant (window back as the default) failed `check.mjs --phones` (`docs/queue/PRESET-NAMES-REVIEW/mutants.log`).
Gate here: `--brief` stops at its prerequisites (no WASM client build in this container; not installed, the procedure's step 6), `gate.log`. Run green here instead: comment budget, link check, TS client build and tests, type-check, every node unit test of the gate, and in headless Chromium `crafted.mjs`, `check.mjs --phones` and `--strip --window v0` (TS client), `level-check.mjs` (`subset.log`).
Fixtures and limits: one cloud container, headless Chromium (SwiftShader) on loopback, the contract's 16-bit grey codestream three times; no WASM client, no phone, no real link.

For the owner, in plain words: the data-usage menu's new names (Nearby, the default, and Wider) are now in the release branch. I checked the rename without trusting its author: the tests fail if an old name is kept or the old default returns, and the browser check of the settings menu fails the same way. Anyone who saved Window or Read-ahead before simply gets Nearby. The release branch's full CI check has not completed on this change yet: one run hit a package-server error before it started, the other is the known link problem from main; a re-run of the first is owed. Nothing needs your decision.
