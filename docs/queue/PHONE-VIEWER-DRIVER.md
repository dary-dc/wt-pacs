state: done
started: 2026-12-21 18:33 UTC
heartbeat: 2026-12-21 19:01 UTC
by: gHMpVbzh
outputs: claude/phone-viewer-driver, bd9fcda2c, PR 591

## Resume

2026-12-21 18:58 UTC: 20:05 driver, test (12 mutants killed), dry script, README pushed (claude/phone-viewer-driver). Next: dry rows to docs/queue/PHONE-VIEWER-DRIVER/dry/, line doc release.md, gate --brief, draft PR into claude/release-v0, ledger.py done.
2026-12-21 18:55 UTC: 19:45 driver reads the viewer's own report (report button, blob captured) and times first picture and fill from navigation off the page's DOM; dry run lab/phone/viewer_cells_dry.sh (dev-server.py + series-server, synthetic AV1/HTJ2K pair) running. Next: commit, tests + mutants, README, gate.
2026-12-21 18:39 UTC: 19:20 driver lab/phone/viewer_cells.py pushed on claude/phone-viewer-driver. Next: viewer_cells_test.py + mutants; dry run on dev-server.py + series-server (no docker daemon here) with a synthetic AV1 view of client/contract/av1/g8x20 and an HTJ2K exact from OpenJPH (building in scratchpad).
2026-12-21 18:36 UTC: 18:55 read brief, viewer.js/telemetry.js, phone-host-cells release_round.py, phone-split-driver switches.py. Next: lab/phone/viewer_cells.py on claude/phone-viewer-driver (own tab, CDP read of the viewer's own report via its report button, no hook), test, dry run.
2026-12-21 18:33 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: `claude/phone-viewer-driver` bd9fcda2c, draft PR 591 into `claude/release-v0`; not merged.
Built: `lab/phone/viewer_cells.py` opens the deployed viewer on each host's own origin (no `--allow-origin`, no server or deploy change), cells T (`client=ws`), D (`delivery=view|exact|level`), J (Lossless on frame 0, filled / filling), hosts interleaved inside each pair, rows naming hosts only by `--origin` name.
Own tab: `am start` of a nonce path (404 on the web image), a new DevTools target carrying the nonce; first evaluate retried on "Cannot find default execution context". Per open: storage emptied, telemetry choice *keep* (no report sent), tab HTTP cache off.
Measures from the page itself: first picture and fill from the navigation (*measured*, the slice number and status line); the rest the viewer's own telemetry report read via its report button; `connectAtMs` *derived*. No hook added.
Not exposed by the product: wire-or-cache source of a pressed or painted frame (12-10's `source`, `paints`); no cell's read-out needs them.
Checked (*measured*, tool check only): `viewer_cells_test.py` 11 tests, 12 mutants killed, added to the gate; dry run `viewer_cells_dry.sh` on `server/dev-server.py` + desktop Chromium, synthetic 20-frame 90×70 AV1/HTJ2K pair: 14 opens + 2 warm-ups all passing, fields compared with the 12-10 rows (`docs/queue/PHONE-VIEWER-DRIVER/dry/`).
Limits: loopback, no phone, no deploy image (no docker daemon here); `level` fell back to exact on so small a frame; J's "filling" press landed after the 0.2 s fill (each press's `filled` flag shows it). Times nothing.
Gate: stopped at prerequisites (no WASM client build; `gate.log`); CI runs no gate for a PR into `claude/release-v0`. Run instead: comment budget, link check (no new unresolved), `bash -n`, lab/phone's Python tests.
For the owner, in plain words: the phone can now time the real, deployed viewer on both hosts in one sitting, alternating between them, without changing either host and without sending any telemetry; it has only been tried on a desktop against a local stand-in.
Owner decision: run the full gate (or CI) before the review merges anything.
