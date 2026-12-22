state: done
started: 2026-12-22 03:10 UTC
heartbeat: 2026-12-22 03:11 UTC
by: 9R1ce5fU
outputs: none: not run, the pilot failed

## Resume

2026-12-22 03:10 UTC: claimed. Next: the brief.

## Result

Not run, the pilot failed (as the brief pre-registers: "If EMULATOR-PILOT-REVIEW says the pilot failed, end `done`").
Source: EMULATOR-PILOT failed at check 3 (Wi-Fi back: the session was kept in 10 of 10 switches, the phone's died in 8 of 8; workflow run 12 at fbf355003, page 2bfdad4ae). EMULATOR-PILOT-REVIEW (076b3253a) held the verdict pending one re-check. EMULATOR-PILOT-FIX's re-check, with Chromium r1779747 and the phone's pace, still failed check 3, and EMULATOR-PILOT-FIX-REVIEW (d0a097759) confirmed it: "Downstream: EMULATOR-SWITCH-ORDER ends "not run" as pre-registered."
Nothing was built or run, and nothing was pushed apart from this status file. There is no output branch and no PR, and no line doc was changed: the pilot's line doc is on claude/emulator-pilot, which belongs to another row.
Questions (1) to (3) (the order of events at a switch, connect-first on Wi-Fi's return, HTTP/3 fetch across a switch) stay open. The emulator cannot answer them, because it does not behave like the phone at a switch.
Fixtures behind the verdict: one ubuntu-24.04 runner, android-36 x86_64, Chrome 133 and Chromium r1779747, slirp NAT, 10 rounds per run. No time is claimed.
For the owner, in plain words: this row was going to use the Android emulator to see in what order a page hears about a Wi-Fi to mobile switch. It did not run, because the emulator kept the connection alive where your phone dropped it, so its answers would not describe your phone. The three questions now need a phone, or another emulator run with "mobile data always active" turned off, if your phone has that setting off. Which one to do is your decision.
