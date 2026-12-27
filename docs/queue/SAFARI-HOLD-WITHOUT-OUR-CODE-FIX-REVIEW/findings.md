# SAFARI-HOLD-WITHOUT-OUR-CODE-FIX-REVIEW: findings

Blind review, 2026-12-27 01:08–01:40 UTC, of `claude/safari-hold-whose-fault` at `703988b51` (PR 1015, draft into
`claude/safari-bitmap-handoff` `4836f5ec9`), against the fix row's brief and plan and the review's findings B1, m1–m6.
The reviewer wrote none of the work.

## What holds

* **B1's counts recomputed by hand** (`grep -c` per kept log, independent of `surface_refusals.py`), every round of
  `rows/run-1/macos-15`, `run-1/macos-26`, `run-2/macos-26-stp`, `run-2/macos-15-intel-safari` and
  `lab/redial-after-drop/rows/worker-bitmap-1/macos-{15,26}`: refused IOSurface lines, web content lines, failed flushes
  and unresponsive GPU process lines equal `rows/surface-refusals*.txt` line for line. `summary.py`'s held rounds of
  Safari 27.2: 8 on `macos-15`, 9 on `macos-26`; each logs the refusal (17 of 17). STP 0 in 9, its web content lines
  2–5. §4's table (3–4/16, 15–19/88–146, 4–5/400) and §5.1's table (bitmap rounds 1–12 not held, 0 of 8; their
  `transferred` 2–16, held 4 of 4 by `handoff.txt`'s 15 s silences) are the rows'.
* **The hand-off's rows read for the same line**: `bitmap-hand-off.md`'s rows (`lab/safari-draws/rows/handoff*`) hold no
  IOSurface or WebContent line, as §5.1 says. "Not enough to hold" rests on §17's rounds, measured; "whether needed is
  not shown" stays theory. §5.1, §6, §7 and `design.md`'s one clause give the two readings without choosing.
* **The earlier page corrected in place**: `where-safari-holds-the-asks.md` §14 (2) keeps the sentence's place, says
  what it said and is dated, as `docs/adr/disk-access.md` §2 does.
* **m1** `where.txt` reads 21625.2.8.18.4 on `macos-26`, 20625.2.8.18.4 on `macos-15`; **m5** STP's control delays,
  steps 2–7, 40→327, 147→878, 134→714 ms (rows); **m6** `stacks-summary.txt`: `three-3` (macos-15) has the worker
  thread without the call, `three-14` holds pid 14414 (three-13's) and its own; **m2, m3** worded as found.
* **Mutants redone, 18**: the six of m4 now each fail a test (both log names alone, the late line ±1 s, iOS `shown`
  any colour, `LIT_SHARE` 0.5, an iOS missing reply); `surface_refusals.py`: 6 caught (the cut line ±, the refusal and
  flush strings, `>=`). The identity survives (the harness is sound).
* **Nothing outside the brief**: 10 files, the lab folder, the two evidence pages, one clause of `docs/client/design.md`,
  one line of `docs/lines/client.md`. Tests pass, 28.
* **Scratch merge** onto `claude/safari-bitmap-handoff` `4836f5ec9`: clean; comment budget ok; line docs within
  12 288 bytes; `check_links.py` 3 unresolved, the same 3 as the base. `scripts/gate.sh --quick --no-browser` stops at
  its prerequisites (the WASM client not built), as for the author and the first review; no CI check on `703988b51`.

## Minors (none blocks; for the gathering row)

* n1. §4's "`surface_refusals.py`, 4 claims, each mutant of it caught" is wider than the tests: three of the reviewer's
  survive (`unresponsive` counted as 0; `WEB_CONTENT` broadened to "WebContent"; rounds left unsorted). No row moves
  under them: each column was recomputed by hand above. Say "its author's mutants" or add the claims.
* n2. `ios_summary.py` read on `FlushContextSync` alone survives `ios_summary_test.py` (no claim logs "became
  unresponsive" alone); no iOS round logged either name, so no verdict moves. `LIT_SHARE` 0.005 survives too (the
  author's Result says so; the page does not).

## Verdict

No blocker. **Ready to merge: `claude/safari-hold-whose-fault`, `703988b51`** (into `claude/safari-bitmap-handoff`; not
merged by this row, per §Merges).
