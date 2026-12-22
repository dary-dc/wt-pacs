state: done
started: 2026-12-22 02:37 UTC
heartbeat: 2026-12-22 02:43 UTC
by: 8dSGme84
outputs: docs/queue/SWITCH-DRIVER-FROM-READY-FIX-REVIEW/findings.md; PR 614 at 5b917b0dc ready to merge, not merged

## Plan

Decided: a blind code review of PR 614's fix (`claude/switch-driver-from-ready` `5b917b0dc` over the reviewed `e1d28c350`) by §Reviews,
against SWITCH-DRIVER-FROM-READY-FIX's brief. Steps: (1) read `e1d28c350..5b917b0dc` against the brief (`--offsets MS[,MS...]` one per
round, refused with `--seed`, written as `offset_ms`; the void re-run `--order <arm> --offsets <o_r>` named in the README and §7's
void paragraph; m1, m2 each its own commit; nothing else changes); (2) rerun `switches_test.py` (38 claimed); (3) redo the author's
six mutants and the brief's (the list ignored), plus any of mine; (4) rerun the headless dry run with `--offsets` if the container
allows; (5) look for the simpler form; (6) check that B1 closes (§7 and the driver agree). Ends "ready to merge: branch, commit"
or fix rows appended to the queue file.

## Resume

2026-12-22 02:40 UTC: diff e1d28c350..5b917b0dc read; 38 tests pass; 13 mutants redone: the seed/offsets and negative refusals' test is vacuous at the tip (m2 masks it; killed at 1afbe5d2b). Next: refusals by hand with --simulate, headless dry run --offsets, findings
2026-12-22 02:37 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. This was the blind review of PR 614's fix (`claude/switch-driver-from-ready` `e1d28c350..5b917b0dc`). **Ready to merge: `claude/switch-driver-from-ready`, `5b917b0dc`.** Not merged, as the row says.
The findings are in `docs/queue/SWITCH-DRIVER-FROM-READY-FIX-REVIEW/findings.md`. The brief is met item by item, and B1 is closed: §7's void re-run, `--order <arm> --offsets <o_r>`, now runs on the driver unchanged.
Rerun here (measured, one cloud container): the 38 tests pass. Of 13 mutants, 9 are killed (the brief's "list ignored" among them), and the m1 clamp is equivalent. CI's gate at `5b917b0dc` succeeded (run 50952007560).
Headless Chromium dry run (simulated switches, 40 frames of random bytes; behaviour only, no phone time): a `--seed 20261221` cell gave offsets 12 and 173 ms, as §7 draws them. Its void re-run, `--order redial --offsets 12`, carried 12 into the row. Each switch landed 1.2–2.3 ms after its plan, counted from the page's ready stamp. Rows: `dry/rows-5b917b0dc.jsonl`.
Minors, none blocks:
- n1: since m2 (`5fd5e23fd`), the test of the `--seed`/`--offsets` refusal and the negative refusal passes without checking either. It now exits on the missing `--mobile-data-always-on` first. Both mutants survive at the tip, so the fix row's "six killed" no longer holds there. The code refuses correctly, checked by hand. The fix is to add `--simulate` to that test.
- n2: too many offsets is untested.
- n3: a re-run's row says `round: 0`, so the scorer must take the void list, not `round`, to pair it.
The line doc is on the reviewed branch, which this row does not push to.
For the owner: the fix does what it should. A failed try in the phone sitting can now be repeated at the same timing with the same build. I checked this myself on a desktop dry run. One of its new tests stopped testing anything after a later commit. The code is still right, and that test is a one-word fix for whoever next touches it. No decision is needed from you.
