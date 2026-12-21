state: done
started: 2026-12-21 22:52 UTC
heartbeat: 2026-12-21 22:59 UTC
by: rY9MYewJ
outputs: claude/work-ledger 12bc58f2e (findings); reviewed claude/phone-split-driver c31d7bc7e, PR 590

## Plan

Decided: the brief (blind; each closure checked, the new tests mutated, the dry run redone; not merged) and the FIX's plan.
(1) Read PR 590's diff 7b7241f17..tip whole against PHONE-SPLIT-DRIVER-REVIEW §Findings M1-M3, m1-m4, n1-n3: each closed, or not, by line.
(2) Tests: `switches_test.py` and the others run; the review's 13 mutants and the FIX's 5 rerun, plus mutants of my own on the new tests.
(3) Dry run redone: `lab/session-survival/switches_dry.sh` paced and fill, rows to `docs/queue/PHONE-SPLIT-DRIVER-FIX-REVIEW/dry/`.
(4) Behaviour changes checked against the FIX's rule (no arm, order or time changed). (5) Gate --brief; comment budget.
Findings here; a blocker appends a fix row. Rules out: merging; changing the code.

## Findings

Read: PR 590's fix (`claude/phone-split-driver` 7b7241f17..c31d7bc7e: `switches.py`, `switches_test.py`, the README, the line doc)
whole, against `docs/queue/PHONE-SPLIT-DRIVER-REVIEW.md` §Findings and the FIX's plan. Not merged. **No blocker.**

Each closure, checked in the code and by its mutant (*measured*, `mutants.py`, output `mutants.out`):
* M1 closed: a fake adb records argv; forward, Wi-Fi off/on, restore and the URL as one shell word are read (R1-R3 killed, and my V1 restore
  made `check=True`, V2 the serial dropped).
* M2 closed: `run()` with a fake listing stops before any round on a stale tab and on a wrong transport file; a target without a debugger
  socket is refused (R6-R8 killed).
* M3 closed: on a fake clock the switches run at 2 and 5 s (R5 killed, and my V9).
* m1 closed as a README line and the `--switch` help (switch times count from the driver finding the tab). The dry run agrees: first switch
  `at` minus the page's `issuedAt` 3.20-3.27 s for 3.0 planned.
* m2 closed: `after_done` on each switch; m3 closed: a raising round is a row with `why`, the next runs; m4: R4, R10, R11, R13 killed.
* n1 closed (scheme, host and path), n2 closed (socket closed in `close_tab`'s `finally`; `--net-log` refused by `parse`), n3 README lines.
* Behaviour: no arm, order or switch time changed. The one change in a round's timing: `after_done` adds one DevTools evaluate
  between a switch's wait and its `at`; `at` is read after it, so the row stays true (a few ms on adb, *theory*).
* The review's 13 and the FIX's 5 rerun: 18/18 killed. 27 tests pass; comment budget ok.

**Minor**

* m1. A raising round's row drops what that round already did: `one_round`'s `switches` live in its local row, so a round that raises after
  `wifi-off` (DevTools gone mid-round) is written with no switch rows. `--net-log` still has the OS's side. A `row` passed in, or the
  partial row attached to the exception, would keep them.
* m2. Surviving mutants of my own on the new code: V5 `except Exception` narrowed to `RuntimeError` passes (the test raises only a
  `RuntimeError`; a lost socket is an `OSError`); V4 `after_done` reading `a.ready` passes (the after-done test has both true).

**Nits**

* n1. `run()`'s `device.restore()` in its `except` is unreachable in effect: every raise after a switch passes through `one_round`'s
  `finally`, which restores; V3 (it removed) passes.
* n2. V6 (the stale check without the host) passes: the other-origin test differs in scheme too. V8 (the tab list taken after `am start`)
  passes, as before the fix (not new).

Dry run redone (*measured*, tool check only; one container, desktop Chromium headless from Playwright, loopback, switch simulated, a fresh
self-signed cert, 40 frames of 100 KiB random): `switches_dry.sh` paced (off / `change=redial` / `change=redial&follow=failure`, 2 rounds,
pace 200, switches at 3 and 6 s): 6 rows done, 40 frames, 0 failures, rotation as given, `after_done` false on every switch. Fill (off /
`change=recycle`, pace 0, switches at 0.5 and 1 s): 4 rows done, 40 frames, every switch `after_done` true (the fill ends first, as the
README says). Rows: `dry/`. Times nothing.
Gate: stops at prerequisites (no WASM client build here: `gate.log`), as for the writer, the review and the fix; CI ran no check on c31d7bc7e.

## Resume

2026-12-21 22:58 UTC: 2026-12-21 23:08 UTC: dry run redone (paced 6 rows, fill 4 rows, all done 40/40, after_done true on fill switches only; dry/). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/PHONE-SPLIT-DRIVER-FIX-REVIEW/gate.log, findings, done.
2026-12-21 22:54 UTC: 2026-12-21 23:00 UTC: diff 7b7241f17..c31d7bc7e read whole; 27 tests pass; 28 mutants (13+5 rerun, 10 mine): 23 killed (mutants.out). Next: lab/session-survival/switches_dry.sh /tmp/dryrev, gate --brief, findings.
2026-12-21 22:52 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: blind review of PHONE-SPLIT-DRIVER-FIX (PR 590, `claude/phone-split-driver` at c31d7bc7e); **no blocker**; not merged (§Merges): ready to merge into `claude/network-change-split-tools` at c31d7bc7e once the gate runs. Findings in this file (§Findings).
Every finding of PHONE-SPLIT-DRIVER-REVIEW checked closed: M1 (the phone's adb commands), M2 (`run()`'s refusals), M3 (switch timing) by tests; m1-m4 and n1-n3 by code or README lines. No arm, order or switch time changed.
Mutants (*measured*, `mutants.py`/`mutants.out`): the review's 13 and the fix's 5 rerun, 18/18 killed; 10 of my own, 5 killed. Survivors: a narrowed `except` (m2), `after_done` reading the wrong flag (m2), a redundant restore (n1), the stale check's host and the pre-fix tab-list race (n2).
Minor m1: a round that raises after a switch is written without the switches it already took.
Dry run redone (*measured*, tool check only; one container, desktop Chromium headless, loopback, switch simulated, 40 frames of 100 KiB): paced off / redial / redial+failure, 2 rounds, 6 rows done 40/40; fill off / recycle, 4 rows done, every fill switch marked `after_done`. Rows: `docs/queue/PHONE-SPLIT-DRIVER-FIX-REVIEW/dry/`. Times nothing.
Gate: stops at prerequisites (no WASM client build here; `gate.log`); CI ran no check on c31d7bc7e. 27 Python tests pass, comment budget ok.
For the owner, in plain words: the fixes do what the first review asked. The Wi-Fi commands, the safety checks and the switch timing now each have a test that fails when broken, and the driver still runs every arm cleanly on a desktop with a pretend switch. What remains is small: if a round crashes midway, its row loses the record of switches already made (the phone's own network log still has them).
Owner decision: the full gate on a host with the WASM client built; whether m1 gets a fix before the phone session's run.
