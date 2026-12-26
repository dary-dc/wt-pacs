state: done
started: 2026-12-26 02:46 UTC
heartbeat: 2026-12-26 03:40 UTC
by: 7RH1CpCq
outputs: claude/under-page-whole-restart-unheard, adeaf2ea9, PR 956

## Resume

2026-12-26 03:25 UTC: 03:25 CI 51887692332 in its visits; transport design's rule line written, uncommitted until the results. Next as before.
2026-12-26 03:13 UTC: 03:13 waiting on CI 51887692332 (android building); gate log pushed (75c861dbe: prerequisites stop, no wasm-pack). Next as before: artifact into docs/transport/evidence/server-restart/android-51887692332/, Results, design line, line doc, done.
2026-12-26 03:08 UTC: 03:15 30a140b9c, draft PR 956 into claude/under-page-whole-fix-2. Tests green here (series-server, native-client); gate.sh not runnable here (wasm-pack absent, nothing installed). CI 51887692332 (at 8975becde) running; 51888255736 cancelled (a test-only push, same lab code). Next: HOST-less wait on the run: gh api repos/dary-dc/wt-pacs/actions/runs/51887692332 --jq .status; then its artifact into docs/transport/evidence/server-restart/android-51887692332/, Results, design line, line doc.
2026-12-26 03:03 UTC: 03:03 8975becde: protocol pre-registered at ab8209136 (docs/transport/evidence/server-restart.md), CI 51887692332 running (4 restart arms x 3 rounds on Android). Next: while it runs, gate.sh and the draft PR into claude/under-page-whole-fix-2; then fetch the artifact (gh api .../actions/runs/51887692332/artifacts), commit rows under docs/transport/evidence/server-restart/, write Results, line doc docs/lines/native.md, design line.
2026-12-26 02:59 UTC: 03:25 edc17771f: fix (server.rs endpoint_config_from: reset key AND connection-ID key derived from the TLS key; both were per-process: the CID check drops the old CIDs before any reset), test a_restarted_server_resets_its_predecessors_session passes, 3 mutants killed (rows docs/transport/evidence/server-restart/). Next: the ended visit's workflow on this branch (log kept: .out appended), evidence page, gate, draft PR into claude/under-page-whole-fix-2.
2026-12-26 02:50 UTC: 02:58 claimed; branch claude/under-page-whole-restart-unheard pushed at fix-2's tip e94159f0c, nothing new. Read: the restarted server's reset key is random per process (quinn-proto config/mod.rs:186), so the client cannot match its stateless reset; the series server is the product's own binary (server/); the view's tracing goes to stdout (.out), which the restart truncates — why the log was empty. Next: the fix (reset key derived from the TLS key file), a local repro test, then the ended visit on CI.
2026-12-26 02:46 UTC: claimed. Next: the brief.

## Result

Done. `claude/under-page-whole-restart-unheard` `adeaf2ea9`, draft PR 956 into `claude/under-page-whole-fix-2`. Evidence: `docs/transport/evidence/server-restart.md`.
Cause (*theory*, read in quinn-proto 0.11.19): each server process drew its own connection-ID key and its own stateless-reset key. A restarted server, the product's own `series-server`, therefore dropped the old session's packets as `invalid CID` and sent nothing. Keeping the reset key alone is not enough.
Fix: `server.rs` `endpoint_config_from` derives both keys by HMAC from the TLS key the server already loads. There is no new setting.
Restart test (*measured*, local loopback): `a_restarted_server_resets_its_predecessors_session` passes; its 3 mutants fail.
Emulator (*measured*, behaviour only): CI 51887692332, protocol at `ab8209136`, Android 36 emulator, 3 rounds, 4 arms.
- Fix: 6 of 6 rounds ended the view's session within 0.4 s of the server's end, the fill whole within 3.4 s. The view read `reset by peer` in every SIGKILL round and in a SIGTERM round whose close was lost.
- Mutant: held about 30 s in 5 of 6 rounds, with `invalid CID` in the server's log.
The empty log in the earlier rerun is explained: the tracing went to stdout, and the restart truncated that file. Why a SIGTERM close goes unheard is still not shown (no packet capture). The reset now covers that case.
Limits: one emulator on loopback, a runner's times. A new key file at restart (a cert minted at each start, or renewed with a new key) behaves as before.
Nothing more to do here: a lost path is the network-change fix's case. The page's *step* mark over-counted late `shown` answers in 7 rounds; this is a visit fault already named in `under-page-whole.md`, and no reader pays for it (a minor for the gathering row).
Not run here: `scripts/gate.sh`, which needs `wasm-pack` (absent; nothing installed); CI's gate does not run on a PR into this branch. `cargo test -p series-server -p native-client` is green.
For the owner: when the server restarted, a phone mid-download waited 30 s before it noticed. Now the server's keys come from its certificate key, so the new process tells the phone at once and the phone reconnects within about half a second. This holds while the key file stays the same.
