state: done
started: 2026-12-26 18:03 UTC
heartbeat: 2026-12-26 18:45 UTC
by: XnerJW2B
outputs: claude/chosen-quic-webtransport 083ece80a, PR 1014

## Resume

2026-12-26 18:45 UTC: Run 51989315224 green: both systems 56/56 exact, wrong pin refused, change carried. Results and raw rows pushed (083ece80a); README §C and line doc updated; line doc 12287 bytes merged onto app-docs-gather (clean). Next: ledger done.
2026-12-26 18:23 UTC: Run 51988448274: iOS stopped at the server's macOS build (patch_crate.sh needs GNU sha256sum); fixed c7e52f8b2, run 51989315224. Lab gate --quick --no-browser --parts lab OK (gate.log). Next: wait for 51989315224, artifacts into docs/app/evidence/chosen-quic-webtransport/, Results.
2026-12-26 18:16 UTC: Pushed cfed45664 (protocol page, before the run) and 19ef16602 (lab/chosen-quic-webtransport + workflow); run 51988448274 in progress; draft PR 1014 into claude/app-docs-gather. Next: wait for the run (gh api repos/dary-dc/wt-pacs/actions/runs/51988448274), download artifacts chosen-quic-webtransport-{android,ios}, commit raw rows under docs/app/evidence/chosen-quic-webtransport/, write Results.
2026-12-26 18:06 UTC: Claimed 18:05. Branch claude/chosen-quic-webtransport from claude/rewrite-with-chosen-quic b9daee6d2 (not pushed yet). Next: lab/chosen-quic-webtransport (Swift app, Kotlin app, verdict.py, workflow), protocol page docs/app/evidence/chosen-quic-webtransport.md pushed before the first counted run.
2026-12-26 18:03 UTC: claimed. Next: the brief.

## Result

Done. `web-transport-ffi` 0.4.0 as published (Swift release archive, Maven AAR; no Rust of ours in either app) opens the server's WebTransport unchanged on both systems: run 51989315224 at `c7e52f8b2`, protocol pushed first (`cfed45664`).
Measured, behaviour only: Android 16 emulator 7 of 7 visits and iOS 26.5 simulator 6 of 6 visits 56 of 56 frames exact (SHA-256 against the `.sbnd`), by fill and by asks, three rounds in a seeded order; wrong pin refused 3 of 3 on each; 67.8 MB of codestreams through the 10 MB unread cap with no fill stopped.
The change on the emulator: default network 100 to 101 (Wi-Fi off), the rest of the series on the same session, no re-dial; the emulator's NAT hides whether the server saw a new address, so a real phone's move is not shown.
The verdict's own check: one frame's digest altered fails its visit (exit 1), both systems.
Ours fixed before counting: a second control stream per session (the server reads one), caught by a JVM pilot on loopback.
Seen, nothing to do: the first session of each run (and the change arm's) ended at the server without the app's close code, logged INFO as a normal end; no frame or cost is affected.
Page: `docs/app/evidence/chosen-quic-webtransport.md` with raw rows; `docs/app/README.md` §C and `docs/lines/app.md` one line each (12 287 bytes, merged onto `claude/app-docs-gather` clean, links as the base).
Gate: `scripts/gate.sh --quick --no-browser --parts lab` OK (gate.log); product untouched; CI's gate did not run (the PR's base is not `claude/release-v0`).
Scope: one emulator image, one simulator runtime, one series, GitHub runners; no phone, no time; the library is one day old on Maven with one version.
