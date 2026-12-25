state: done
started: 2026-12-25 14:45 UTC
heartbeat: 2026-12-25 14:51 UTC
by: Q1YfkbEb
outputs: claude/viewer-cells-switch-test, e05a5686f, PR 886

## Resume

2026-12-25 14:46 UTC: a2bebd213 pushed. Gate stopped at prerequisites (no WASM pkg); building it by client/transport/wasm/build.sh, then scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/VIEWER-CELLS-SWITCH-TEST/gate.log, then draft PR and line doc.
2026-12-25 14:46 UTC: Test fix pushed on claude/viewer-cells-switch-test a2bebd213: 20/20 green, mutant red 3/3. Next: line doc, gate --brief, draft PR into claude/release-v0.
2026-12-25 14:45 UTC: claimed. Next: the brief.

## Result

Done by brief option (a): `lab/phone/viewer_cells_test.py`'s bound is `0.05 - 0.001`, its claim and `switching` unchanged; `claude/viewer-cells-switch-test` e05a5686f (test a2bebd213, line doc e05a5686f), draft PR 886 into `claude/release-v0` (base 851d5130c).
Cause (derived, not measured): each of `issued` and `s` is rounded to the ms, and the float difference of two such values reads under 0.05 for 59.5 % of 50 ms pairs (`0.051 - 0.001 = 0.04999…`); none of 100 000 reads under 0.049. With a sleep of at least 50 ms the rounded pair is 50 or 51 ms apart, so 0.049 holds.
Measured, this cloud container, idle: the test alone 20 of 20 green; the old bound also 20 of 20 green here (`issued` rounds to 0.000 here, so its difference is exact): this container does not reproduce the 6 of 6 red, the derivation stands in for it. Mutant, `issued` taken after the command: red 3 of 3.
Gate: `scripts/gate.sh --parts lab` green, two skips (pydicom/numpy/FFmpeg; netem): `docs/queue/VIEWER-CELLS-SWITCH-TEST/gate.log`. The product part, which holds the step running `viewer_cells_test.py`, stops at its prerequisites here (no `wasm-pack`, not installed); that step's seven commands run by hand, green: `viewer-levers-step.log`. CI did not run.
Line doc `client.md` at exactly 12 288 bytes after one clause trimmed.
For the owner: a lab test failed now and then because it compared two times each rounded to the millisecond with no room for that rounding; the test now allows one millisecond, which is all the rounding can take. Nothing in the product or in what the lab records changed. No decision needed.
