state: done
started: 2026-12-21 14:03 UTC
heartbeat: 2026-12-21 14:32 UTC
by: VjU9CfcW
outputs: claude/native-migration-cli d86ab0b3a, PR 585

## Resume

2026-12-21 14:29 UTC: d86ab0b3a: draft PR 585 into claude/release-v0; gate stops at prerequisites (no wasm-pack), log pushed. Next: read CI on PR 585, then ledger.py done.
2026-12-21 14:19 UTC: d86ab0b3a: README, Android aarch64 build done here (NDK r27c), line doc. Next: gate --brief --quick --no-browser, PR into claude/release-v0, done.
2026-12-21 14:15 UTC: 14b89f296: emulated switch runs here (netns, 7 runs, all done; rows in lab/switch-client/rows/2026-12-21). Next: Android aarch64 build (NDK), README, line doc, PR.
2026-12-21 14:13 UTC: 958c4bbfd: 5 tests pass, 8 mutants each fail a test (M1-M7, M2b). Next: netns emulated run (lab/switch-client/emulate.sh), README, Android build, line doc, PR.
2026-12-21 14:09 UTC: 9f0829f0b: crate lab/switch-client builds (both modes, both triggers, rows). Next: loopback tests (forced change, both modes), then the netns emulated run (scripts in lab/switch-client/), README, Android build, line doc, PR.
2026-12-21 14:03 UTC: claimed. Next: the brief.

## Result

Done: `lab/switch-client/` on `claude/native-migration-cli` (d86ab0b3a), draft PR 585 into `claude/release-v0`, not merged.
One binary on the server's quinn over raw QUIC (server unchanged): `--mode reconnect|migrate` differ only in the step after a change (new connection from a new socket, 0-RTT on or off; or `Endpoint::rebind_abstract` onto it); `--trigger os` (rtnetlink) or `stall`; `--ask pace|fill`; one row per event (change seen, move or dial, new socket's first datagram in, each frame's first and last byte, bytes received twice, UDP bytes in).
Checked: 5 tests pass; 8 mutants each fail one. Emulated switch in network namespaces (two veth links, route moved, first link down) ran here: 7 runs, both modes, both triggers, every frame whole (rows in `lab/switch-client/rows/2026-12-21/`). Measured: it works, nothing more (one run per cell, unshaped veth, debug builds, synthetic 64 x 256 KiB frames).
Built for Linux x86_64 and Android aarch64 (NDK r27c) here; not run on a device; whether an Android app (not `adb shell`) may open the rtnetlink watch is not checked.
Gate: stops at its prerequisites here (no wasm-pack, so no WASM pkg); no gate step builds this crate; comment budget ok; no CI run on the branch.
Found (observed): `--zero-rtt` reconnects in 1-RTT against today's server (`0rtt_unavailable`); the server's code names no early-data setting (read, not traced).
In plain words: the tool that lets a phone or laptop compare "reconnect after a network switch" with "move the same connection" now exists and works on an emulated switch; it measures nothing yet.
Owner decision: whether the server should allow 0-RTT, so the reconnect arm can be measured with it (a server change, outside this row).
