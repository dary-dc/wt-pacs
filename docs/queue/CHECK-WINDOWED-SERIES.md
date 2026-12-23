state: done
started: 2026-12-23 19:04 UTC
heartbeat: 2026-12-23 19:40 UTC
by: 2FFzavXP
outputs: claude/check-windowed-series b60715f14, PR 773

## Resume

2026-12-23 19:28 UTC: b60715f14: line doc within its bound; gate rerun running (first red only on run_check.sh's comment budget, fixed); next: draft PR into claude/release-v0, done
2026-12-23 19:26 UTC: 693d0a247: comment budget fixed (first gate red on run_check.sh's budget only), line doc updated; next: gate rerun with --brief --log into the ledger tree, then draft PR into claude/release-v0, then done
2026-12-23 19:16 UTC: mutants red (window frame dropped, whole-series keeps nothing, half window); gate arm + README at HEAD of claude/check-windowed-series; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/CHECK-WINDOWED-SERIES/gate.log, line doc, line-doc size step on a merge with claude/release-v0, draft PR into claude/release-v0
2026-12-23 19:14 UTC: step (2) built at c212bf700 on claude/check-windowed-series, green on the 40-frame wide fixture under every preset and --url; next: mutants (a window frame dropped in Controller.take, whole-series keepMs 0, budget halved), README §The viewer, run_check.sh arm, gate, PR
2026-12-23 19:12 UTC: step (1) done: docs/queue/CHECK-WINDOWED-SERIES/reproduce.md, the address preset is honoured, no product fault; next: step (2) in check.mjs/lab/viewer: expect the fill the preset asks (progress total), readbacks of held frames, whole-series every frame on the device; mutant a window frame missing
2026-12-23 19:05 UTC: branch made at claude/release-v0 f893d7743, nothing else yet; next: build (cargo series-server, pack-series, vendor, transport wasm) and reproduce step (1) on a series wider than the window (frames from client/contract/frames/grey-16.j2c, metadata 2048x2048 so the window is 32 of 40)
2026-12-23 19:04 UTC: claimed. Next: the brief.

## Result

Done: draft PR 773, `claude/check-windowed-series` b60715f14, into `claude/release-v0`.
(1) Measured on a stand-in (40 frames of the contract's 160×160 grey codestream, with metadata saying 2048×2048 so the window is 32; loopback; SwiftShader; behaviour only). `?preset=whole-series` in the address is honoured: the strip moves the 8 frames past the window from "not asked for" to "on this device". No product fault and no fix row. It looked unchanged because the check counted decoded frames, which are the window under both presets. Rows: `docs/queue/CHECK-WINDOWED-SERIES/reproduce.md`.
(2) `check.mjs` now expects the view's fill, equal to the window the metadata gives where it serves the series. Under whole series it also expects every frame on the device. It reads back held frames, and judges the preset the page reads, so `--url …?preset=` counts. No flag lowers what counts as complete. `run_check.sh` gained the wide series (nearby and whole series, with `--strip`).
Mutants, each red: a window frame dropped; whole series keeping nothing; half the window decoded.
Gate: red only at `check_links.py` (3 links in docs/av1/queue.md and docs/cloud-queue.md), the same on `claude/release-v0` f893d7743. The client steps after it were run by hand and passed: `steps.log`, `gate.log`. The 3 links are docs, not a cost to the reader, server or network: no fix row here.
Not run: the hosts' 50-slice DBT series (its data stays off the repository).
For the owner: the viewer check failed big series because it wanted every slice decoded. The viewer only decodes as many slices as fit in its memory budget, and keeps the rest on the device under "whole series". The check now expects exactly that, so a deploy can be checked on the series it serves. The address's preset already worked.
