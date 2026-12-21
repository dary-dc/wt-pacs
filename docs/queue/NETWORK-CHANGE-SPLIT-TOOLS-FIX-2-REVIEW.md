state: done
started: 2026-12-21 23:06 UTC
heartbeat: 2026-12-21 23:10 UTC
by: yhRR7SZA
outputs: review of claude/network-change-split-tools 41066cd87 (PR 583): ready to merge; findings in this file

## Plan

Decided: a blind review of PR 583's FIX-2 commits on `claude/network-change-split-tools` (base 496f5881c) against
`NETWORK-CHANGE-SPLIT-TOOLS-FIX-REVIEW.md` §Findings M1 and m1 and the FIX-2 brief; not merged (§Merges: no blocker ends
`done` "ready to merge"). Checks, simplest first: (1) the diff read whole, nothing outside the downloader's budget and its
tests; (2) both reviews' probes re-run (`idle-redial-probe.mjs`: 2 dials; `idle-redials-spent-probe.mjs`: a dial at every
change); (3) the new tests run, then mutated with mutants of my own (reset removed, reset on failure, reset before each try,
`online` recycle dropped), each must fail; (4) the viewer unchanged with neither key (`client/viewer/` not in the diff,
`resume(undefined)` the old path); (5) the gate as far as the container runs it, and CI's gate on
`claude/release-network-change-split-tools` at the reviewed commit read. A blocker appends a fix row.

## Findings

Read: PR 583's FIX-2 commits, `claude/network-change-split-tools` 496f5881c..41066cd87 (three commits, 4 files: `downloader.js`
one line, its tests, the README, the line doc), whole, against `NETWORK-CHANGE-SPLIT-TOOLS-FIX-REVIEW.md` §Findings and the FIX-2
brief. Blind: I wrote none of PR 583 nor either review. Not merged.

**Closures** (measured, the unit rig; no phone, no browser)

* M1 closed. `resume()` sets `redials = 0` when an idle dial opens; a refused dial still spends a try. The fix review's probe
  now prints dials `[2,3,4,5,6,7,8]` (was `[2,3,4,5,6,6,6]`), the next ask lands on session 8; the first review's probe still
  prints 2 dials. The new tests kill the reset removed (A), inverted (E), given back on a failure (C) or before each try (D),
  given back on every successful dial (B); a dead network's re-dials end after five, a later change dials nothing.
* m1 closed: `online` under `change=recycle` is tested; `online` running redial only (F) is killed.
* The fix review's n1 survivor (`lost()`'s default `idle = true`, my H) is now killed by the dying-sessions test.
* Its n3 closed: `docs/lines/transport.md` on the branch names this fix and its review.

**Blocker**: none. **Major**: none.

**Minor**

* m1. How much the budget is given back is not pinned. Two mutants survive: G (an idle success gives back only its own
  try, `redials -= 1`) and I (reset only when nothing is owed after the re-ask). Each differs from the code only when the
  change finds the budget already spent by a lost-session re-dial or work owed; the brief's words ("given back by a successful
  idle dial") fit either. Not a defect today; one test of a change during a run of dying sessions would choose.

**Notes**

* n1. The viewer is unchanged with neither key: `client/viewer/` is not in the diff; without `networkChange`, `networkChanged()`
  only watches and `resume()` gets `idle` undefined, so the new line never runs (the old path to the letter).
* n2. "Every change dials" (README) holds for a change that finds a session open: a change during a re-dial is a no-op
  (`lost()` sees no session), as the fix review's n2 says.

**Gate.** `scripts/gate.sh --brief` stops at its prerequisites (no WASM client in this container): `gate.log`. By hand on
41066cd87 (`by-hand.log`): comment budget ok, downloader tests ok, `check_links_test.py` ok. CI's gate on
`claude/release-network-change-split-tools` at 41066cd87 (run 50917515384): success.

**Ready to merge**: `claude/network-change-split-tools` 41066cd87 (PR 583), at the coordinator's merge (§Merges).

## Resume

2026-12-21 23:09 UTC: 2026-12-21 23:20 UTC: read 496f5881c..41066cd87 whole; both reviews' probes re-run (2 dials; [2..8]); tests green; 9 own mutants: 7 killed, 2 survive (G: idle success gives back its own try only; I: reset only when nothing owed); CI gate run 50917515384 green on 41066cd87. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-FIX-2-REVIEW/gate.log in /tmp/claude-0/rv583, findings, done
2026-12-21 23:06 UTC: claimed. Next: the brief.

## Result

Done 12-21. No blocker: ready to merge `claude/network-change-split-tools` 41066cd87 (PR 583, draft), at the coordinator's merge (§Merges).
M1 closed: an idle re-dial that opens gives the re-dial budget back, a refused one still spends it. The fix review's probe now dials at every one of seven changes ([2..8], was [2..6,6,6]); the first review's probe still gives 2 dials.
m1 closed: `online` recycles under `change=recycle`, tested. The viewer is unchanged with neither key (`client/viewer/` not in the diff; the new line runs only when `idle`).
Mutants of my own: 7 of 9 killed, the fix review's surviving one among them. Two survive (m1): how much budget a successful idle dial gives back (all of it, or only its own try) is not pinned by a test; they differ only when a change finds the budget already spent or work owed.
Gate: CI's gate at 41066cd87 green (run 50917515384); here it stops at the WASM prerequisite; by hand the comment budget, downloader and link tests pass.
Fixtures: the downloader's unit rig only (node 22, fake sessions); no phone, no browser, no timing claim.
For the owner: the lab's "redial on a network change" option no longer runs out after five quick changes; it still stops trying on a dead network. The fix is one line and is ready to merge.
Findings, mutants and probes: docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-FIX-2-REVIEW.md and its folder.
