state: done
started: 2026-12-22 22:13 UTC
heartbeat: 2026-12-22 22:24 UTC
by: QyrV44Ug
outputs: claude/quic-patch-out fd0798a64, draft PR 673

## Resume

2026-12-22 22:20 UTC: 2bdbd5897 pushed; handshake before/after rows in docs/queue/QUIC-PATCH-OUT/. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/QUIC-PATCH-OUT/gate.log, line doc, draft PR into claude/release-v0
2026-12-22 22:15 UTC: e2c05eff3 pushed (patch, flag, field, tests out; docs corrected in place). Next: cargo test -p series-server (default and lab-levers) on new and old trees, then scripts/gate.sh --brief
2026-12-22 22:14 UTC: Started on claude/quic-patch-out from release-v0 524e57ed0: removing the patch, flag, field and two tests; next the edits, then the server tests and the gate
2026-12-22 22:13 UTC: claimed. Next: the brief.

## Result

Done: draft PR 673 (`claude/quic-patch-out` `fd0798a64`, into `claude/release-v0`). It removes `patches/quinn-proto-0.11.19-reply-repeated-initial.patch`, its `WHAT` word and its build.rs and Cargo.toml lines, `--reply-repeated-initial`, `TransportTuning.reply_repeated_initial`, and its two tests and their helper. The other patches are untouched and apply.
Evidence kept: transport-conclusions §3 is corrected in place, with `524e57ed0` as the last tree that has the patch; devices.md D4 and paths-inventory S6 are noted too.
Default handshake unchanged, derived: the patched quinn-proto source loses exactly the patch's 36 lines and gains none.
Default handshake unchanged, measured (loopback relay at 25 ms each way, debug builds, 30 dials an arm, interleaved): median 58.4 vs 58.7 ms clean, and 1 059.2 vs 1 059.1 ms with the first flight dropped. Repeats drew only ACKs in both. Rows and probe: `docs/queue/QUIC-PATCH-OUT/`.
Tests: `cargo test -p series-server` passes in the default build and with lab-levers. `a_lost_first_flight_is_repeated_whole` passed 3 of 3.
Gate: stops at its prerequisites here (no WASM client build). The repo, patch, notice and absence steps were run by hand and pass. `check_links` shows 3 unresolved paths, all already on release-v0. No CI run fired on this branch.
In plain words: the server no longer carries its own change to the QUIC library for answering a browser's repeated hello. That change was only ever a lab switch, and it was off. Connections behave exactly as before. The measurements behind it stay in the transport docs.
