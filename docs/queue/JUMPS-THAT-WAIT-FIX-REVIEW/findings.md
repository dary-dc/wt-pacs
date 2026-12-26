# JUMPS-THAT-WAIT-FIX-REVIEW: findings

Blind review, 2026-12-26, of PR 919's fix: `claude/jumps-that-wait` `859156ada..3c7ab972d` (3 commits) against
`docs/queue/JUMPS-THAT-WAIT-REVIEW/findings.md` B1, m1, n1, n2. The reviewer wrote none of the work.

## Nothing else changed

`git diff --stat 859156ada 3c7ab972d`: `client/view/controller.test.mjs` (+8, m1's test), `client/viewer/telemetry-check.mjs`
(+1, B1's assertion), `lab/visit-report/jumps.py` (usage text, n1), `docs/lines/client.md` (one line). No product code changed.
The ledger page edit `cd8bb11b5` changes only `docs/queue/JUMPS-THAT-WAIT/page.md` (n1's definition, n2's ~900 and CI line).
`jumps.py` line 18 counts `abs(frame - previous) > 1`, which matches n1's stated definition (a wrap included).

## Mutants, redone against 3c7ab972d (measured, this container, node 22.24)

* **M7** `controller.js:303` without `!this.#oneFrame &&`: `controller.test.mjs` red. **Killed.**
* **M8** `view-worker.js:118` `show` without the `step` emit, and **M9** `viewer.js:432` without the `step` handler: every
  test in `client/view/` and `client/viewer/` stays green (expected: node has no page). End to end they need a browser over
  the deployed stack; no Docker daemon runs here and none was started.
  * Derived, rig `m89-rig.mjs`: four steps through the page's own `stepsOf` and `reportOf`, then JSON, then the check's
    exact predicate. With tells: green `[[250,3,null,0],[500,4,null,1],[750,5,null,0],[1000,6,null,2]]`; without tells (what
    M8 or M9 leave): RED, every `where` `null`. So either mutant turns the deploy check red.
  * Read, CI deploy job 160301682668 on `3c7ab972d` (success, 2026-12-25 21:32 UTC), log line:
    `ok: each step told where its frame was, held or not: [[129,1,30,0],[381,2,1,0],[633,0,1,0],[1890,2,0,0],[2142,1,0,0],[3399,2,null,0]]`.
    The real browser's scroll reports `where` today; the assertion is live, not vacuous. **Killed** (derived + read).

## Other checks

* CI on `3c7ab972d` (read): gate (product, lab, native), parts, deploy, gate-passed: all success.
* Scratch merge onto `claude/release-v0` `2c2fc1849`: **conflict** in `docs/lines/client.md` (both sides add a 12-25 line in
  the same place; keep both). Merged tree: line docs ≤ 12 288 bytes, comment budget ok, client node tests and `jumps_test.py` green.
* `scripts/gate.sh --quick --no-browser`: stops at its prerequisites (no WASM client built here): `gate.log`. Not installed.

## Findings

* No blocker. B1, m1, n1, n2 closed.
* **m1** (minor, line doc): the merge into `claude/release-v0` conflicts on `docs/lines/client.md`; resolved by keeping both
  lines, release-v0's first. For the row that gathers minors / the merging row.
* **m2** (minor, carried): only "held" (0) is seen end to end; CI's `grey` scroll never exercises 1 or 2. The values are held
  by `controller.test.mjs`; not a gap the brief asked closed.

Simpler form looked for: B1 is one assertion line in an existing check, m1 one test; nothing simpler gives the behaviour.

Fixtures and limits: node unit tests and a node rig over synthetic steps; CI's one headless Chromium scroll on the `grey`
series, read not rerun; nothing timed.

ready to merge: claude/jumps-that-wait, 3c7ab972d
