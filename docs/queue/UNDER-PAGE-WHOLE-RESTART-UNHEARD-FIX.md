state: done
started: 2026-12-26 10:16 UTC
heartbeat: 2026-12-26 10:44 UTC
by: zDzgkrYe
outputs: claude/under-page-whole-restart-unheard b572631a6, PR 956 (draft, updated); ledger 30f0889d7

## Resume

2026-12-26 10:43 UTC: b572631a6: results, corrected verdict, design line, line doc pushed. Next: gate (brief), append follow-on row QUIET-CLIENT-AT-RESTART + review, PR 956 body, done.
2026-12-26 10:42 UTC: CI 51933695989 done: killed-gap passed 3/3 (prediction refuted, keep-alive not applied). Writing: rows + results + corrected verdict on server-restart.md, keep-alive.patch kept as evidence; next: design.md/line doc, follow-on row, PR 956 body, gate.
2026-12-26 10:39 UTC: CI 51933695989 in The visits (10:39). Keep-alive work still unpushed in the tree (see previous line). Next: rows per process.
2026-12-26 10:25 UTC: da758ff9c: local keep-alive test/mutant/price pushed (docs). Working tree holds the keep-alive (KEEP_ALIVE 1 s in client/native/src/transport.rs connect) + test a_quiet_session_is_reset_by_a_server_restarted_after_a_gap + Killable helper, unpushed until CI 51933695989 ends. Next: read that run's rows per process.
2026-12-26 10:19 UTC: 816e522ac: killed-gap arm pushed; CI 51933695989 running (~35 min). Next: its rows -> per-process table; meanwhile the keep-alive and a gap restart test prepared locally (not pushed until the run ends, a code push would start another run).
2026-12-26 10:18 UTC: 9429c7644: gap protocol pushed (docs only; its author was the container default, config fixed after). Next: killed-gap arm in whole.sh, verdict.py serverUpMs, workflow VISITS, push -> CI.
2026-12-26 10:16 UTC: claimed; plan from the brief. Next: gap arm protocol on server-restart.md, then killed-gap in whole.sh VISITS, push, read CI.
2026-12-26 10:16 UTC: claimed. Next: the brief.

## Result

Done. B1 answered by the rows, per process. The gap arm's protocol is at `9429c7644`, pushed before CI 51933695989 at `816e522ac` (Android 36 emulator, loopback, behaviour only).
*Measured:* `killed-gap` (SIGKILL, the new server 2 s later, no ask) was reset 3 of 3, 0.1 to 0.6 s after the new server was up, and the fill was whole within 3.7 s of the end. Every restarted server logged one reset and no `invalid CID`. The prediction (nothing sent, so 30 s) is refuted, and the keep-alive is not applied. `killed` failed only `before.step` (the known visit fault), so the run exits 1.
Not reached: a client with nothing unacknowledged when its server dies, which is what a lost SIGTERM close leaves. Locally (Linux loopback) a quiet-session test held 3 of 3. The keep-alive (1 s) is kept as `keep-alive.patch` with that test. It passes 5 of 5, its mutant is killed 3 of 3, and it costs 38 B/s up and 35 B/s down. Appended: QUIET-CLIENT-AT-RESTART and its review.
Corrected in place: the first verdict, the owner's paragraph, and m1 to m3 (`whole.sh` now starts a fresh server for every visit and heads each process's log). Also the design's decision line and `docs/lines/native.md`. Rows: `docs/transport/evidence/server-restart/android-51933695989-816e522ac/`. PR 956 body updated.
Not run: `scripts/gate.sh` stops at its prerequisites (no `wasm-pack`) and CI's gate does not run on this PR. `cargo test -p series-server -p native-client` is green. `docs/lines/release.md` is over its size from the base and was left as it is. Commit `9429c7644` carries the container's default author (pushed before the config was set; not rewritten).
For the owner: killed in a deploy and back 2 s later, the server still told the phone at once that its old connection was gone, and the phone reconnected within a second. One narrower case is left. If the old server's goodbye is lost, the phone has nothing left to retry and waits 30 s. A one-line fix is ready: the phone pings once a second, about 70 bytes a second each way. It also keeps every open view's connection awake, so it is measured next before it lands.
