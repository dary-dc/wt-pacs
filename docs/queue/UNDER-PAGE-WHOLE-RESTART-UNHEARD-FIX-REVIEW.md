state: done
started: 2026-12-26 10:46 UTC
heartbeat: 2026-12-26 10:51 UTC
by: dY9Y2Au8
outputs: findings on claude/work-ledger b8a264184; PR 956 not merged; ready to merge claude/under-page-whole-restart-unheard b572631a6

## Plan

Decided: whether PR 956's fix range (`adeaf2ea9..b572631a6` on `claude/under-page-whole-restart-unheard`) is ready, by §Reviews; not merged.
1. B1 per process: recompute the killed-gap table from the raw rows of CI 51933695989 (each restarted server's log: up time, reset, invalid CID; the client's end) and check the claim 3 of 3 within 0.7 s, fill within 3.7 s.
2. Page before run: `9429c7644` (protocol) committed before `816e522ac` and before the CI run's start (the run's created time from the API).
3. Mutant redone: apply `keep-alive.patch`, run its quiet-session test; remove the setting, the test must fail; the keyed restart test with its unkeyed mutant rerun.
4. Nothing else changed: the diff's files against the brief (whole.sh, verdict.py, workflow VISITS, the page, design line, line doc, patch); no product code path changed outside it.
5. The simpler form: is the gap arm the minimum; is the corrected verdict within the fixtures.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 10:48 UTC: 10:58 plan 6c26f25c2; page-before-run checked (9429c7644 10:17:52 < run created 10:18:56 on 816e522ac); gap table recomputed per process from rows/verdict.json/view logs: matches. Next: cargo test at b572631a6 in /tmp/wt-rev, keep-alive.patch applied, its mutant.
2026-12-26 10:46 UTC: claimed. Next: the brief.

## Result

Done, blind review of PR 956 (`claude/under-page-whole-restart-unheard` at `b572631a6`). Not merged. Findings: `docs/queue/UNDER-PAGE-WHOLE-RESTART-UNHEARD-FIX-REVIEW/findings.md`.
- Page before run: the protocol commit `9429c7644` is the parent of `816e522ac`. CI 51933695989 was created at 10:18:56, after it.
- B1 per process: all six rounds were recomputed from `verdict.json` and each process's log. `killed-gap` was reset 3 of 3, 0.1 to 0.6 s after the new server came up. The fill was whole within 3.7 s. No `invalid CID`. The table reproduces cell for cell.
- Mutant redone on Linux loopback. With `keep-alive.patch`, the quiet-session test passed 3 of 3. With the setting removed, it failed 3 of 3 (about 5.0 s). With `unkeyed.patch`, the restart test failed. The full `cargo test` of both crates is green.
- Nothing outside the brief changed: no `server/` or `client/` code, only lab scripts, the workflow and docs.
- Minor m1: the verdict calls the prediction "refuted". The pre-registered refutation also needed "no ask in flight", which was not shown, and the page's own theory says otherwise. The prediction is not refuted, its holding case was not reached, and the decision is unchanged. Minor m2: `docs/lines/release.md` is over the size limit, already so on the base. Nit n1: the up-time is read up to 0.3 s late.
- Not run: `scripts/gate.sh`. CI's gate does not run on this PR's base.
ready to merge: claude/under-page-whole-restart-unheard, b572631a6
For the owner: the fix's claims hold up. When the server is killed and comes back 2 seconds later, the phone's own retries tell it at once that its old connection is gone. One sentence on the page overstates what the run proved. It does not change the decision. The case of a phone left silent after a lost goodbye is the next row's work.
