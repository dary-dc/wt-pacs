state: done
started: 2026-12-22 23:05 UTC
heartbeat: 2026-12-22 23:08 UTC
by: hATCTmvE
outputs: claude/one-downloader e5015c2c8, PR 672

## Resume

2026-12-22 23:07 UTC: 2026-12-22 23:07 UTC: fix pushed e5015c2c8 on claude/one-downloader (B1, m1-m5); next: gate --quick to ledger log, PR 672 body note, done
2026-12-22 23:06 UTC: 2026-12-22 23:06 UTC: sources rechecked (decodersAtStart absent at 524e57ed0; connection-migration.md pooling; relay default cubic-restart at 6941f78f6; C not on exact-pauses-fill f4faf35c4); next: edit docs/client/evidence/one-downloader.md B1, m1-m5, design.md line, push claude/one-downloader
2026-12-22 23:05 UTC: claimed. Next: the brief.

## Result

Done: `docs/client/evidence/one-downloader.md` corrected in place, dated, on `claude/one-downloader` `e5015c2c8`; draft PR 672 (into `claude/release-v0`) body updated; `design.md`'s Open line and `docs/lines/client.md`'s owed run follow. Docs only, nothing built or run.
B1 (read): `decodersAtStart` occurs nowhere in `client/` at `524e57ed0`; `823a5b45f` is not its ancestor and calls the setting "proposed as the default, not made". §2's (c) memory cell and §4's first sentence now say (c) spares the worker, the session and today the decoder (4.3 MB on `dbts_a1`, measured there; worker and session not measured), and that the lazy decoder would take the decoder's share without a dial if made the default.
m1 (theory): (c)'s variant, opened at the earlier of the fill's end and the first press, named and dropped: its dial still falls on the press during the fill.
m2: J closed on Chrome Platform Status's "does not use … socket pooling", through `docs/transport/evidence/connection-migration.md` §2. m3: S6's "buffered on that connection; nothing else", not S5. m4: (b) keeps a WebSocket a series (WIRE §The WebSocket mapping), so its fallback is unchanged. m5 (read): C is on neither `claude/release-v0` nor `claude/exact-pauses-fill` `f4faf35c4`, so it is ported onto the pause's tree; the relay takes `TransportTuning`, default `cubic-restart` at `6941f78f6`, so it runs with `--congestion bbr`.
Verdict restated, unchanged: (a) gives the reader nothing; (c) and its variant are dropped for the dial on the press during the fill; (b) alone can shorten the press, after the pause measurement's verdict.
Fixtures and limits: none run; the 4.3 MB is one DBT volume, loopback, SwiftShader; nothing on a phone.
Gate: `--quick` stops at the WASM prerequisite (not in this container, not installed by rule); comment budget green. Log `docs/queue/ONE-DOWNLOADER-FIX/gate.log`.
For the owner: the page said the lossless decoder already starts only when needed. It does not, in the product: that is a lab setting not yet made the default. So opening the lossless connection only on the first press would save a little more than the page said, but the decoder part can be saved on its own, without delaying the press. The conclusion holds: nothing to build now; one lab re-run after the pause measurement decides whether one connection for both series is worth it.
