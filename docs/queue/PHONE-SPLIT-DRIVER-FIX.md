state: done
started: 2026-12-21 22:39 UTC
heartbeat: 2026-12-21 22:49 UTC
by: FjHVSZtC
outputs: claude/phone-split-driver, c31d7bc7e, PR 590

## Resume

2026-12-21 22:48 UTC: 2026-12-21 22:48 UTC: dry run redone (paced 6 rows done, fill 4 rows done, after_done true on every fill switch; rows in docs/queue/PHONE-SPLIT-DRIVER-FIX/dry/), line doc at c31d7bc7e. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/PHONE-SPLIT-DRIVER-FIX/gate.log, then done.
2026-12-21 22:44 UTC: 2026-12-21 22:44 UTC: M1-M3, m1-m4, n1-n3 closed at 5b9e90357; 18/18 mutants killed (13 of the review's + 5 for the fixes). Next: dry run (lab/session-survival/switches_dry.sh /tmp/dryfix), gate --brief, line doc, done.
2026-12-21 22:39 UTC: 2026-12-21 22:39 UTC: read the findings and PR 590 at 7b7241f17. Next: M1-M3 tests (fake adb, run() with fake device, switch timing), then m1-m4, n1-n3 on claude/phone-split-driver; mutants.py from docs/queue/PHONE-SPLIT-DRIVER-REVIEW/.
2026-12-21 22:39 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21 on `claude/phone-split-driver` (PR 590, draft, not merged) at c31d7bc7e: PHONE-SPLIT-DRIVER-REVIEW's M1-M3, m1-m4 and n1-n3 closed.
M1: a fake adb records each call's argv; tests read `Phone`'s forward, Wi-Fi off/on, restore (and its failure stopping nothing) and the URL reaching the phone's shell as one word. M2: `run()` tested with a fake device and listing: stops before any round on a stale tab or a wrong transport file; a target without a debugger socket is refused. M3: on a fake clock each switch runs at its time.
Behaviour changes, all additive, none to an arm, order or time: each switch row gains `after_done` (m2); a round that raises is a row with its `why` and the run goes on (m3, was: the run ended); a stale tab must match the base's origin, not the path alone (n1); each round's DevTools socket is closed; `--net-log` with `--simulate` is refused (n2). m1 and n3 are README lines: switch times count from the driver finding the tab (+0.26-0.28 s past the page's start in the dry run); `--fill` is appended to any `--page`; the viewer is not dry-run.
Mutants (*measured*, `docs/queue/PHONE-SPLIT-DRIVER-FIX/mutants.py`): the review's 13 and 5 for the fixes, 18/18 killed (the review's run: 1/13).
Dry run redone (*measured*, tool check only; one container, desktop Chromium headless, loopback, switch simulated, 40 frames of 100 KiB random): paced off / redial / redial+failure, 2 rounds, 6 rows done; fill off / recycle, 4 rows done, every switch marked `after_done`. Rows: `docs/queue/PHONE-SPLIT-DRIVER-FIX/dry/`. Times nothing.
Gate: stops at prerequisites (no `wasm-pack` here; `gate.log`), as for the writer and the review; `switches_test.py` 27 pass, comment budget ok.
For the owner, in plain words: the phone driver's untested parts (the Wi-Fi commands, the safety checks, the switch timing) now have tests that fail when any of them is broken, and a failed round no longer stops the whole run. Nothing about what is measured or when changed.
Owner decision: the full gate on a host with `wasm-pack`; PHONE-SPLIT-DRIVER-FIX-REVIEW is next.
