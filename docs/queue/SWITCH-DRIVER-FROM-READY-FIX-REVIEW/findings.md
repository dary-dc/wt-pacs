# SWITCH-DRIVER-FROM-READY-FIX-REVIEW: findings

Blind review, 2026-12-22, of PR 614's fix: `claude/switch-driver-from-ready` `e1d28c350..5b917b0dc` (base `claude/lab-tools`),
against SWITCH-DRIVER-FROM-READY-FIX's brief (`docs/queue-measure-2026-12-22.md` §Briefs) and the blocker it closes
(`docs/queue/SWITCH-DRIVER-FROM-READY-REVIEW/findings.md` B1). The reviewer wrote none of the work.

**Verdict: ready to merge: `claude/switch-driver-from-ready`, `5b917b0dc`.** No blocker. Three minors, none of them a fault in
how the driver behaves (n1 to n3).

## The brief, item by item

* `--offsets MS[,MS...]`, one per round: `parse_offsets` plus the count check in `run()`, which stops before any round
  (a STOP exit). Refused together with `--seed`, and refused when negative: both checked by hand here with `--simulate`
  (exit 2 each). Written as `offset_ms`, as before. **Met.**
* The void re-run, `--order <arm> --offsets <o_r>`, is named in §7's void paragraph (`network-change.md`) and in the
  README. **Met.** B1 is closed: §7 and the driver now agree.
* m1 (`84f90106a`) and m2 (`5fd5e23fd`) are each their own commit. **Met.** m1 is equivalent: both stamps are on the page's
  clock and the stamp comes before the read, so the clamp could never act. Its mutant survives, as expected.
* Nothing else changed. The diff touches `switches.py`, its test, the README, §7's void paragraph and the line doc
  `transport.md`. The README example gains `--mobile-data-always-on 0`, as m2 requires.
* CI's gate at `5b917b0dc` (run 50952007560, `claude/release-switch-driver-from-ready`): success, read through the API.

## Rerun here (measured; one cloud container)

* `switches_test.py`: 38 pass.
* Mutants (`mutants.py` beside this file, run without bytecode caches): 13 redone at `5b917b0dc`. Killed: the list
  ignored (the brief's own mutant), the count check gone, round 0's offset in every row, rows carrying 0, `one_round` given
  0, the offsets reversed, the offset ignored in the timing, m2 gone, m2 inverted. Survived: see n1 and n2, plus the
  equivalent m1 clamp.
* Headless Chromium dry run (`switches_dry.sh`, desktop Chromium, simulated switches, 40 frames of 100 KiB random bytes,
  pace 200 ms). This shows behaviour only and gives no phone time. Cell: `--seed 20261221`, arms `off` and `redial`,
  2 rounds. Offsets 12 and 173 ms: these match §7's draw and SWITCH-DRIVER-FROM-READY-REVIEW's recomputation. Then the
  void re-run as §7 now writes it: `--order redial --offsets 12`, with the cell's other flags unchanged. All 5 tries
  finished; each row carries its offset. Each switch landed 1.2–2.3 ms after its plan, counted from the page's ready
  stamp (measured on the page's clock). Rows: `dry/rows-5b917b0dc.jsonl`.

## Minors (none blocks)

* **n1. The refusal test went vacuous at m2.** `test_offsets_are_refused_with_a_seed_or_below_zero` calls `parse` without
  `--simulate`, so since `5fd5e23fd` it exits on the missing `--mobile-data-always-on` before either refusal is reached.
  The mutants "`--seed` with `--offsets` allowed" and "negative allowed" are killed at `1afbe5d2b` and `84f90106a` but
  survive at `5fd5e23fd` and at the tip. The fix row's Result says "six mutants killed", which was true when written and
  is not true at the tip. The code refuses correctly (checked by hand). The fix is one change: add `"--simulate"` to that
  test's `parse` arguments.
* **n2. More offsets than rounds is untested.** The mutant `!=` → `<` survives: the test gives too few offsets, never
  too many.
* **n3. A re-run's rows say `round: 0`.** The re-run is its own invocation, so its row carries `round` 0 and is appended
  to the same `--out`. It can be told from the cell's round-0 row only by `began` and by its place in the file. A
  scorer that keys on (`round`, `arm`) would pair it wrongly. §7 says the void try "is named", so the scoring must
  name the re-run from the void list, not from `round`. Nothing scores these rows yet.

## Simpler form

None found. `a.offsets or round_offsets_ms(...)` with a single count check is the smallest form that serves both paths.

The line doc lives on the reviewed branch, and this row does not push there. n1 and n2 can be fixed by whoever next
touches `switches_test.py`, and n3 by whoever writes the cell's scorer.
