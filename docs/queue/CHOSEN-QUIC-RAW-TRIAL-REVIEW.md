state: started
started: 2026-12-27 00:34 UTC
heartbeat: 2026-12-27 00:34 UTC
by: tsMaTf18
outputs: (none yet)

## Plan

Decided: whether PR 1018 (`claude/chosen-quic-raw` f0a867cc7, `docs/app/evidence/chosen-quic-raw.md`) is ready to merge into `claude/app-docs-gather`.
1. Protocol pushed before the first counted run: 20db1d9a4 precedes every counted run's commit; the two amendments land before the runs they govern (commit times vs the runs' head_sha and created_at).
2. Rows recomputed: a script reads `docs/app/evidence/chosen-quic-raw/run-*` and recounts frames exact, visits, refusals per arm; compared with the page's Results line by line.
3. Both wrong-certificate arms read failing: the Android arm's handshake error and the iOS arm's verify-block refusal, in the raw rows and server logs, not only the verdict line.
4. quiche's check read turned on: the JNI C calls `quiche_config_verify_peer(cfg, true)` and loads the pinned root; no path turns it off.
5. Claims inside the fixtures (emulator/simulator, behaviour only, no time); any arm below its best (iOS: the probes tried).
6. Gate in a scratch merge onto claude/app-docs-gather (line-doc size). End: ready to merge, or fix rows appended.

## Resume

2026-12-27 00:34 UTC: claimed. Next: the brief.

## Result
