state: started
started: 2026-12-25 14:19 UTC
heartbeat: 2026-12-25 14:34 UTC
by: 6Jzaa5si
outputs: claude/arm-decode-simd-review, 1ddef8872

## Resume

2026-12-25 14:34 UTC: third run's rows on claude/arm-decode-simd-review 1ddef8872 (dated rerun section). Next: findings.md (B1 verdict vs pre-registered table on M1; M1 tomo 10% not distinguished; M2 N2 loser + alignment), fix rows appended, draft PR into claude/arm-decode-simd, done.
2026-12-25 14:23 UTC: 2026-12-25 14:40 UTC: committed rows recomputed independently (match the page, both runs); arm a = decoders.sh's recipe (pins, CMake Release -O3 incl. NDK's, call -O2), host-native not cross; findings drafted: verdict vs pre-registered table on M1, N2's b loser not re-checked, OJPH_EMSCRIPTEN also sets 16-byte alignment. Waiting on run 51797992700 attempt 2; then download artifacts (gh api .../artifacts), recompute, push rows on claude/arm-decode-simd-review.
2026-12-25 14:20 UTC: 2026-12-25 14:30 UTC: rerun started: run 51797992700 attempt 2 at 9e9f221c0 (same bench code as a0162c351). Next: summary.py on committed rows, check arm a vs app-trial builds, wait for rerun, download artifacts to lab/arm-decode/raw/rerun-review-9e9f221c0/ on claude/arm-decode-simd-review.
2026-12-25 14:19 UTC: claimed. Next: the brief.

## Result
