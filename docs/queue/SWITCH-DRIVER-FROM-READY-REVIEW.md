state: done
started: 2026-12-22 01:44 UTC
heartbeat: 2026-12-22 01:50 UTC
by: XTLs4XL7
outputs: docs/queue/SWITCH-DRIVER-FROM-READY-REVIEW/findings.md; PR 614 at e1d28c350 not merged (B1); fix rows appended

## Plan

Decided: a blind code review of PR 614 (`claude/switch-driver-from-ready` `e1d28c350` over `claude/lab-tools` `20fbb0c42`) by §Reviews,
against SWITCH-DRIVER-FROM-READY's brief and its plan. Steps: (1) read the diff against the brief (time from ready; per-round
seeded offset as §7 fixes it, both in each row; §7 names `t_ip`'s clock and the page's build; `mobile_data_always_on` fixed,
read and written before each cell; nothing else changes); (2) rerun `switches_test.py`; (3) redo the six mutants plus any the
brief names that the work did not; (4) recompute §7's offsets from the seed independently; (5) rerun the headless dry run if the
container allows; (6) look for the simpler form; (7) check the one change past the brief (`page.js` ready stamp). Ends
"ready to merge: branch, commit" or fix rows (a fix row and its review appended to the queue file).

## Resume

2026-12-22 01:45 UTC: 2026-12-22 01:45 UTC: diff read against brief; 34 tests pass; 12 of 14 mutants killed (2 equivalent). Next: headless dry run (lab/session-survival/switches_dry.sh <scratch> --seed 20261221 --pace 200 ...), then findings.
2026-12-22 01:44 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22, blind review of PR 614 (`claude/switch-driver-from-ready` `e1d28c350`). Not ready to merge: one blocker. Findings are in `docs/queue/SWITCH-DRIVER-FROM-READY-REVIEW/findings.md`.
Rerun here: the 34 tests pass. §7's offsets recompute from the seed. All six of the author's mutants are killed, and six more of mine; two survive, and both are equivalent in practice. In the headless dry run (`dry/rows-e1d28c350.jsonl`: one host, simulated switches, 6 tries, behaviour only, not phone time), each switch landed 0.9–2.0 ms after its plan, counted from the first ask (*measured*). That agrees with the author.
All of the brief is met. The one step past it, the page's ready stamp in `page.js`, is justified.
B1: §7 re-runs a void try "with the void round's `o_r`", but the driver cannot set an offset, so in a single phone sitting a void would force a step off the protocol or a driver edit mid-sitting. The smallest fix is `--offsets MS[,MS...]`.
Appended: SWITCH-DRIVER-FROM-READY-FIX and its review. The phone sitting's switch cell and PHONE-SITTING-PLAN now wait on the fix review.
Minor, none blocks: m1, an unreachable clamp; m2, the setting's flag optional on a phone; m3, a switch past its time is not flagged; m4, no JS test of the stamp.
The line doc is on the reviewed branch, which this row does not push to; the fix row updates it.
For the owner: the new driver flips Wi-Fi at the right moments, and I checked that myself. It has one gap. If a try fails during the phone sitting, the protocol says to repeat it with the same timing shift, and the driver cannot do that yet. A small fix row is queued first, so the single phone sitting does not have to improvise. No decision is needed from you.
