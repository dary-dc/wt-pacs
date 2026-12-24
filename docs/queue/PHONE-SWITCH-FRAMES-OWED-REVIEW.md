state: done
started: 2026-12-24 21:52 UTC
heartbeat: 2026-12-24 21:55 UTC
by: Gp3cDpsu
outputs: findings on claude/work-ledger 7ad1a77c0; PR 827 not merged

## Resume

2026-12-24 21:52 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/phone-switch-frames-owed` `eff81710d` (PR 827): not ready to merge, two blockers (`docs/queue/PHONE-SWITCH-FRAMES-OWED-REVIEW/findings.md`).
* Attack answered yes: a round cell O calls valid can have had every owed frame on the phone at the loss. Rule 5 still uses 44.2 Mbit/s and the command's return + 0.31 s, which the 21:30 amendment replaced; the link's own rate was above 44.2 in four of nine of cell S's opens, and 0.31 s is one switch on another sitting (B1).
* The 20:55 amendment is not followed either: one read after the command, no ~100 ms polls, no loss from the phone's events, no recovery or margin, so the page's *pays* outcome has no number (B2).
* m1: the mutant `<=` → `<` in rule 5 survives the tests.
* Rerun here: lab/phone/viewer_cells_test.py 60 passed; the client tests touched 17 passed; five of six mutants fail a test. `view.linkOwed` is right. The page was pushed before any run, and the emulator runs give no times. No gate run (no wasm-pack in this container).
* Appended: PHONE-SWITCH-FRAMES-OWED-FIX and its review. The client line doc is left to the fix row, which owns the branch.
For the owner: the new test cell can still count a run as a valid "frames still owed" case when everything had actually arrived. It guesses how fast the Wi-Fi was and when it went down, and both guesses lean the wrong way. The fix row will have it record when Wi-Fi actually dropped, and check the viewer about every 100 ms, before any phone time is spent.
