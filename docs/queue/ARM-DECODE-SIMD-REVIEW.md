state: done
started: 2026-12-25 14:19 UTC
heartbeat: 2026-12-25 14:36 UTC
by: 6Jzaa5si
outputs: claude/arm-decode-simd-review, 2f6b0156f, PR 884; findings docs/queue/ARM-DECODE-SIMD-REVIEW/findings.md

## Resume

2026-12-25 14:34 UTC: third run's rows on claude/arm-decode-simd-review 1ddef8872 (dated rerun section). Next: findings.md (B1 verdict vs pre-registered table on M1; M1 tomo 10% not distinguished; M2 N2 loser + alignment), fix rows appended, draft PR into claude/arm-decode-simd, done.
2026-12-25 14:23 UTC: 2026-12-25 14:40 UTC: committed rows recomputed independently (match the page, both runs); arm a = decoders.sh's recipe (pins, CMake Release -O3 incl. NDK's, call -O2), host-native not cross; findings drafted: verdict vs pre-registered table on M1, N2's b loser not re-checked, OJPH_EMSCRIPTEN also sets 16-byte alignment. Waiting on run 51797992700 attempt 2; then download artifacts (gh api .../artifacts), recompute, push rows on claude/arm-decode-simd-review.
2026-12-25 14:20 UTC: 2026-12-25 14:30 UTC: rerun started: run 51797992700 attempt 2 at 9e9f221c0 (same bench code as a0162c351). Next: summary.py on committed rows, check arm a vs app-trial builds, wait for rerun, download artifacts to lab/arm-decode/raw/rerun-review-9e9f221c0/ on claude/arm-decode-simd-review.
2026-12-25 14:19 UTC: claimed. Next: the brief.

## Result

Done, not merged. Blind review of PR 879 (`claude/arm-decode-simd` at 9e9f221c0): one blocker, two majors, three minors: `docs/queue/ARM-DECODE-SIMD-REVIEW/findings.md`.
Holds: the protocol was pushed before the first run and never changed; both committed runs recompute to the hundredth from their rows by an independent script; arm a is the app trials' decoders.sh recipe (same pins and flags; the NDK's Release is -O3 too).
Rerun (run 51797992700 attempt 2, measured): 7536/7536 exact on each runner, broken kernel 0/157. Neoverse-N2 repeats to the hundredth. On M1, tomosynthesis a÷b 1.38 holds over three runs; ultrasound 1.23 falls inside that run's A/A spread; tomosynthesis c÷a 0.91/0.96/1.00 crosses 1 every time.
B1: on M1 the pre-registered table says "the port is part of those routes' price" (tomosynthesis in 3 of 3 runs, ultrasound in 2 of 3); the page calls it an optional gain without labelling that as a departure.
M1: "about 10% slower on tomosynthesis" is not distinguished from level. M2: N2's slower b was never re-checked, and the OJPH_EMSCRIPTEN flag also changes buffer alignment (64 to 16 bytes), so b differs from a by more than its kernels.
Outputs: rows and a dated rerun section on `claude/arm-decode-simd-review` 2f6b0156f, draft PR 884 into `claude/arm-decode-simd`; ARM-DECODE-SIMD-FIX and its review appended (documents only). APP-ORDER-AGAIN should take the app pages' cost line from the corrected verdict.
Fixtures: two GitHub Arm runners, three public sets, one thread. Not a phone.
Gate: links and comment budget clean, line docs in size on the merged tree; the rest of the gate not run (documents and rows only); CI's gate did not run.
In plain words: the measurement is sound and repeats. Its write-up softens one result, though. On the iPhone-like chip, the rule set before the run says the fast paths are part of what the no-web-page app needs, not an extra. And the "10% slower" figure there is noise.
