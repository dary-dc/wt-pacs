state: done
started: 2026-12-26 15:24 UTC
heartbeat: 2026-12-26 15:27 UTC
by: E8j2CLLg
outputs: docs/queue/NATIVE-IDLE-PHONE-TOOLS-REVIEW/findings.md on claude/work-ledger; reviewed claude/keep-alive-idle-cell dc9d70a05 (PR 917), not merged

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

Done, blind: PR 917's tools (`claude/keep-alive-idle-cell` dc9d70a05) have no blocker. Ready to merge: claude/keep-alive-idle-cell, dc9d70a05. Not merged (the row's table line).
The wait's resolution, shown on the emulator (*measured*, run 51960381316, 8 rows, behaviour only): `polledMs` lies in three bands 50 ms apart (153.8–155.1, 204.5–205.4, 255.4), `waitMs` off that grid and 1.2–27.1 ms under it in 8/8, recomputed; by source the stamp is taken when the core's `recv_timeout` returns, no poll between.
The charger on a failed visit: the EXIT trap resets it on any non-zero exit, SIGTERM and SIGHUP (bash 5.2, checked), not SIGKILL. The shipped test fails only before the unplug; a stub check added here, failing at `am start` and at the radio read, both after the unplug, gives the charger back last (`docs/queue/NATIVE-IDLE-PHONE-TOOLS-REVIEW/idle_failed_visit_test.sh`, 12/12 ok).
Tests rerun (8 and 2 ok); 7 mutants redone, each caught; `waitMs` from the poll is caught by the emulator's rows only (no Kotlin test). Nothing outside the brief; workflow by the CI rules; merges clean onto `claude/release-v0`, line docs in size, comment budget ok; CI green at dc9d70a05. `scripts/gate.sh` not run here.
M1 (owner, before the sitting): the page pre-registers b at 10 s (§2, §4, §9), the kit builds 15 s. m1–m3 wording and a test gap: `docs/queue/NATIVE-IDLE-PHONE-TOOLS-REVIEW/findings.md`. No fix row: none blocks; minors go to the gathering row.
In plain words: the tools do what they say. The app now times the wait for the next picture to the millisecond, not to the nearest 50 ms, and the phone always gets its charger back, even when a visit fails partway. One thing is for you: the test plan says the keep-alive app pings every 10 seconds, the built app pings every 15.
Owner: 10 s or 15 s for the keep-alive arm on the phone; one line moves either way, before the first counted run.
