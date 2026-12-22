state: done
started: 2026-12-22 00:11 UTC
heartbeat: 2026-12-22 00:39 UTC
by: ALq4Uoqn
outputs: claude/safari-session, 3c1407605, PR 607

## Resume

2026-12-22 00:37 UTC: counted run 50935132395 (1506813e1) done, rows committed d1b5d1c1e; next: results into docs/transport/evidence/safari-session.md, T9 in design.md, lines/transport.md, draft PR into claude/release-v0, ledger done
2026-12-22 00:27 UTC: setup run 1 (50933750360) failed at the build: BSD sha256sum; 1506813e1 puts GNU coreutils first; next: read the new run
2026-12-22 00:18 UTC: lab/safari-session + workflow pushed; next: read the safari-session workflow runs (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/safari-session), fix setup failures, commit rows
2026-12-22 00:15 UTC: page pre-registered 2a2c320e9 on claude/safari-session; next: lab/safari-session (page, driver, macOS build substitution) and .github/workflows/safari-session.yml, push, read the run
2026-12-22 00:11 UTC: claimed. Next: the brief.

## Result

done: T9's first cell measured on Safari itself (safaridriver, GitHub macos-15 and macos-26 runners), page pre-registered at 2a2c320e9, counted run 50935132395 at 1506813e1.
Safari 27.2 on macOS 15.8.3 and 26.7.3: WebTransport defined, every dial ready with a keychain-trusted root and no hash, frame 0 exact 6 of 6 (measured).
WebSocket fallback: 40 of 40 frames exact in 6 of 6 rounds (measured).
WebTransport stalls: macOS 15, 3 of 3 rounds at frame 7 after 7 340 032 B, the server stopping at the same ~7.0 MiB each time; macOS 26, 1 of 3 at 23 MiB (measured; byte counts derived from the server's datagram counts).
A 16 MiB recycleAtBytes would not have prevented any of these; macOS 15 would need under 7 MiB (derived).
The viewer re-dialled each stalled session, as built; its status line ended in the undecodable fixture's error, so P5 is undecided.
Limits: loopback, two runners, one Safari version, 3 rounds an arm a runner, 1 MiB frames asked one at a time, server built with pool reads (Linux-only calls replaced in the job); no iPhone claim.
Gate: the container lacks wasm-pack, so the gate stops at its prerequisites; comment budget, link check (3 unresolved, as on release-v0) and personal paths pass; no CI gate runs on this branch.
Outputs: docs/transport/evidence/safari-session.md, T9 in docs/transport/design.md, lab/safari-session/ and its workflow and rows, draft PR 607 into claude/release-v0.
Plain words: Safari on a Mac opens our connection and gets exact pictures, but on macOS 15 every connection froze after about 7 MB, so big studies would freeze and reconnect over and over; the planned 16 MB reconnect is too late.
Owner: whether to turn recycling on for WebKit, and at what size (under 7 MiB for macOS 15); the iPhone check stays owed.
