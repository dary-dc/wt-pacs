state: started
started: 2026-12-26 15:24 UTC
heartbeat: 2026-12-26 15:25 UTC
by: E8j2CLLg
outputs: (none yet)

## Plan

Decided: whether PR 917's tools (`claude/keep-alive-idle-cell` dc9d70a05) are ready to merge, or which fix rows they need. Blind: this session wrote none of it.
1. The brief's two claims: (a) the wait's resolution shown on the emulator: recompute `waitMs` against `polledMs` from the committed rows of run 51960381316, and check the rows show sub-50 ms resolution (not just 50 ms steps). (b) the charger given back on a failed visit: read `idle.sh`'s trap paths (ERR, EXIT, INT) and rerun `idle_test.sh` with a stub adb that fails mid-visit; check `dumpsys battery reset` is sent.
2. §Reviews for code: rerun `idle_test.sh`, `radio_test.py`; redo mutants (drop the reset in the trap; take `waitMs` from the poll; widen radio.py's filter); diff the branch against its base for anything outside the brief's four items; look for a simpler form.
3. Rows: are they what §5 says; do the numbers in the result recompute from them; is the claim inside the fixtures (emulator, behaviour only).
4. Gate: CI's run on the branch read; local gate as far as the container allows, named.
Ends "ready to merge: branch, commit" or fix rows appended (fix + its review) to the queue file.

## Resume

2026-12-26 15:25 UTC: 15:40 UTC: tests rerun green (idle_test 8, radio_test 2); mutants redone (EXIT-trap reset, per-visit reset, unplug, batterystats reset, radio uid/wake-lock filters) all caught; extra failure-after-unplug check (am start, radio read) passes in scratch. Next: rows of run 51960381316 (waitMs vs polledMs), Visit.kt, workflow, docs §5.
2026-12-26 15:24 UTC: claimed. Next: the brief.

## Result
