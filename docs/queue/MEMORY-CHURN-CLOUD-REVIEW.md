state: started
started: 2026-12-03 15:06 UTC
heartbeat: 2026-12-03 15:09 UTC
by: ccdmnJLQ
outputs: findings in this file (blind review of claude/memory-churn 0299a59c7 against claude/eval-release c5b811b9b)
## Resume
Done so far (2026-12-03 15:09 UTC): the buffer traced (decoder.js hashes before the post; the view worker keeps it, paints in-thread, ledger copies;
no other holder or re-send); decoder.test.mjs mutated (7 mutants, 6 killed; the module default an equivalent mutant); §7.1's
table and §7.2's medians re-derived from the rows (match); found: firstMs null in all 36 timing/fix rows, timing order 6:2 per
series, ARCHITECTURE.md and consumer.js still say SharedArrayBuffer. Next: the wasm client's viewer check
(cargo install wasm-pack; bash client/viewer/run_check.sh or client/viewer/check.mjs --client wasm), then write findings.
