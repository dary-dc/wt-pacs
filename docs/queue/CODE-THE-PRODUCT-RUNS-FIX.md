state: done
started: 2026-12-25 03:46 UTC
heartbeat: 2026-12-25 04:08 UTC
by: XARTxjDs
outputs: claude/code-the-product-runs, 62bb787a5, PR 858

## Resume

2026-12-25 04:08 UTC: All fixes pushed, line doc at 62bb787a5. Gate --quick --brief running, log to docs/queue/CODE-THE-PRODUCT-RUNS-FIX/gate.log in /tmp/wt-ledger. Next: commit the log, PR 858 state read, done.
2026-12-25 04:07 UTC: Rows replaced and numbers corrected at 65e491322. Next: line doc, gate --brief log, PR 858 checked, done.
2026-12-25 03:58 UTC: Page's guard (B2, M2) and M1 corrected at aaddcca93. Visits: the reader's visit done under both preloads; the page check (ts) running under both (scratch checks.sh). Next: report.mjs on each, numbers corrected, M3/m2, gate.
2026-12-25 03:54 UTC: Guard at 0b712313c. Running both visits (ts client; no wasm-pack here) under the old and the fixed preload: scratch runs.sh (ingest tools, synth_us rebuilt as the page describes). Next: report.mjs on each, page numbers corrected, M1/M3/m2 on the page.
2026-12-25 03:53 UTC: B2, M2, m3 in the guard at 0b712313c (guard-checks.log). Ingest tools building in scratch (tools.log). Next: rerun both visits (ts only, no wasm-pack) under old and fixed preload; page: M1, M3, m2, numbers.
2026-12-25 03:50 UTC: B1+m1 done in the preload (d6a5fda56), test mutated (no subtraction; last take's length; committed tool: each fails). Next: rerun both visits (ts client only: no wasm-pack here) under the old and the fixed preload, replace page rows, correct the page.
2026-12-25 03:48 UTC: Claimed 03:47; on claude/code-the-product-runs b1caadc78. Next: B1+m1 in lab/coverage/browser-coverage.cjs (the fix belongs in the preload: its run disagrees with its own fns, and m1's split keys hide it from a per-key fix), test case added to browser-coverage.test.mjs.
2026-12-25 03:46 UTC: claimed. Next: the brief.

## Result

done 12-25: `claude/code-the-product-runs` 62bb787a5, PR 858 updated (draft into `claude/release-v0`).
B1 + m1 (d6a5fda56): the preload drops from the run every span of a function no take ran, and keys a script's rows by its length (one row a script); the test gains a function defined after an await. It fails on four mutants and on the preload as first committed. The repro's `return i * 2` is now reported not run.
Rerun (measured): both visits, one 4-core container, headless Chromium, the synthetic set made again from the page's description, ts client only (no wasm-pack: `session-adapter.js` 9 lines not run). Old tool in the same container: 4 091 / 3 364 / 3 612 against the first 4 092 / 3 354 / 3 622. Fixed: 4 060 of 4 820 (84 %, was 85 %); reader's visit 3 264 (68 %, was 70 %); `cache.js` 91 → 80, `viewer.js` 429 → 411. Rows replaced; numbers corrected in place and dated; the pre-registered part untouched; the server's rows kept.
B2, M2, m3 (0b712313c): the owners file and the measurement drivers are out of the product files. The guard also sees `env::var` in the default build, `cfg.x`, and does not count `x: undefined`, key tables or TS fields. `guard-checks.log`: red on a dead owner, green as committed, the mutant passes the dead owner; each new form is red without its owners line. Ten new owners lines: two LAB-FLAGS-OWNED, eight UNCALLED-CODE. Uncaught forms listed on the page.
M1, M3, m2 on the page: the proxy path (about 20 lines, read) moved to "the product's path, not visited"; the visit's scope is `compose.host.yml`'s; the BYOB reader is listed; the refused series reached no server. M4 is the coordinator's, named on the page.
Gate: stops at its prerequisites (no WASM client). By hand, all green: comment budget, line docs (release.md at 12 288), guard, preload test. Links show the same three reds as release-v0. CI did not run (0 check runs on 62bb787a5).
Coordinator: UNCALLED-CODE's brief does not name the eight client options its owners lines now give it.
For the owner: the coverage tool counted some lines as run when they had not run, so the page's share was about one point too high (84 %, not 85 %). The build check also never checked who owns a setting. Both are fixed, and the check now sees three more ways a setting can hide. Nothing for you to decide here.
