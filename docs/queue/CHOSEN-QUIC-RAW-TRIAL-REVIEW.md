state: done
started: 2026-12-27 00:34 UTC
heartbeat: 2026-12-27 00:38 UTC
by: tsMaTf18
outputs: claude/work-ledger 30c695e9be, findings for PR 1018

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

Done 2026-12-27: blind review of `claude/chosen-quic-raw` f0a867cc79 (PR 1018 into `claude/app-docs-gather`); findings `docs/queue/CHOSEN-QUIC-RAW-TRIAL-REVIEW/findings.md`. Not ready to merge.
Held: protocol 20db1d9a4 pushed 24 s before the first run, each amendment in the head of the run it governs; rows recomputed (`recount.py`, served digests from run 52003489333's own dbts_a1.sbnd, leaves from the served PEMs): Android 56/56 exact in all 12 fill and asks visits of both runs, change 56/56 on one connection; both wrong-certificate arms fail (Android local error 0x130 and the server's "error 48"; iOS verify block false on the other certificate's pin, the server's "error 46" 10 of 10); quiche_config_verify_peer(true) with its roots loaded (conn.c:228-229).
B1: the iOS verdict rests on "no documented way" to open stream 0 and take the server's streams, but Apple's iOS 26 `NetworkConnection<QUIC>` documents `openStream` and `inboundStreams` (quoted in the findings) and was not tried: the iOS arm lost to its API until it is run.
m1: the iOS counts leave out run 52000444565 (and 51992028755's round). m2: the iOS mutants fail for missing frames, not the mutation.
Appended CHOSEN-QUIC-RAW-TRIAL-FIX and its review. Line doc 12 261 bytes on a clean scratch merge; gate here stops at prerequisites (no WASM build in this container), log beside the findings; CI's gate does not run on this PR.
