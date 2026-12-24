state: done
started: 2026-12-24 23:17 UTC
heartbeat: 2026-12-24 23:23 UTC
by: LQThZLTv
outputs: docs/queue/PHONE-SWITCH-FRAMES-OWED-FIX-REVIEW/findings.md on claude/work-ledger; PR 827 not merged

## Plan

Decided: whether `claude/phone-switch-frames-owed` `f84ca683c` (PR 827) closes PHONE-SWITCH-FRAMES-OWED-REVIEW B1, B2, m1 as the FIX brief asks.
1. Attack first: can a round rule 5 calls valid still have had every wanted frame on the phone at the loss (bytes equal across the loss window, residue in Chrome/kernel buffers, poll timing, `linkOwed` meaning); is the clock join's error inside the margin it claims (the check's half spread vs the 0.2 s and the poll bracket).
2. Rerun the touched tests; redo a sample of the mutants and add any the review finds missing.
3. Check nothing outside the brief changed (diff vs `eff81710d`), the page amended before any counted run, emulator rows match the page; look for the simpler form.
4. Findings in `docs/queue/PHONE-SWITCH-FRAMES-OWED-FIX-REVIEW/findings.md`; end "ready to merge: branch, commit" or append fix rows and their review.

## Resume

2026-12-24 23:17 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/phone-switch-frames-owed` `f84ca683c` (PR 827): not ready to merge. Findings in `docs/queue/PHONE-SWITCH-FRAMES-OWED-FIX-REVIEW/findings.md`.
* Attack 1: a valid round cannot have had every owed frame whole on the phone at the loss, under the page's one named residue assumption (theory); derived from `arrived`, `addToFill`/`record` and the eager stream read.
* Attack 2: the clock join holds to the check's spread for the clocks it names; `ip`'s read lag errs to the safe side.
* B1: rule 5 voids any round where a frame lands in the 0.4–0.65 s around the loss, so it drops fast recoveries, the outcome measured: valid rounds biased toward *pays*, and on the phone *nearby* may give none. Fix: valid iff `linkOwed(before) − (linkFrames(after) − linkFrames(before)) > 0`, no rate.
* M1: an inverted loss interval (`lo > hi`, a clock step or a misrounded zone) passes as valid.
* m1, m2: two of 19 mutants redone here survive; m3, m4 page wording.
* Rerun: 63 + 16 tests pass, downloader suite ok; gate not run (no built WASM here). No line doc touched: a review pushes to no branch.
Appended PHONE-SWITCH-FRAMES-OWED-FIX-2 and its review.
For the owner: the test's timing is sound, but it throws away the tries where pictures came back quickly after Wi-Fi went, the very good result it looks for; the fix counts the pictures still missing a fifth of a second later instead.
