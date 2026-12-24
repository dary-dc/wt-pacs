state: done
started: 2026-12-24 03:40 UTC
heartbeat: 2026-12-24 04:13 UTC
by: AnmX7X57
outputs: claude/reports-in-server-build, b2fd25117, PR 795

## Resume

2026-12-24 04:11 UTC: line doc b2fd25117; server tests (plain, telemetry) running; next PR 795 body, done
2026-12-24 04:07 UTC: all fixes pushed 146194f8d incl. lab/Cargo.lock (stale since 77ada80fa); rerunning gate --parts lab,native (product part needs the WASM client, not buildable here); next line doc, PR body, done
2026-12-24 03:56 UTC: B1 B2 m1-m6 pushed 7770253e7; next gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/REPORTS-IN-SERVER-BUILD-FIX/gate.log), line doc, PR 795 body
2026-12-24 03:55 UTC: B1 B2 m1-m5 pushed a6f417abc, 5 survivors now caught, dry run passed; next m6 wording, full server/deploy tests, gate, line doc
2026-12-24 03:46 UTC: B1 B2 m3 m4 m5 pushed fdeb273b7; dry run running in scratch worktree; next m1 m2 tests, m6 wording
2026-12-24 03:41 UTC: B2 edit 04001f3f3, dry run owed; next m1-m6
2026-12-24 03:41 UTC: B1 done e558cdc8f; next B2 lab/phone/viewer_cells_dry.sh
2026-12-24 03:40 UTC: claimed; on claude/reports-in-server-build 77ada80fa; next B1 (server-start.sh VISIT_REPORTS default 0), B2, m1-m6
2026-12-24 03:40 UTC: claimed. Next: the brief.

## Result

Done on `claude/reports-in-server-build` `b2fd25117` (draft PR 795, body updated). Behaviour only, this cloud container, loopback; nothing deployed or merged.
* **B1** (`e558cdc8f`): `server-start.sh` keeps reports only at `VISIT_REPORTS=1`; compose's `server` is the one service that sets it. `docker compose --profile pair config` gives `exact` only CLIENT RESTART_AFTER SERIES WT_URL, so it gets no `--reports` and no `reports_url`. The new cases in `server_start_test.sh` and `compose_test.py` fail on the old default (mutated), and `docs/defaults.md` says so.
* **B2** (`04001f3f3`): the phone dry run's series servers keep reports under `$OUT/reports` and name `reports_url`; `--visit-reports` is gone. The dry run passed once (OpenJPH 0.31.0 at its pin, built in scratch; "no visit report sent"), and its check fails when a `visits-*.log` exists.
* **m1, m2** (`a6f417abc`): four tests (a head or body cut short let go at HANDSHAKE, 503 at the day's cap, a full writer queue, eviction past ADDRESSES). The review's five surviving mutants are each caught now.
* **m3**: `time` moved from a dev-dependency to a dependency; `utc` is now 4 lines (a mutant caught); no new package in either lock. **m4, m5**: the dead name and the stale docs fixed. **m6**: the timing page corrected in place. A2 had two fills between the modes, 247 and 252 ms, and the page's "A2 8" counts 252 as slow (7 over 260 ms; p ≈ 0.08, derived).
* Found outside the findings: `lab/Cargo.lock` had been stale since the build added hyper, so the gate's lab part failed. It is fixed in `146194f8d`; `time` adds no package.
* Checked: `cargo test -p series-server` (lib 176 passed, 4 ignored) and with `telemetry`; the four deploy tests; the comment budget; line docs within 12 288 bytes (release.md at exactly 12 288); `gate.sh --parts lab,native` green (log on the ledger). **Not run here:** the gate's product part, which needs the WASM client (installing the wasm32 target and binaryen is forbidden to a worker). CI's gate does not run on this branch, so the review must run it on the merged tree.
For the owner: the exact server no longer keeps reports nobody can switch off, and the phone dry run starts again. Nothing waits on you; the fix review is next.
