state: done
started: 2026-12-24 03:38 UTC
heartbeat: 2026-12-24 03:44 UTC
by: fwLp8q98
outputs: claude/app-options, 3c34c7426, PR 707

## Resume

2026-12-24 03:43 UTC: 3c34c7426 on claude/app-options: B1-B3, m1-m6 fixed; next PR 707 body in step, gate log, done
2026-12-24 03:38 UTC: claimed. Next: the brief.

## Result

B1–B3 and m1–m6 closed in place on `claude/app-options` `3c34c7426` (PR 707 updated, draft; read, not run).
B1: `routes-compared.md` §1 has the column "copies and threads, socket to screen; what bounds decode", each cell *WA* §5's or §9's own with its label and section, no new count.
B2: §3 cites `load-by-transport.md` §7 at `a5e352555`; CPU a MB × WS on both bounds: process (the ceiling) WT 5.4–25.9, NQ 5.8–14.6, bounded WT 1.8–6.8, NQ 3.4–13.1; process + core 0's softirq WT 1.4–9.3, NQ 1.1–5.9, bounded 0.65–2.9 and 0.95–5.1; answer 3, README and the owner's paragraph give both.
B3: no queue-row name left in the page, README or the line doc (the brief's grep matches only licence ids).
m1: counts by `routes-compared/lines.sh` at `8d8f81d40` (`lines.txt`): screens 1 312, decoders' glue 792 (not 1 022), the page 5 829 (not 6 071), `client/native/src` 2 256 without tests. m2–m4, m6 done; m5: `packages.py --ours` → `osv-ours.json`, none open at our pins, the advisory counts recomputed and unchanged.
Fixtures: the repository at `8d8f81d40`, OSV's state on 2026-12-24, the cited pages as pinned; no build, no run.
Gate: stops at its prerequisites in this container (no WASM build), log in `docs/queue/APP-ROUTES-JUDGED-FIX/gate.log`; comment budget, line-doc size and links (the base's 3 unresolved) pass.
For the owner, in plain words: the comparison of ways into an app now says, for each way, how many times a frame is copied and where it is decoded, and it no longer overstates the server's extra cost for QUIC. The honest range is wide: 5 to 26 times the WebSocket's processor time when only the server's own process is counted, 1.1 to 9 times when the kernel's work for the WebSocket is counted too; QUIC costs more either way. Two line counts were also wrong and are fixed; no conclusion changed. APP-ROUTES-JUDGED-FIX-REVIEW is next.
