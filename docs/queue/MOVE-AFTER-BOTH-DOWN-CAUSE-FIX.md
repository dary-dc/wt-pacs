state: done
started: 2026-12-26 15:46 UTC
heartbeat: 2026-12-26 15:49 UTC
by: J8YwjpYo
outputs: claude/reconnect-move-by-case, 1cbe85068, PR 968

## Resume

2026-12-26 15:48 UTC: B1, M1, m1-m6, line doc pushed (1cbe85068); next merged-tree size check, gate, PR 968 body, done
2026-12-26 15:47 UTC: M1 test, B1 marks pushed (0bd0908de); next m1-m6 on move-after-an-outage.md §3, then line doc, size check, gate
2026-12-26 15:47 UTC: M1 test pushed (2bffc534c); next B1 marks in reconnect-after-a-loss.md §6/§9, design.md, then m1-m6 on move-after-an-outage.md
2026-12-26 15:46 UTC: claimed. Next: the brief.

## Result

Done on `claude/reconnect-move-by-case` `2bffc534c..1cbe85068`, PR 968 (draft, its body updated). Nothing was rerun.
B1: `reconnect-after-a-loss.md` now marks §6's move result, every cell of §9, and the 0.20 s in the recommendation as measured with one address at the server, the kept branch (`move-after-an-outage.md` §1). The gain expected with a new address is lower, and it is labelled theory. `design.md`'s evidence line is scoped the same way.
M1: `trace_read_test.py` adds a test that passes the trace's `delay: 625501` through `connection_events`. It fails when the cap is removed (mutant run) and passes with the cap. trace_read now has 3 tests, all passing.
m1–m6 are fixed on `move-after-an-outage.md` §3: 6–43 % (73–534 kB of 1.25 MB); 19–76×; 15 migrations, with where they came from; the RFC 9002 §5.3 sentences quoted verbatim; no queue row named; +0.50 given as `by_case.py`'s lower median (their midpoint +0.54).
Line doc `docs/lines/native.md`: 12 281 bytes. On a scratch merge onto `claude/reconnect-keeps-dead-wifi` the merge was clean and every line doc was within 12 288 bytes.
Gate: it stopped at its prerequisites step (no WASM build in this container; log in `docs/queue/MOVE-AFTER-BOTH-DOWN-CAUSE-FIX/gate.log`). The comment budget passes. CI did not run a gate, because PR 968's base is not a release branch.
Fixtures: unchanged from the reviewed run (the Android 16 emulator and network namespaces on GitHub runners). No time here is a phone's.
For the owner, in plain words: our test rig always showed the server the same address after a network change. So every result where moving the connection won or lost was measured in a setup a real phone does not produce. Those results now say so. The quarter-second-an-hour gain from moving is likely smaller on a phone, and that is labelled as theory until MOVE-AT-WIFI-BACK-NEW-ADDRESS measures it. A missing test for one line of the trace reader was also added.
