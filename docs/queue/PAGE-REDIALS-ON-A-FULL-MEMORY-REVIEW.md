state: done
started: 2026-12-27 23:38 UTC
heartbeat: 2026-12-27 23:52 UTC
by: F48J7X1T
outputs: claude/work-ledger, findings.md; fix rows appended; PR 1082 not merged

## Plan
Review of PR 1082 (`claude/page-redials-on-a-full-memory` at 36319b366) against its brief and §Reviews, blind (wrote none of it).
Decided: the brief's four checks. (1) The give-back path read again in `lib.rs` Ring and `app-session.ts`: every way the
writer can wait reaches `full`, every way it resumes clears the hold; a hold that never ends is looked for. (2) The re-dials
of both runs recounted from rows.jsonl by a script of my own, against the page's predictions; protocol commit before run 1.
(3) Mutants redone locally: the carrier's test without FULL, the contract clauses with `full` ignored (cargo test; the
contract as the row ran it, or say why not). (4) The fixed visit's one re-dial: its reason checked against the code.
Nothing outside the brief changed; simpler form looked for. Findings in docs/queue/PAGE-REDIALS-ON-A-FULL-MEMORY-REVIEW/findings.md.
Ends "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-27 23:40 UTC: 23:55 protocol before run 1 checked (bfbe0e705 22:53, run 22:54); re-dials and ratios recounted from both runs' rows, match; carrier test 19/19 and its FULL mutant fails. Suspected gap: landing() clears pageHolds while a second writer still waits (derived). Next: contract clauses + mutants, then findings.md in the ledger and fix rows.
2026-12-27 23:38 UTC: claimed. Next: the brief.

## Result

Reviewed PR 1082 (`claude/page-redials-on-a-full-memory` at `36319b366`), blind: not ready to merge; fix rows appended. Findings: `docs/queue/PAGE-REDIALS-ON-A-FULL-MEMORY-REVIEW/findings.md`.
Held: protocol `bfbe0e705` pushed before run 52184243935; both runs' dials and bytes recounted from their rows, all match (12, 12 → 2, 1; 2.79, 2.64 → 1.24, 1.11; mutant 13, 2.78). Carrier test fails without `full`; the row's three contract mutants each fail on both links (local; WASM prerequisite skipped in a scratch copy, as the row did). Nothing outside the brief changed.
B1 (derived): `full` is told whenever the memory is full, also when it is full of the app's own unfinished places; if the path then dies, the page counts itself heard forever and neither the stall watch nor a frame timeout fires: a hang where the old page re-dialled at 3 s.
M1 (derived): a second envelope's landing ends the hold while a writer still waits, the likely cause of the one re-dial left; that line is untested (its mutant passes).
M2: a give-back ending the hold is untested (its mutant passes); the unwanted-frame give-back bypasses it.
m1: the 1-dial visit's 1.11 (5.9 MB re-sent) not read.
Appended: PAGE-REDIALS-ON-A-FULL-MEMORY-FIX and its review. The line doc is the PR's branch, not this row's: untouched.
In plain words: the fix works on the emulator, but it trusts the app's "I'm waiting for you" even when the app is waiting on itself; then a connection that truly dies can freeze the page. The fix row narrows the message to the page's own hold and tests the cases the review found untested.
