state: done
started: 2026-12-24 06:28 UTC
heartbeat: 2026-12-24 07:23 UTC
by: VL2mQFNV
outputs: claude/idle-session-redial, 04ade207c, PR 814

## Resume

2026-12-24 07:22 UTC: Rows committed (run 51528024948): a 2 dials/visit, b 1, waits tie at the visit's 50 ms poll; plain visits 0 idle redials (PR 813: 4 each). Next: verdict in the evidence page, design.md, lines/native.md, draft PR, result.
2026-12-24 07:12 UTC: Run 51528024948 still in the visits (waiting, background poll). Gate parts native and lab green locally; product part needs wasm-pack, not here. Next: artifact rows into docs/native/evidence/idle-session-redial/, verdict, design.md, lines/native.md, draft PR.
2026-12-24 06:53 UTC: Run 51528024948: builds green, idle visits running. Local: native-client decode+view tests 15/15 and 40/40 green; one hang in a run at 06:36 not reproduced (named in the result). Full gate cannot run here (no wasm-pack: not installed by rule); CI's gate is read after the PR. Next: draft PR, then rows and verdict.
2026-12-24 06:36 UTC: Protocol cb8205506 pushed before the run; workflow 144119210 run 51528024948 in progress. Next: read its artifact (gh api runs/51528024948/artifacts), commit rows under docs/native/evidence/idle-session-redial/, verdict; meanwhile the gate.
2026-12-24 06:33 UTC: 3b87bcb95 pushed: (a) in native_client::view::sessions, three cores call it, test an_idle_viewer_dials_no_new_session passes 5/5, mutated fails. Next: protocol page docs/native/evidence/idle-session-redial.md, then workflow .github/workflows/idle-session-redial.yml (emulator, (a) vs (b) interleaved, plain visits + sessions.py).
2026-12-24 06:30 UTC: Started: branch claude/idle-session-redial from release-v0 8d8f81d40, nothing pushed yet. Next: (a) the sessions loop waits on a want not held before redialling, moved once into native_client::view with a test; protocol page docs/native/evidence/idle-session-redial.md; an emulator workflow (a) vs (b) interleaved.
2026-12-24 06:28 UTC: claimed. Next: the brief.

## Result

Done. Branch `claude/idle-session-redial` at `04ade207c`, draft PR 814 into `claude/release-v0`.
* Fix (a): the three trial cores' identical session loops are one, `native_client::view::sessions`; after a session ends it dials again only once the want (frames not held) is not empty. 212 lines out, 126 in.
* Check: `view::tests::an_idle_viewer_dials_no_new_session` (server idle 300 ms; one session through three idle timeouts; next ask answered on one dial); mutated to the old loop it fails. 15/15 and 40/40 green locally; one earlier `decode:: view::` run hung at 06:36 and was not reproduced in 55 runs (which test unknown).
* Measured (protocol pushed first at `cb8205506`; run 51528024948 at `144119210`; one Android 36 emulator, Compose, loopback, behaviour only): a vs b (a + quinn keep-alive 10 s), 12 visits interleaved, seeded. Next ask after 60 s idle: a median 151.6 ms, b 176.7 ms, read to the visit's 50 ms poll: a tie, so a (simpler) wins. a: 2 sessions a visit, none dialled while idle; b: 1, never ended. Datagrams a visit b/a 1.00x.
* Compose's 3 plain visits rerun on a: one session each (47 800-47 914 datagrams, all 56 frames), no "accept control bidi: timed out" connection; PR 813's twins had four each.
* Gate: parts native and lab green here; product part not run (no wasm-pack in the container; not installed by rule).
* Docs: `docs/native/evidence/idle-session-redial.md` (protocol, rows, verdict), `docs/native/design.md` §Decided, `docs/lines/native.md`.
For the owner: the app no longer reconnects every 30 s while nobody is asking for images; it reconnects when the reader next asks. Keeping one connection alive instead was no faster on the emulator. On a phone the first image after a long pause may wait one extra round trip: not measured.
