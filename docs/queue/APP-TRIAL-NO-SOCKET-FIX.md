state: done
started: 2026-12-23 11:21 UTC
heartbeat: 2026-12-23 11:40 UTC
by: 8q9fpPtP
outputs: claude/app-trial-no-socket, 63d2333c8, PR 735

## Resume

2026-12-23 11:37 UTC: B1, M1, M2, m1-m3 pushed at 9bb7b1b45 (page, line doc, netlogs, netlog_migration.py). Next: scratch merge onto claude/viewer-in-app-shell: check_personal_paths, check_links, comment_budget, line-doc size; gate --quick; PR 735 body; done.
2026-12-23 11:36 UTC: B1 5f0c2d42e; M2 code 34162cc55 (/close dropped, fake re-chunks; mutants a-g all killed, list in scratch mutants.txt: a 21 fail+crash, b 1, c 13, d 3, e 1, f 9, g 2). Next: page edits for M1 (stock drops 1003-1186/returns 1005-2107 ms, snapshot 1003-1112/1002-1688), M2 mutants, m1 netlog (round 9 both WebViews: QUIC_CONNECTION_MIGRATION_SUCCESS etc; commit the two netlogs from artifact no-socket-h3), m2, m3 (run 51291032385 cancelled: h3 success, android cancelled, ios skipped), B1 note; then scratch merge checks, gate --quick.
2026-12-23 11:22 UTC: B1 done at 5f0c2d42e (log traceback cut, workflow homes from $HOME, lab_get.rs linked; pushes touching code carry [skip ci] so the trial's workflow does not rerun). Next: M2 (fake-app.ts re-chunk, /close), then M1, m1 (counted run's netlogs from artifact no-socket-h3 show QUIC_CONNECTION_MIGRATION_SUCCESS in round 9), m2, m3, page.
2026-12-23 11:21 UTC: claimed. Next: the brief.

## Result

Done on `claude/app-trial-no-socket` at `63d2333c8` (from `ce32f9143`), draft PR 735 updated; no emulator rerun (code commits `[skip ci]`, no workflow run started).
B1: the setup log's traceback cut (error kept); the HTTP/3 job's `/home/runner` homes, also caught by the check, taken from `$HOME`; `lab_get.rs` linked at `8c7d66454`. On the merge onto `claude/viewer-in-app-shell` (scratch): no personal path; 3 unresolved links (the base's).
M1 (measured, `longest_silence_ms`): 133 drops 1003–1186 ms, returns 1005–2107; 162 drops 1003–1112, returns 1002–1688; "1.50–2.11 s" corrected in place.
M2: the scheme's close is its abort (`/close` dropped: carrier, `Shell.swift`, fake; that WebKit stops the task on abort is theory, not run). The fake cuts records at seeded boundaries, headers included; media payloads stay one piece (a clause counts reads per chunk), so a split payload is not driven.
Mutants, each on its link: header-split guard removed 21 fail; abort removed 1; big-endian length 13; credit never returned 3; slice made a view 1; port close ignored 9; 4000 offset dropped 2. All killed.
m1 (measured, the last round per WebView only): the kept net logs show Chromium's own QUIC migration (`…_SUCCESS` on the new network, `…_SUCCESS_AFTER_PROBING` on return); the verdict says so. m2, m3 stated.
Also found: the contract did not type-check at `ce32f9143` (`run.ts` parse, `appOptions`' `wsUrl`): fixed, `tsc` clean on the gate's four configs.
Checked: contract on ts, ws, app-port, app-shared, app-scheme all pass (WASM client stubbed, not built); comment budget ok; `native.md` 10 416 bytes (`release.md` 12 676 is the base's, over before this branch).
Not run: `scripts/gate.sh --quick` stops at its prerequisites here (no WASM build, no wasm-pack); its other steps not run.
Fixtures: CI's Android 16 x86_64 emulator, WebView 133 and 162, the counted run 51294237620's rows and artifacts; behaviour only, no phone's time.
In plain words: the review's three problems are fixed in the write-up and the test model without rerunning the emulators. The page now gives the gap numbers the data really shows, the iPhone link's close is simpler, the test model now cuts data at random places as a real iPhone may, and every deliberate break we tried is caught. Android's own HTTP/3 connection is confirmed to move by Chromium's built-in migration, in the one round per web view whose log was kept. Next: the fixes' blind review.
