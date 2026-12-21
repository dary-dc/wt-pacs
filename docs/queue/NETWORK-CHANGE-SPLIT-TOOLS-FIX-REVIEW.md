state: done
started: 2026-12-21 16:04 UTC
heartbeat: 2026-12-21 16:09 UTC
by: sGhr7Mi3
outputs: docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-FIX-REVIEW/ on claude/work-ledger; PR 583 at 496f5881c reviewed, not merged

## Plan

Decided: a blind re-review of PR 583's fix commits (cae490725..the FIX row's tip) against the review's §Findings; nothing merged.
1. Each finding B1, M1, m1-m5: read the change that closes it; B1 by the review's own probe (`idle-redial-probe.mjs`, expect two dials).
2. Each new test: a mutant of my own that the test must kill (written in /tmp, never pushed); the review's surviving mutants re-run.
3. The viewer untouched with neither key: `client/viewer/` diff empty, `watch()` path read.
4. The rest of the fix diff read whole for anything new; the gate (`--brief`, steps it cannot reach named, run by hand).
Rules out: merging; product defaults changed. Checked by: each closure seen, mutants killed or listed, the gate's log here.
Findings and Result in this file.

## Findings

Read: PR 583's fix, `claude/network-change-split-tools` cae490725..496f5881c (four commits, 9 files), whole, against
`NETWORK-CHANGE-SPLIT-TOOLS-REVIEW.md` §Findings and the FIX brief. Blind: I wrote none of PR 583. Not merged.

**Closures**

* B1 closed. `networkChanged` calls `lost(true, { idle: true })`; `resume(idle)` dials when nothing is owed. The review's
  probe (`idle-redial-probe.mjs`) now prints `dials 2, closed [[1,1]]` (was 1). The new test kills my mutant B (an idle
  dial not adopted: the next ask dials a third) as well as the FIX row's two.
* M1 closed. A test fires `offline` then `online` on the worker scope; both review survivors re-run here, killed.
* m1 closed: the fake adb logs its arguments; `-v epoch` dropped, re-run here, killed. m4 closed: a missing adb and a
  hung `date` each leave rows (my P1–P3 killed). m2 closed: a `close` row at the wrapper's `close()`, seen before each
  `closed` in the FIX row's headless rows (no unit test; the brief's check was the headless round). m3 closed: the page
  refuses by name, seen headless with its mutant (`NETWORK-CHANGE-SPLIT-TOOLS-FIX/headless/refusal*.txt`). m5 closed:
  both pointers name `claude/network-change-theory`, where `network-change.md` §6 is.
* The recycle guard `!resuming` was dropped, not tested; its equivalence argument holds by reading (resume() nulls
  the session before its first await; re-adoption and `resuming`'s clearing are one microtask chain).

**Blocker**: none.

**Major**

* **M1. An idle redial spends the redial budget, so after five changes with no frame between, a change closes the
  session and dials nothing** (B1 again). `redials` is reset only when a frame arrives (`arrived`); an idle resume's
  successful dial counts as a try. Shown: `idle-redials-spent-probe.mjs` in the PR's own rig prints dials after each
  change `[2,3,4,5,6,6,6]`, session 6 closed by the sixth change, the seventh a no-op (`lost()` sees no session); the
  next ask dials. Scope: only under `change=redial`; in the 937 ms paced state a frame lands between most switches
  and resets it. *Theory, not seen on a phone*: one switch may fire `change` more than once (and `online` after an
  `offline`), so a flap or a burst inside one ask gap could reach it. Fix: reset `redials` when an idle resume's
  dial succeeds (or count only failures), and a test of six idle changes, mutated.

**Minor**

* m1. `online` is tested under `redial` only: my mutant C (`online` runs redial and never recycle) survives.

**Notes**

* n1. The viewer is untouched with neither key: `client/viewer/` not in the diff from the base `0318beb2d`; with neither
  key `online` and `change` reach `watch()` as on `claude/release-v0`; `resume(undefined)` is the old `resume()`. My
  mutant A (`lost()`'s default `idle = true`) survives because every other caller has an ask or fill owed when it
  calls `lost()`: equivalent today, so the default is the only thing keeping the viewer's paths as they were.
* n2. Each event of a burst is its own resume: a second `change` after the first resume ends closes the session the
  first dialled. That is the arm as briefed (each change dials); a measurement reading dial counts should know it.
* n3. `docs/lines/transport.md` on the PR branch still says "its fix review next"; this row does not push to that
  branch (CLAUDE.md: push only your own branch), so the next row on it updates the line.

**Gate.** `scripts/gate.sh --brief` stops at its prerequisites as before (no WASM client; not installed):
`NETWORK-CHANGE-SPLIT-TOOLS-FIX-REVIEW/gate.log`. By hand on 496f5881c, green (`by-hand.log`): comment budget,
`check_links_test.py`, personal paths, the TS client's `product_test.sh`, downloader, consumer and cache tests,
`plan.test.mjs`, `collector_test.py`, `phone_net_test.py`; `check_links.py` 3 unresolved, the base's three, none in
this diff. Not run: the contract, worker-safe and browser steps (they need the WASM build). No CI check on 496f5881c.

## Resume

2026-12-21 16:08 UTC: B1 closed (probe 2 dials); own mutants run (downloader 4, phone_net 3); candidate M: 5 idle redials without a frame spend redials, the 6th change closes and dials nothing (probe in /tmp/claude-0/rv/fixrev.tmp.test.mjs). Next: gate --brief --log /tmp/wt-ledger/docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-FIX-REVIEW/gate.log, findings.
2026-12-21 16:05 UTC: 16:15 UTC: plan pushed; read fix diff cae490725..496f5881c; tests green; review's probe now prints 2 dials (B1 closed). Next: own mutants in /tmp/claude-0/rv, phone_net tests, gate.
2026-12-21 16:04 UTC: claimed. Next: the brief.

## Result

Done: PR 583's fix (claude/network-change-split-tools cae490725..496f5881c) reviewed blind, not merged; findings in this file's §Findings.
Closures: B1 closed (the review's probe now 2 dials; the new test kills an un-adopted idle dial); M1 closed (both review survivors killed); m1-m5 closed (m2, m3 seen headless, not unit-tested, as the brief checked them); the dropped `!resuming` guard is equivalent by reading.
No blocker. M1 (major): an idle redial spends the redial budget, reset only by a frame; after five changes with no frame between, a change closes the session and dials nothing (probe: dials [2,3,4,5,6,6,6]). Only under change=redial; the paced state usually lands a frame between switches; a burst of change events per switch is theory, not seen on a phone. Fix: reset on a successful idle dial, with a test.
m1: `online` tested under redial only (mutant survives under recycle).
Viewer untouched with neither key (no viewer diff; the same watch() path; lost()'s default idle=false is what keeps it, its mutant equivalent today).
Mutants of my own: 5 killed, 2 survived (mutants.txt); the review's 3 survivors re-run, killed.
Gate stops at its prerequisites (no WASM client, not installed); every step it reaches run by hand, green; check_links' 3 unresolved are the base's. No CI on 496f5881c. docs/lines/transport.md on the PR branch not updated by this row (not its branch).
Fixtures: unit rigs on fake transports and a fake adb, node 22 / python 3 on one Linux container; nothing timed, nothing on a phone.
For the owner: the fix does what the review asked: the "dial at once on a network change" switch now dials at once even in the quiet gaps between questions, and the smaller gaps each have a test that fails when undone. One leftover: if the phone sees five or more network changes before the next picture arrives, that switch quietly stops redialling until the next question. It is a one-line fix and does not block the tools; worth doing before the phone runs lean on that option.
