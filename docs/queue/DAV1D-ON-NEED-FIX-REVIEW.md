state: done
started: 2026-12-22 19:30 UTC
heartbeat: 2026-12-22 19:32 UTC
by: jRNnkKyB
outputs: findings docs/queue/DAV1D-ON-NEED-FIX-REVIEW/findings.md (claude/work-ledger 67224c866); reviewed claude/dav1d-on-need 757e379c4, PR 649, not merged; DAV1D-ON-NEED-FIX-2(-REVIEW) appended (f9f3726ee)

## Resume

2026-12-22 19:30 UTC: claimed. Next: the brief.

## Result

Blind review of DAV1D-ON-NEED-FIX at `757e379c4` (PR 649, not merged). One blocker, so not ready to merge.
Closed: B1 in the code (the list's `DECODER_CODE.av1` matches `55da266aa` again), m1 (the guard is gone; the simpler form is equivalent because a depth with no probe is refused and dav1d is fetched), m2 (one scope clause, theory).
Nothing outside the brief changed. av1, list, decoder and viewer-names tests pass, the comment budget passes, and the links are as on the parent. The full gate was not run here because wasm-pack is not installed. CI ran no check on this commit.
B1 (new): the list test no longer checks that the list fetches dav1d's glue and WASM. Removing those two files from the list passes every test. The same change fails on `55da266aa`. The evidence page says the test "fails with them removed".
Fix: a one-line assertion in `list.test.mjs` (tried here: it kills all three mutants). DAV1D-ON-NEED-FIX-2 and its review are appended. n1 (the order dav1d is fetched in for a depth with no probe) is optional.
In plain words: the product code now does what the first review asked. But a test meant to stop the 243 KB decoder from quietly leaving the list's warm-up again does not catch that, so one line of test is owed before merge.
