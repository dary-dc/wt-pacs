state: done
started: 2026-12-22 04:55 UTC
heartbeat: 2026-12-22 05:02 UTC
by: Yzvu6czN
outputs: findings docs/queue/NATIVE-SWITCH-EMULATED-FIX-REVIEW/findings.md (80489ff06); PR 613 reviewed at 176e71c2c, ready to merge, not merged

## Resume

2026-12-22 04:59 UTC: 176e71c2c: 17 tests pass; new test fails on 6 mutants of mine (break-before-make, nothing kept, close at once, never close, fill keeps all, kept re-asked). Next: recount appears rows from runner-cells-appears-2 raw rows, page diff, findings.
2026-12-22 04:55 UTC: claimed; reviewing claude/native-switch-emulated 176e71c2c against 45d4b9475: code diff, test rerun+mutants, recount appears rows. Notes in scratchpad.
2026-12-22 04:55 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: blind review of claude/native-switch-emulated 176e71c2c (draft PR 613); not merged. Findings: docs/queue/NATIVE-SWITCH-EMULATED-FIX-REVIEW/findings.md (80489ff06).
B1 closed: D1 is make-before-break while the old address stays; the Wi-Fi-lost branch is the old code (refactor only), so those cells stand. M1 and m1-m5 closed in place, each marked with its *was*.
Test: 17/17 pass; the new test passes 6/6 runs and fails on 6 mutants of the reviewer's own (break-before-make as at 45d4b9475, nothing kept, close at once, never close, fill keeps all, kept re-asked).
Recounted from the raw rows (320 runs, run 50964160084 at 3cf8ed38b): every page count matches; D1 closes its old connection after every kept frame's last byte in 80/80, 41-148 ms after the dial, no kept frame asked again, 0 server migrations; 0/240 bound arms moved passively. emulated_rows.py reproduces runs.tsv and summary.tsv identically from the committed captures.
Minor, none blocks: m1 "a frame received twice" is bytes (a whole frame in 23/40); m2 the README's "one endpoint"; m3 the workflow now reruns only the appears cells; m4 the kept-frame fill band starts at 0 (the page says so).
Fixtures: Linux namespaces + netem on GitHub ubuntu-24.04 (4 vCPUs), quinn 0.11.19, dbts_a1-q8-g8-cut sizes; behaviour, no phone time.
Not run: gate.sh --quick --no-browser stops at its WASM prerequisite here (log in the findings folder); no product code changed; no CI check on the tip.
Ready to merge: claude/native-switch-emulated, 176e71c2c.
For the owner, plainly: the fix does what the review asked. When Wi-Fi appears, the test program's "reconnect" now lets the picture already on its way finish over mobile data before closing the old connection, every time in the rerun; the phone harness still needs the same fix before the phone test.
