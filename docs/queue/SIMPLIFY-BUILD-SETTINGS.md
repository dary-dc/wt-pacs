state: done
started: 2026-12-01 22:46 UTC
heartbeat: 2026-12-01 23:15 UTC
by: Gq1MKM9t
outputs: claude/simplify-build-settings 33176c9c1 (code 3d9e25c4e, 9cc11ddfe, a07b0fec5; docs 7110422ac, 33176c9c1; from claude/eval-release 014822c5e), draft PR 461 into claude/eval-release; SIMPLIFY-BUILD-SETTINGS-REVIEW appended
## Resume
Done. Nothing more is owed by this row; its review is SIMPLIFY-BUILD-SETTINGS-REVIEW.
## Result
C3-C5 removed: waitAhead, span, holdEveryOther, refill's other modes, openingAsk: false, wireBuffers, the WebCodecs try
over 10 bits, mixed, the scalable preview; product code +54 -95 lines; lab levers refuse the names. Departures:
refuseWebCodecs kept (README.md Demo's fallback check uses it; the audit missed it); a fix found on the way: a re-dial
carrying the owed fill in its URL never armed the silence watch (the rig's openingAsk: false default hid it); adopt()
now watches. Every changed test mutated and killed (11 mutants). Browser rigs 783/783, 101/101, 58/58 x2; full gate
OK in 690 s (gate.txt here). Timed (measured), 10 ABBA rounds vs 014822c5e, branch/parent median [95% boot]: fill
page 1.002 [0.934-1.069], worker 0.949 [0.887-1.032]; first picture 0.993 / 0.983; on demand 0.938 [0.817-0.958]; no
slowdown, no A/A run. Fixtures and limits: 200 x one 160x160 16-bit HTJ2K frame, loopback, headless Chromium on
SwiftShader, one 4-vCPU container; no DBT, AV1, link, Firefox or phone timed.
In plain words: leftover experiment switches, all off or unreachable, are gone, so the downloader and AV1 decoder have
one behaviour each; speed is unchanged on the test series. One switch stays because the check on a real link tests the
fallback decoder with it. Removing the test rig's "opening ask off" default exposed a real bug: a reconnect carrying
the rest of the fill was never watched for silence, so a dead reconnect would hang instead of retrying; fixed and tested.
Owner decisions: none.
