state: done
started: 2026-12-22 19:46 UTC
heartbeat: 2026-12-22 19:51 UTC
by: jPS33aWA
outputs: review of claude/want-order-once ace786db8, PR 640; ready to merge; docs/queue/WANT-ORDER-ONCE-REVIEW/findings.md

## Plan
Blind review of PR 640 (`claude/want-order-once`, by qJdYoTPF) against WANT-ORDER-ONCE's brief and §Reviews; this session wrote none of it.
1. Diff vs `claude/release-v0` base: only `client/view/controller.js`, its tests, the line doc and the page; nothing outside the brief.
2. Correctness by reading: every path that changes the want order (want, turn, jump, rewant, exact slice failed, level/group) refreshes the kept order and decoded count; `#heldGroups` side effect now only on a want — check no caller relied on it from `#have`.
3. Claims rerun: the client node tests on the tip; the new tests fail on the parent; the five mutants redone plus my own (a stale kept order not refreshed).
4. Measurement: page pushed (be7122044) before the counted rows; rows are what it says; the -63 % and 1 838 -> 32 recomputed from rows-*.jsonl; claim inside the fixture.
5. Simpler form looked for; comment budget; CI gate read on a `claude/release-*` push if any.
Ends "ready to merge: branch, commit" or appends WANT-ORDER-ONCE-FIX and -FIX-REVIEW.

## Resume

2026-12-22 19:47 UTC: 19:58 UTC: plan pushed f7a00229a; read diff (controller.js +13, tests +68, line doc); controller tests 81/81 on ace786db8; new sort test fails on parent 55da266aa, session test passes there; 6 mutants killed. Next: all client node tests, comment budget, recompute the run's numbers from docs/queue/WANT-ORDER-ONCE/rows-*.jsonl, page commit order, then result
2026-12-22 19:46 UTC: claimed. Next: the brief.

## Result

Done 12-22, no blocker. Ready to merge: `claude/want-order-once`, `ace786db8` (draft PR 640 into `claude/release-v0`, not merged). Findings: `docs/queue/WANT-ORDER-ONCE-REVIEW/findings.md`.
Scope: `controller.js` (+13), its tests, the client line doc; all in the brief. Merges cleanly into `claude/release-v0` `524e57ed0`; controller tests pass on the merged tree.
Claims rerun (measured, this container): controller tests 81/81; on the parent only the new sort test fails; the scripted session's wants and progress match. Six mutants of the change (stale fill, whole order, wrong key, recompute each call, fill short, count length) each killed.
Measurement: page `be7122044` pushed before the run; every figure recomputed from the rows (wantOrder 1 838 → 32 cold; view worker busy samples −63 % cold and reopen; every change round below every parent round). Fixture: one 600-frame synthetic lossless HTJ2K CT series, one scripted session, loopback, 4-vCPU container, counts and sample shares only; groups and level series by unit tests only.
Read (theory): the only order input the parent's per-frame recompute moved, the held groups after a turn, reaches a fixed set in one recompute, so counts are unchanged; the level-series difference is unreachable (`viewer.js:322` refuses a keep part there).
Not run: the whole gate (WASM client unbuilt here, `gate.log`); no CI on the branch. Minors n1, n2: no action.
Plain words: the change does what it claims. The viewer now works out its fetch order once each time the reader moves instead of on every frame that arrives, and I checked from the code and by rerunning its tests that nothing it fetches, shows or reports changes. I broke the change six ways and the tests caught each. Its background thread does about a third of the work it did. Safe to merge.
