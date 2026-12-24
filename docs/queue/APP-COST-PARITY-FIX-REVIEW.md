state: done
started: 2026-12-24 22:41 UTC
heartbeat: 2026-12-24 22:45 UTC
by: btvLgKp8
outputs: docs/queue/APP-COST-PARITY-FIX-REVIEW/findings.md on claude/work-ledger; reviewed PR 837 895d61dea, PR 836 305014301

## Plan

Blind review of APP-COST-PARITY-FIX (PRs 837, 836), §Reviews for code and a derived result.
1. Re-derive from the committed raw samples, independently of the fix's tool: per-arm, per-round processor ticks and
   memory from the raw sample files, with my own counting (launch counted from zero); compare with
   `verdict-rederived.json` and the page's 1.71 × (1.65–1.80), 1.73 ×, 1.01 ×.
2. Read `costs.py`/`run.sh` diff: does a pid absent from the pre-launch sample count from zero; the fallback (no
   `before.jsonl`) sound; rerun the tests; redo three mutants and one of my own.
3. D2's corrected §The arms against `serve.sh`, `Carrier.kt`. D3: the store bound one line, named after `VIEW_MEMORY`.
4. Nothing outside the brief changed (diffs vs bases); simpler form looked for.
Ends "ready to merge: branch, commit" per PR, or fix rows appended with their reviews.

## Resume

2026-12-24 22:45 UTC: findings pushed (docs/queue/APP-COST-PARITY-FIX-REVIEW/findings.md): no blocker, ready to merge both; next: done
2026-12-24 22:42 UTC: re-derivation from raw samples matches (K/C 1.707 1.649-1.802, B/C 1.73, B/K 1.013), scratch script only; next: tests, mutants, D2/D3 read, write findings
2026-12-24 22:41 UTC: claimed. Next: the brief.

## Result

No blocker; ready to merge: claude/app-cost-parity-fix, 895d61dea (PR 837 into claude/app-client-cost); claude/app-cost-parity-store, 305014301 (PR 836 into claude/app-trial-compose). Not merged (the brief).
* Re-derived from the 21 raw samples by a separate script (*derived*): processor K ÷ C 1.707 × (1.649–1.802), B ÷ C 1.730 × (1.681–1.751), B ÷ K 1.013 × (0.961–1.035), equal to the page and `verdict-rederived.json` at every digit; the dropped launches (Compose 207 and 219 ticks, Chrome 99) and the per-arm ranges as stated; the fix's `costs.py` output is identical to the committed JSON.
* Code: 6 tests pass; five mutants of this review's, each killed; `run.sh`'s pre-launch sample checked by reading and against a stand-in `adb` (one line, then exit), not on an emulator.
* D2 (K speaks WebSocket to the runner's relay, which holds the QUIC) and D3 (`Store::new(VIEW_MEMORY)`, 256 MiB, the store evicts past it; 217.7 MiB recomputed) hold. The Compose core not built here (needs the decoders' payload).
* Scope: nothing outside the brief; comment budget ok; merged in a scratch tree, no conflict, line docs within size; no CI check runs on these branches; the whole gate not run (no WASM toolchain).
* Minors m1 (the fallback would subtract a WebView renderer caught by a first sample; none was in this run), m2 (the cost tests are not in the gate, before this fix too), n1 (217.7 MiB not labelled derived): `docs/queue/APP-COST-PARITY-FIX-REVIEW/findings.md`.
* Fixtures and limits: one emulator (API 36, x86_64, software paint) on one CI runner, `dbts_a1` 56 frames, 7 rounds; ratios hold on that runner only, no phone's time.
* Plain words: the corrected numbers come out exactly the same when checked by hand from the raw readings. In an app, the web page uses about 1.7 times the processor of the fully native app, and every round falls between 1.65 and 1.8. The two other corrections are also right. Both fixes can be merged into their branches.
