state: done
started: 2026-12-26 05:31 UTC
heartbeat: 2026-12-26 06:05 UTC
by: x5v17Cyw
outputs: claude/controller-tests, 624044379, PR 964

## Resume

2026-12-26 05:48 UTC: All pushed at 624044379; local gate stops at the base's 3 unresolved links (log on ledger). Waiting on CI of PR 964 at 624044379, then done.
2026-12-26 05:43 UTC: B1 and B2 on claude/controller-tests (K0 run, prediction held, 41 Mbit/s); CONTROLLER-TESTS Result corrected on ledger 18c8311cc. Next: line doc, scratch-merge line-doc size check, gate --brief, PR 964 CI read, done.
2026-12-26 05:41 UTC: All built here. Running K0 now: LINKS=K0 CELLS=F ARMS=C,B RUNS=6 OUT=lab/controller-tests/rows-k0-2026-12-26.jsonl. Then restate K2 bounds, plain prose, gate.
2026-12-26 05:38 UTC: B1 page restated 7a3f14dc0; design T1 line edited (uncommitted until K0). Built: series-server, transport, cert. Next: ingest tools (meson) + demo-series dbts_b1, then K0 run (TRACES=scratch placeholders, K0 reads none).
2026-12-26 05:33 UTC: B1 done 9c3daeef9 (summary.py new denominator, test mutated x3). K0 prediction pushed 6bff628cb. Next: build series-server, transport, cert, demo-series dbts_b1, traces; then LINKS=K0 CELLS=F ARMS=C,B RUNS=6 OUT=lab/controller-tests/rows-k0-2026-12-26.jsonl run.mjs; then restate page.
2026-12-26 05:32 UTC: Claimed 05:33. Plan in brief. Next: B1 in lab/controller-tests/summary.py (needed = (total + frame 0 in J) × mean frame size), test mutated, page restated; then B2's K0 prediction pushed, the cell run.
2026-12-26 05:31 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26 on `claude/controller-tests` 624044379 (draft PR 964 into `claude/release-v0`). The page is corrected in place and dated, and its verdicts on wait and fill stand.
B1 closed: `summary.py` now divides the bytes sent by the frames the view needed. That is the window's `total`, plus frame 0 in J, at the visit's mean received frame size, so both arms of a cell share one denominator. It also prints the frames received beyond that. Recomputed from the 108 rows with no rerun (D). Behind 100 ms queues C is at 1.27–1.64 and B at 1.76–2.20, so B sent 1.07–1.73× C's bytes. Behind 725 ms C is at 1.74–2.00 and B at 1.46–1.71, so C sent 1.17–1.19× B's. On DEEP18 C sent 1.81× B's bytes, with 15 stale frames against B's 6. One new test; three mutants of the denominator, each caught.
B2 closed: one control cell K0 (103 Mbit/s, no loss, F, both arms, six interleaved rounds). Its prediction was pushed at 6bff628cb before the run: a fill at 30–46 Mbit/s means the host is the limit. Measured: C 41.2 and B 40.8 Mbit/s, none lost or overflowed, none VOID, so the prediction holds. K2's 0.1 % "tie" and the 1 % ×7.6 are restated as bounds at that ceiling, and §Where the host saturates names it. Limit: K0 ran on a fresh 4-core container of the same kind, not the one the counted run used.
Also updated: the T1 line of `docs/transport/design.md`, the line doc, and CONTROLLER-TESTS' Result lines on the ledger (18c8311cc). m1–m5 are left for the gathering row.
Gate: the local run stops at the link check, on the 3 unresolved links the base has too; log `docs/queue/CONTROLLER-TESTS-FIX/gate.log`. CI on 624044379: gate (product), gate (lab), gate-passed, deploy, parts all green.
In plain words: Cubic's wait at a jump is unchanged: no worse than BBR's behind an ordinary buffer, 1.7–3× longer behind a deep one. The bytes are now counted against the same need for both. Behind an ordinary buffer BBR sends up to 1.7× Cubic's bytes. Behind a deep one Cubic sends up to 1.8× BBR's, because frames stuck in its full buffer arrive after the jump. This test machine tops out at about 41 Mbit/s, so "Cubic ties BBR at 0.1 % loss" only means both hit that limit, and "BBR is 7.6× faster at 1 %" is a minimum.
