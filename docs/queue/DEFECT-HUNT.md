state: done
started: 2026-12-22 00:11 UTC
heartbeat: 2026-12-22 00:29 UTC
by: RN7hRQ3d
outputs: claude/defect-hunt, 928f7183e, PR 605; docs/queue/DEFECT-HUNT/page.md

## Resume

2026-12-22 00:27 UTC: 11 defects with tests on claude/defect-hunt fe10877b3 (server 3, ingest 4, client 4; Rust ignored, JS under DEFECTS=1); running gate --quick; next: page, line doc, done
2026-12-22 00:21 UTC: ingest/carrier: 4 defects (resend refused after study update; addition omitting a key merged; empty series builds rev 1; Number of Frames update drops a frame) tests at 034c09b5d, each rerun failing here, D3 fix spot-checked; waiting on client subagent; next: page
2026-12-22 00:17 UTC: server read done (D1-D3 at 17bd099c3); waiting on client and ingest subagents (worktrees, commits not yet pushed); next: cherry-pick their tests onto claude/defect-hunt, write docs/queue/DEFECT-HUNT/page.md in /tmp/wt-ledger
2026-12-22 00:17 UTC: D1 loss-bound overflow, D2/D3 abandoned read fails the next frame (fill, tile): tests on claude/defect-hunt 17bd099c3, each shown passing under its smallest fix then reverted; next: wait for client/ingest subagents, write page
2026-12-22 00:14 UTC: D1 (loss_bound growth overflow) test pushed b6de573da; server reading continues (websocket, opening ask, telemetry off); client + ingest subagents running; next: page docs/queue/DEFECT-HUNT/page.md
2026-12-22 00:12 UTC: branch claude/defect-hunt at aa8e4958e (release-v0 tip); reading: server (this session), client and ingest/carrier (subagents); next: page docs/queue/DEFECT-HUNT/page.md + failing tests
2026-12-22 00:11 UTC: claimed. Next: the brief.

## Result

Eleven defects found at `claude/release-v0` `aa8e4958e`. Each has a failing test on `claude/defect-hunt` `928f7183e` (draft PR 605 into `claude/release-v0`, not to merge as is). Rust tests are ignored and client tests run under `DEFECTS=1`, so the gate stays green. Each fix was applied, its test seen passing, then reverted. The list, worst first, with 15 suspicions: `docs/queue/DEFECT-HUNT/page.md`.
Must-fix (ingest): an update to Number of Frames makes the next merge drop a served frame (I4); an addition that omits a key such as `codec` is merged under the series' label (I2).
Should-fix: a resend refused after a study update (I1); an empty series that never arrives (I3); a client slice withheld for the session after a lost decode whose re-dial failed (C2); a level series' preview left painted after a failed check (C3).
Low: an abandoned read's error fails the next frame, fill and tile (S2, S3); cache writes never woken after a failure (C1); the lab loss bound's overflow (S1). Nit: C4.
Fixtures: unit and module tests only (synthetic bundles of 1–5 frames, stand-in transport and decoders). No browser, network or phone; the io_uring path was not exercised.
Gate: `--quick` stopped at its wasm prerequisite (not built, no target in the container). Ran instead: cargo test for the server, receiver and sender, the two client test files, and the comment budget, all green.
The PR body carries a footer the environment's GitHub tool appends.
For the owner: two ingest bugs can corrupt what the viewer serves; the review appends their fix rows. No decision is asked.
