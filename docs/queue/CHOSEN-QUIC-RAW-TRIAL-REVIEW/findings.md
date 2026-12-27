# CHOSEN-QUIC-RAW-TRIAL-REVIEW: findings (2026-12-27)

Blind review of `claude/chosen-quic-raw` at `f0a867cc79` (PR 1018 into `claude/app-docs-gather` at `863b412e62`), against
the row's brief and plan and the queue's §Reviews. The reviewer wrote none of the work.

## What was checked, and how

1. **The protocol was pushed before the first counted run** (*read*, commit and run times): `20db1d9a47` at 18:30:31 UTC;
   the first run (51990216603, cancelled) was created at 18:30:55. The first amendment is in `374d013ae3`, the head of run
   52000444565; the second is in `475fd1ff12`, the head of run 52003489333. Each lands with or before the run it governs. Held.
2. **The rows recomputed** (*measured*, `recount.py` beside this file, output `recount.txt`): the served digests from
   the series itself, `dbts_a1.sbnd` from run 52003489333's `demo-series` artifact (SHA-256 `7ef50903a859f644…`, 56 frames),
   not from `verdict.py`; each leaf hash recomputed from the served PEMs. Android, runs 52000444565 and 52003489333: fill
   and asks 56/56 exact in all 12 visits, each leaf the rooted server's; wrong-cert and product-cert 0 sessions opened in
   all 12; change 56/56, one connection. Run 52000444565's frames match run 52003489333's series, so both runs served the
   same bytes. iOS: every fill and asks visit 0/56; every wrong-cert visit refused. These agree with the page **except
   the iOS counts** (m1).
3. **Both wrong-certificate arms read failing** (*read*, raw rows and server logs): Android, the session's own record
   `local_error.code` 304 (0x130), the roots loaded (no "did not load" note in any record), and the server's log "error 48"
   three times per run per server; iOS, the verify block ran (`checked: 1`), saw the product's leaf, was given the other
   certificate's hash as the pin (`Visit.swift:125`) and answered false (`:96`); the server's log "error 46" once per
   wrong-cert visit, 10 in all. Held on both.
4. **quiche's check turned on** (*read*, `lab/chosen-quic-raw/android/jni/conn.c:228-229`):
   `quiche_config_verify_peer(c->config, true)` then `quiche_config_load_verify_locations_from_file`; no path sets it false.
   Held.
5. **The claims inside the fixtures:** behaviour only, no time quoted; the limits section names one image, one runtime,
   loopback and one emulated move. Held, but for B1.
6. **Line-doc size on the merged tree** (`--no-ff` scratch merge onto `claude/app-docs-gather`): `docs/lines/app.md`
   12 261 bytes, within 12 288; the merge is clean. Gate there: `scripts/gate.sh --quick` stops at prerequisites (no WASM
   client build in this container; nothing installed), `gate.log` beside this file; CI's gate does not run on a PR not
   into `claude/release-v0`.

## Blocker

**B1. The iOS arm lost to its implementation: the API made for this was not tried.** The page's verdict for the iPhone,
"not viable as the server stands", rests on "no documented way to write the connection's first bidirectional stream and
also take the server's streams". That holds for the API tried (`NWConnectionGroup` over `NWMultiplexGroup`, and a plain
`NWConnection`), not for Network.framework on the runtime the run used (iOS 26.5). Apple's reference for
`NetworkConnection` (*source*, developer.apple.com/documentation/network/networkconnection, availability "iOS: 26.0.0 -"),
quoted verbatim:

* `func openStream(directionality: QUICStream.Directionality) async throws -> QUIC.Stream<QUICStream>`: "Initiate a new
  data stream over QUIC. When invoked with no parameters, the default stream type will be bidirectional."
* `func inboundStreams((QUIC.Stream<QUICStream>) async throws -> Void) async throws`: "Handle inbound streams and provide
  a closure on which callback handlers will be executed. When the `NetworkConnection<QUIC>` state moves to `ready`, the
  internal listener is registered with the system and can receive incoming streams on the multiplexing instance."

One connection that both opens a bidirectional stream and takes the server's streams is the very pair the probes found
missing. *Theory*, not checked: its first `openStream` is client bidirectional stream 0, which the server reads. Until it
is run, the iOS verdict and the server change 1 of "What turning `--raw-quic` on would ask" are not supported. Fix row
CHOSEN-QUIC-RAW-TRIAL-FIX.

## Minors

* **m1. The iOS counts leave out a counted run.** The iOS table cites runs 51996103093 and 52003489333 ("refused in all
  6"), and the status Result "12 counted visits"; the rows hold three runs of three iOS rounds, 51996103093, 52000444565 and
  52003489333 (18 fill and asks visits, 9 wrong-cert, all refused), plus run 51992028755's one round (2 and 1, cancelled
  after it). The verdict does not move; the counts and the "Every counted visit ran" line should name all four.
* **m2. The iOS mutants prove nothing.** With 0 frames held, `mutants.sh`'s "frame altered" and "leaf altered" fail the
  verdict for the missing frames, not for the mutation (`run-*-ios/mutants.txt`). The page says so for no system; one
  clause would.

## Verdict

Not ready to merge: B1. The Android result stands as measured (the rows recompute, the check is on, the wrong
certificate fails); the iOS result is a loss to the API chosen until the iOS 26 API is run once.
