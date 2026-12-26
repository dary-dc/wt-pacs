state: done
started: 2026-12-26 10:03 UTC
heartbeat: 2026-12-26 10:26 UTC
by: qRSLYaEF
outputs: docs/queue/NATIVE-CLIENT-LONG-READ-REVIEW/findings.md; reviewed claude/native-client-long-read c5908dd32, PR 932

## Plan

Review of `claude/native-client-long-read` c5908dd32 (PR 932) against NATIVE-CLIENT-LONG-READ's brief and §Reviews (code).
1. The claim rerun: `a_quiet_session_outlives_the_idle_timeout` passes on c5908dd32, fails on c86961e9b (TimedOut).
2. The mutants redone: KEEP_ALIVE line out; KEEP_ALIVE set at or above the 30 s idle (expect fail); test's quiet below idle (expect the test to stop showing anything).
3. The quinn quotes rechecked verbatim in quinn-proto 0.11.19 from the cargo registry; the 30 s defaults and Chromium's 15 s rechecked against their sources in the repo.
4. Nothing outside the brief changed: each of the 7 files' hunks read; `view.rs` and the two evidence corrections justified.
5. The simpler form looked for (constant vs. config, test cost 35 s in the suite).
6. Gate on the branch (`scripts/gate.sh --brief`), and the line-doc size step on a scratch merge into `claude/release-v0`.
Ends "ready to merge: branch, commit" or fix rows; not merged.

## Resume

2026-12-26 10:17 UTC: 11:00 UTC: findings.md pushed (643b713a4), no blocker, m1-m4. Next: merged-tree gate (scratch worktree, --parts native,lab) result into Result, then ledger.py done
2026-12-26 10:14 UTC: 10:45 UTC: CI green on c5908dd32 (gate product/native/lab, deploy); local gate --parts native,lab: one server test (a_silent_websocket_peer_is_dropped_at_the_handshake_deadline, server untouched) failed under load, 3/3 alone; product part needs wasm-pack, absent. Scratch merge onto release-v0 2c2fc1849 clean, line docs within. Next: gate native,lab on the merged tree, findings.md, done
2026-12-26 10:09 UTC: 10:25 UTC: claim rerun (pass at c5908dd32 35.0 s; c86961e9b fails TimedOut), mutants redone (line out fails; 31 s fails; 29 s passes), quinn 0.11.19 quotes and lines hold, files read. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/NATIVE-CLIENT-LONG-READ-REVIEW/gate.log on review-ncl (c5908dd32), scratch merge into release-v0 for the line-doc size step, findings.md
2026-12-26 10:03 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/native-client-long-read`, `c5908dd32` (draft PR 932 into `claude/release-v0`); not merged here.
Claim rerun (*measured*, behaviour only; cloud container, loopback, server defaults, debug): the test passes on `c5908dd32` (35.0 s), fails on `c86961e9b` with `TimedOut`.
Mutants: the line out and 31 s fail; 29 s passes (loopback loses no ping, so 15 s against 29 s is *theory*, m4).
quinn-proto 0.11.19 quotes and lines (`config/transport.rs:263–265, 376, 392`; `connection/mod.rs:1205, 1946, 2003–2008`) hold verbatim; RFC 9000 §10.1's minimum holds.
Nothing outside the brief; one constant and one line is the simplest form; `lab/switch-client/` untouched.
CI on `c5908dd32` green (gate product/native/lab, deploy). Here: gate native,lab on the branch had one series-server timing test fail (server untouched; 3/3 alone); on the scratch merge onto `2c2fc1849`, no conflict, line docs within, GATE OK native,lab. Product part not run here (no `wasm-pack`).
Minors m1–m4 for the gathering row (design.md row 54 not rewritten in place; two line-doc links cut; `docs/defaults.md:37` "quinn's source not read"; the test's 35 s): `docs/queue/NATIVE-CLIENT-LONG-READ-REVIEW/findings.md`.
Line doc: nothing pushed (no output branch of this row's own); `docs/lines/native.md`'s "review owed" changes at the merge.
For the owner: the native client no longer drops its connection while a reader looks at one picture; its battery cost on a phone is theory until KEEP-ALIVE-IDLE-CELL-FIX measures it.
