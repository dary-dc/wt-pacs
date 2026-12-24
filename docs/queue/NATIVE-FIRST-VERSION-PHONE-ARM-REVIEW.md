state: done
started: 2026-12-24 21:13 UTC
heartbeat: 2026-12-24 21:31 UTC
by: KzfGAVoM
outputs: PR 829 reviewed at e57be3345, not merged; ledger 44e706988 (findings, NATIVE-KEEP-ALIVE-ARM appended)

## Resume

2026-12-24 21:21 UTC: 2026-12-24 21:21 UTC: findings + NATIVE-KEEP-ALIVE-ARM(-REVIEW) appended at ledger 44e706988. Waiting on gate (lab,native) for gate.log; then done.
2026-12-24 21:19 UTC: 2026-12-24 21:19 UTC: attack answered (D1 at 09deceb9c runs §5's make-before-break code); 5 mutants killed; mbb_check reproduced vs PR 745; gate --quick --no-browser --parts lab,native running on e57be3345 (= merged tree). Next: findings.md, keep-alive row + review appended, done.
2026-12-24 21:16 UTC: 2026-12-24 21:16 UTC: read PR 829 (e57be3345); D1's mode code at 09deceb9c = §5's a748d1a71 (run.rs fire refactor, path/netlink moved unchanged); CI run 51666172183 artifact sha256 23bf891b… recomputed. Next: rerun phone_test.py, mutants, gate, findings.
2026-12-24 21:13 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24. Blind review of PR 829 (claude/native-first-version-phone-arm e57be3345, into claude/native-shared-switch-parts, which it already contains). No blocker; not merged (the brief). Findings: docs/queue/NATIVE-FIRST-VERSION-PHONE-ARM-REVIEW/findings.md.
Attack (stated from the code): D1 on the phone runs the code first-version.md §5 ran as make-before-break. Same flags (--mode reconnect --trigger os, pace 937 ms, 1 ahead). From §5's a748d1a71 to the build 09deceb9c the reconnect mode's code is unchanged: one function moved with the same body, path.rs and netlink.rs moved unchanged, the new code reached only by --mode native. What the phone adds, by §5.3's design, is its network binding (Android's set_network), which emulation never ran. The phone's measured event order (network-change §8) fits §5's cells.
Rerun: CI run 51666172183 (head 09deceb9c, success); the artifact downloaded, SHA-256 23bf891b…303a recomputed, ELF aarch64 Android. phone_test.py passes; 5 mutants all killed. The phone_rows check against PR 745 (dbc208b45) reproduced. Gate --quick --no-browser --parts lab,native: GATE OK (browser, product and decoders not run in this container).
M1 (not a blocker): the plan's B3 runs F beside D1, but at 09deceb9c F is D1 flag for flag, so that spends 1.2 GB on a duplicate. Appended: NATIVE-KEEP-ALIVE-ARM (the keep-alive arm B3 asks for; B3 corrected to three arms, 3.6 GB) and its review. Minors m1–m3 for the gathering row.
Fixtures and limits: nothing ran on a phone or the lab host. Code read, CI artifact, stub and fake-adb behaviour only.
For the owner, in plain words: the phone test's reconnect arm runs the same code the emulated trial tested as the version we would ship, and the phone binary is exactly the one CI built from that code. The plan had one arm too many, a copy of that same reconnect, so it is cut and the data goes to the keep-alive arm instead.
