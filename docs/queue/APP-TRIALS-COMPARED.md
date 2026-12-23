state: done
started: 2026-12-23 12:56 UTC
heartbeat: 2026-12-23 13:08 UTC
by: WQCaEFRb
outputs: claude/app-options, fa81835a6, PR 707

## Resume

2026-12-23 13:08 UTC: fa81835a6 pushed: advocates folded. Next: scratch merge onto PR 707's base, line-doc size and doc checks, then done.
2026-12-23 13:04 UTC: ad9b5f2fa pushed: README table. 10 advocate subagents running on §5; next fold their findings, line doc, size check.
2026-12-23 13:03 UTC: 8e7b4e6b5 pushed: ways-into-an-app.md §5 one frame a way (5.0–5.13). Next: advocates per way (subagents) on §5, fold their fixes, README table, line doc, size check, PR into claude/release-v0? (draft PR 707 exists).
2026-12-23 12:59 UTC: Inputs read (trial pages on their branches, local-link-cost §6 on claude/phone-sitting-1-read, apple-network-change.md §1,§3,§4). iOS sources agent running into scratchpad. Next: write §5 one frame a way in ways-into-an-app.md, push, then advocates.
2026-12-23 12:57 UTC: Claimed 12:57. Output branch claude/app-options (worktree /tmp/wt-app). Next: gather trial evidence and iOS sources, rewrite ways-into-an-app.md §5 as one frame a way, Android and iOS apart; advocates; README table.
2026-12-23 12:56 UTC: claimed. Next: the brief.

## Result

`claude/app-options` at `fa81835a6` (draft PR 707, into `claude/app-frameworks`): `docs/app/evidence/ways-into-an-app.md` §5 rewritten as one frame a way, the same thirteen rows for every way, Android and iOS in their own columns; the front page's table in step; the line doc updated.
Theory first: each change in round trips (re-dial `S + D + T + 2.1R + R + X(F)` against a move `S + D + R + X(f)`), the drawing thread for every way, and on iOS each stack at a switch from Apple's and WebKit's own pages and source (O65–O80, fetched 2026-12-23): WebKit's WebTransport and `fetch` handle no path event and opt nothing into multipath; Apple's QUIC pages name no migration, and its documented model is the app's own new connection on a better path; only Multipath TCP moves by itself, with the server's support; quinn moves on the app's rebind; a suspended app's sockets may be reclaimed.
Trials entered as "shown possible on" (behaviour only: one Android 16 emulator image, iOS 18.6 and 26.2 simulators, `dbts_a1`; no change run on iOS, no phone). No verdict drawn from an emulator.
Loopback given no head start (§5.13, against `local-link-cost.md` §6, one S23): no link binds against the network; the loopback was not timed; on iOS it breaks at every return; on Android the shell's loopback serves the page under every link anyway.
Ten advocates, sessions that wrote none of it, read the eleven frames before they were final (findings folded: the bindings the trials used, copies on one basis, labels, the held tail refuted, the port-over-channel ranking withdrawn).
4.1 f (the page's own WebTransport) is marked owed until its trial ends. No ranking beyond what a source decides.
Checked on a scratch merge onto `claude/app-frameworks`: line docs within 12 288 bytes; links (3 unresolved, all pre-existing, none in this change); no personal path. Whole gate not run (documents only).
In plain words: the page now describes every way of putting the viewer into a phone app the same way, Android and iPhone apart. The trials proved several ways can work; they don't show speed. On iPhone nothing keeps a connection across a Wi-Fi change by itself except Multipath TCP; everything else dials again. The phone's local socket has no advantage over the alternatives.
Owner's choices (unchanged, front page §Open): the bar on a change; an alpha API; a non-production binding; the iOS start-up guard; which family goes on; trials for .NET MAUI and full Rust.
