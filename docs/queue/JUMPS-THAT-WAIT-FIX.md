state: done
started: 2026-12-25 21:23 UTC
heartbeat: 2026-12-25 21:43 UTC
by: X6SSoETX
outputs: claude/jumps-that-wait, 3c7ab972d, PR 919

## Resume

2026-12-25 21:36 UTC: 3c7ab972d pushed; waiting on CI on 3c7ab972d, then done
2026-12-25 21:26 UTC: 3c7ab972d pushed (line doc); waiting on CI deploy/gate on 3c7ab972d, then done
2026-12-25 21:26 UTC: ff7e838a9 pushed (B1, m1, n1); page n1/n2 on ledger cd8bb11b5; M7 killed by node test; M8/M9 predicate red without tells (rig); next: read CI deploy on ff7e838a9, then line doc and done
2026-12-25 21:24 UTC: B1 assertion and m1 test pushed (918197454), m1 mutant killed; next n1/n2 on jumps.py usage and page, then mutants M8/M9 via CI deploy job
2026-12-25 21:23 UTC: claimed. Next: the brief.

## Result

Done: B1, m1, n1, n2 on `claude/jumps-that-wait` `3c7ab972d` (PR 919, draft, into `claude/release-v0`), not merged.
* B1: `telemetry-check.mjs`'s scripted scroll asserts each kept step's `where` is 0, 1 or 2. CI ran green on `3c7ab972d` (gate, parts, deploy, gate-passed, read 12-25), so the deploy job's real browser scroll reports `where` today.
* m1: controller test, `decode: 1`: `whereOf` gives `filling: false` before and after a take. Mutant M7 (guard removed) turns it red (measured, node).
* M8/M9 (emit or handler removed): no browser here, so not rerun end to end. Derived: with no tell every `where` stays null, and the new predicate is red on that (`docs/queue/JUMPS-THAT-WAIT-FIX/m89-predicate.mjs`, a node rig over `stepsOf`, red without tells, green with them). The review redoes them against CI.
* n1: `jumps.py`'s usage and the page say a jump is any step of more than one frame, a wrap included. n2: the page says about 900 steps and that CI ran green on `859156ada` (ledger `cd8bb11b5`).
* Checks here: client node tests, visit-report tests, comment budget, line-doc sizes. `scripts/gate.sh` stops at its prerequisites (no WASM client built in this container; `gate.log`).
Fixtures and limits: node unit rigs and synthetic steps only; CI's single headless scroll on the `grey` series; nothing timed.
For the owner, in plain words: the new field that says whether a reader's jump found its image already loaded was not checked by anything, so it could have silently been empty in every real report. Now CI's browser scroll fails if it is empty, and it passes today. Nothing to decide.
