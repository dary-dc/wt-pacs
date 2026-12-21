state: done
started: 2026-12-21 17:59 UTC
heartbeat: 2026-12-21 18:05 UTC
by: cHwLyK7J
outputs: findings in docs/queue/PHONE-SPLIT-DRIVER-REVIEW.md (9a961847d); PR 590 not merged

## Plan

Decided by the brief: a blind review of PR 590 (`claude/phone-split-driver` at 7b7241f17) against PHONE-SPLIT-DRIVER's brief and
its Result; not merged. Steps, simplest first: (1) read the diff against `claude/network-change-split-tools` whole, and
`handover.py` on `claude/migration-official` for what was ported; (2) check the three harness faults closed (own tab, never by URL;
the first evaluate retried on "Cannot find default execution context"; the transport file never written into `client/`);
(3) check every arm, round count, order and switch time is a parameter and the page's measurement logic is unchanged; (4) run
`switches_test.py`, then mutants of my own on each new branch of code; (5) redo the dry run (`switches_dry.sh`) on desktop
Chromium, each arm's rows seen; (6) the gate (`--brief --log` to the ledger) or the step it cannot run named; (7) findings
B/M/m/n in this file, fix rows appended for blockers. Rules out: merging; running on a phone; a timed claim.

## Findings

Read: PR 590 (`claude/phone-split-driver` at 7b7241f17, draft into `claude/network-change-split-tools`) whole, against
PHONE-SPLIT-DRIVER's brief and Result, and `handover.py` on `claude/migration-official`. Not merged. **No blocker.**

The three harness faults, checked closed in the code: a round takes only a target new since its open that carries its
`run=` nonce, and a run refuses while a tab shows the page (`own_target`, `stale_tabs`); an evaluate answered `Cannot find
default execution context` is retried 10 s (`devtools.evaluate` raises it as `RuntimeError("Runtime.evaluate: {...}")`, which
the retry matches); `--transport` inside `client/` stops the run, and so does a served file that differs. Every arm, round
count, order, switch time, pace and the page are parameters. `page.js`'s `pace=` is the migration study's, line for line;
`observe.js` changes only its emulate handler; nothing under `client/` changes.

Redone (*measured*, tool check only; one container, desktop Chromium 1243 headless, loopback, switch simulated, 40 frames of
100 KiB random, a fresh self-signed cert): `switches_dry.sh` paced (off / `change=redial` / `change=redial&follow=failure`, 2
rounds, fill 40, pace 200, switches at 3 and 6 s): 6 rows, all done, 40 frames, 0 failures, rotation as given, each switch's
`emulated` rows in order (close then `change`), no downloader `close` row on the emulated close; off re-dials once, both
redial arms twice. Fill (off / `change=recycle`, pace 0, switches at 0.5 and 1 s): 4 rows done, no switch inside the fill.
Rows: `docs/queue/PHONE-SPLIT-DRIVER-REVIEW/dry/`. Times nothing. `switches_test.py` 12 pass; `phone_net_test.py`,
`devtools_test.py` pass; comment budget ok on every changed file; `node --check`, `bash -n` clean.
Gate: stops at prerequisites (no `wasm-pack` here: `gate.log`), as the writer's did; CI runs no check on this PR.

**Major**

* **M1. The phone path is untested.** `Phone.switch`, `Phone.restore` and `Phone.open` are the only code the phone runs that
  the dry run does not, and no test reads their adb commands: inverting enabled/disabled (R1), restoring to disabled (R2)
  and dropping `shlex.quote` on the URL (R3) all pass (`mutants.py`). A fake adb that records its argv, as
  `phone_net_test.py` has, and a test each.
* **M2. The faults' wiring in `run()` is untested.** `own_target`, `stale_tabs` and `check_transport` are tested, but
  removing the refusal (`if stale:` to `if False:`, R6) or the `check_transport` call (R7) from `run()` passes, as does
  accepting a target without a `webSocketDebuggerUrl` (R8). The brief asks the three faults closed; a test of `run()`
  with a fake device and listing would hold them closed.
* **M3. Switch timing is untested.** `Round`'s docstring says each switch is taken at its time, but removing the wait
  (R5) passes: the test's switches are at 10 and 20 ms and nothing checks when they ran.

**Minor**

* m1. A switch's time counts from the driver *finding* the tab, not from the tab's opening (README: "s from the tab's
  opening"). Dry run: switch `at` minus the page's `issuedAt` is 3.26-3.28 s for a planned 3.0 s, and `ready_after_ms` is
  1 ms after round 0 (the page had dialled before the listing saw it). On a phone `am start` adds more. Nothing is lost
  (each switch carries the page's `at`), but the README should say it, or time switches from the page's `issuedAt`.
* m2. A switch after the page is done is still taken and recorded with nothing marking it (the fill dry run). A
  `after_done` field or a README line.
* m3. A round that raises (no target in 20 s, an exception in `--result`, DevTools gone) ends the whole run with no row
  for it; a row with its `why` and the next round would keep the interleave (`handover.py` had the same).
* m4. Also surviving: the simulated `wifi-off` without its `close` (R4), the 30 s not-ready limit (R10), `close_tab`'s
  fallback (R11), the result read (R13).

**Nits**

* n1. `stale_tabs` matches by path alone: with `--page /` (the viewer) any tab at any origin's root refuses the run.
* n2. `devtools.Page` sockets are never closed (one per round); `--net-log` is silently ignored under `--simulate`.
* n3. Measurement 2 (the viewer through `--page/--ready/--done/--result`) is not dry-run, as the Result says; `fill=64`
  is appended to any `--page` unless `--fill 0`.

## Resume

2026-12-21 18:04 UTC: dry run redone (paced and fill rows in docs/queue/PHONE-SPLIT-DRIVER-REVIEW/dry/), 13 mutants: 1 killed (mutants.py). Next: gate --brief, findings.
2026-12-21 18:00 UTC: read PR 590 whole; tests 12 pass. Next: dry run (switches_dry.sh /tmp/dry590), mutants of my own, gate --brief.
2026-12-21 17:59 UTC: plan pushed. Next: read PR 590's diff whole, handover.py; tests, mutants, dry run, gate.
2026-12-21 17:59 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: blind review of PR 590 (`claude/phone-split-driver` 7b7241f17); **no blocker**; not merged (the brief). Findings in this file (§Findings, 9a961847d).
The three harness faults are closed in the code: own tab by new target + `run=` nonce, refusal while a tab shows the page; the missing-context evaluate retried 10 s; `--transport` inside `client/` or not the served file stops the run.
Dry run redone (*measured*, tool check only; one container, desktop Chromium headless, loopback, switch simulated): paced off / redial / redial+failure, 2 rounds, 6 rows done, 40/40 frames, switch rows in order; fill off / recycle, 4 rows done, no switch inside the fill. Rows: `docs/queue/PHONE-SPLIT-DRIVER-REVIEW/dry/`. Times nothing.
Mutants of my own: 13, 1 killed (`mutants.py`). M1: the phone's adb commands untested (Wi-Fi inverted, restore to off, URL unquoted all pass). M2: `run()`'s refusal and transport check removable unnoticed. M3: switch timing removable unnoticed.
Minor: switch times count from the driver finding the tab (+0.26-0.28 s past the page's start in the dry run), switches after done unmarked, one failed round ends the run; nits n1-n3.
Gate: stops at prerequisites here (no `wasm-pack`; `gate.log`), as the writer's did; CI runs no check on PR 590. Python tests, comment budget, `node --check` pass.
For the owner, in plain words: the phone driver does what it was asked and avoids the three traps of the last phone round; on a desktop with a pretend switch it ran every arm cleanly. What is not yet proven by a test is the part only the phone runs (the Wi-Fi commands) and the safety checks' wiring, so a typo there would show only on the phone.
Owner decision: whether M1-M3 get a fix row before the phone session uses the driver (none is a blocker), and the full gate on a host with `wasm-pack`.
