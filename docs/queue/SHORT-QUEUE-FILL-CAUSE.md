state: done
started: 2026-12-27 05:33 UTC
heartbeat: 2026-12-27 05:54 UTC
by: BmpeTVvg
outputs: claude/short-queue-fill-cause 5c8d11a8a, PR 1063; claude/work-ledger docs/queue/SHORT-QUEUE-FILL-CAUSE/page.md

## Resume

2026-12-27 05:52 UTC: Rows pushed ed4642ca1 (q10: neither arm fills, c 29/42/31, cr 41/29/60 frames; q16: all 6 fill 7.4-9.2 s). Next: page results, evidence file docs/transport/evidence/short-queue-loss.md + T2 line on claude/short-queue-fill-cause, line doc, gate, draft PR into claude/release-v0.
2026-12-27 05:44 UTC: Protocol pushed 922d31f1c (ledger docs/queue/SHORT-QUEUE-FILL-CAUSE/page.md). Diagnostic read: every loss in an 11-12 packet burst, same under cubic. Running step 2: rows to /tmp/sq/rows-q10.jsonl, /tmp/sq/rows-q16.jsonl (run.mjs, arms cr,c, open, 3 rounds).
2026-12-27 05:40 UTC: Harness built in /tmp/sq (worktree of claude/first-flight-pause-short-queue b6a80f592, target /tmp/sq/target, telemetry target /tmp/sq/target-tel, series /tmp/sq/series). Sources read (deep RAN buffers). Next: diagnostic visit q10 with cc trace + arrival log; then protocol pushed; then cubic vs cubic-restart q10 3 rounds.
2026-12-27 05:34 UTC: Branch claude/short-queue-fill-cause created at release-v0 2c2fc1849. Next: read quinn pacing (patched/quinn-proto/src/connection/pacing.rs) and restart.rs; then build the release-whole harness from claude/first-flight-pause-short-queue in /tmp/sq and run one q10 visit with --drop-log.
2026-12-27 05:33 UTC: claimed. Next: the brief.

## Result

Done. Page `docs/queue/SHORT-QUEUE-FILL-CAUSE/page.md` (protocol `922d31f1c` pushed before the first counted row; rows and diagnostic logs beside it, `ed4642ca1`).
Read on two diagnostic visits (telemetry build, per-arrival relay log): every overflow behind `--queue-pkts 10` falls in a burst of 11+ packets arriving within ~100 µs; none in a burst of ≤ 10. Relay read lag p99 143 µs, so the bursts are the server's. Plain `cubic` is the same; `restart.rs`'s rebuild never fires (91 of 95 events a 0.7 × cut, 4 none).
Source: quinn-proto 0.11.19 `pacing.rs` bursts `window × 2 ms / RTT` clamped to 10–256 MTUs: 10 MTUs below ~334 KB of window; a mid-burst refill admits an 11th.
Measured, 3 rounds interleaved, `open`, cellular: behind 10 packets `cubic-restart` 41/29/60 of 64 frames in 60 s, `cubic` 29/42/31 (P1 held); behind 16 packets both fill in 7.4–9.2 s (P2 held).
Cause: quinn's minimum pacing burst against a 10-packet FIFO; not the controller, not the relay. No fix owed in `server/src/transport/`: the floor is quinn-proto's private `MIN_BURST_SIZE`, and sourced radio queues are far deeper (Prause & Akselrod, ITC 36: "a queue size of 3000 packets ... the typical bottleneck buffer size in a real RAN"; Irazabal et al., IEEE Access; Ericsson Technology Review). Not sourced: Wi-Fi access points' queues.
Branch `claude/short-queue-fill-cause` `5c8d11a8a` (docs only: `docs/transport/evidence/short-queue-loss.md`, T2's line in `design.md`, line doc), draft PR 1063 into `claude/release-v0`.
Gate: `--quick` stops at prerequisites (no WASM client in this container); check_links (3 unresolved, as on the base), comment budget and line-doc sizes pass; CI not read.
Scope: one 4-core cloud container, headless Chromium, a userspace relay, one flow, one synthetic series; no phone, no real path; container times only between interleaved arms.
For the owner, in plain words: behind a link buffer of only 10 packets, the server's network library sends packets in clumps of 10, sometimes 11. The 11th is dropped, and the sender treats every drop as congestion and slows to about 4 % of the link. Our controller is not the cause: stock Cubic does the same. With 16 packets of buffer both fill in about 8 s. Mobile networks keep buffers hundreds to thousands of packets deep, so readers should not meet this, and nothing in the code changes.
