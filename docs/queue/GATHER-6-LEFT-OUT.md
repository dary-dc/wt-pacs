state: done
started: 2026-12-24 09:58 UTC
heartbeat: 2026-12-24 10:44 UTC
by: uuRp1DpE
outputs: claude/lab-stamps-out d82805bef (PR 805), claude/visit-records-switches 7a282b7b8 (PR 798); 799, 795 not merged: fix rows NEARBY-WINDOW-ON-GATHER-6, REPORTS-BEHIND-TUNNEL

## Resume

2026-12-24 10:28 UTC: CI on both mirrors: deploy, lab, native green; gate (product) running. Result drafted in session scratch. Next: read product, then done --result
2026-12-24 10:17 UTC: fix rows NEARBY-WINDOW-ON-GATHER-6 and REPORTS-BEHIND-TUNNEL (+ reviews) appended at ec59a5164; PR bodies 805 798 799 795 updated. Waiting on CI gate runs 51563681337 (805 mirror) and 51563681301 (798 mirror); then result and done
2026-12-24 10:16 UTC: 795 stopped, not pushed: a choice of behaviour: 816 (#792) tunnels the WebSocket through nginx with --websocket-behind-proxy and X-Real-IP; 795 moves reports onto that listener with a per-peer rate and nginx serving the page only: behind the tunnel every report would count as nginx's one address. CI gate running on mirrors claude/release-g6-left-out-805 (run 51563681337) and -798 (51563681301). Next: append fix rows for 799 and 795 with reviews, PR bodies, line doc, done
2026-12-24 10:15 UTC: 798: claude/visit-records-switches 7a282b7b8 pushed (816 merged in; breaks + memory as schema 6, receivers and ADR follow; downloader, consumer, telemetry, view-worker, window tests, dev-server and visit_kept tests green; review's mutants redone, 8 of 9 killed, the survivor a connect-path onEnded no product caller passes). 805 done d82805bef. 799 stopped (two failures on the merged tree, fix row owed). Next: 795 claude/reports-in-server-build (19 files)
2026-12-24 10:11 UTC: 799 stopped, not pushed: on the merged tree window.test.mjs fails twice: 802's re-dial test sends frame 24 twelve times at W=16 (connect() issues a fill per command waiting on a dial with none riding it; moving issueFill into the shared dial clears it), and 799's census test finds g1 split/not-here/strays (2670/742/640 places) beyond its g8 split 1153. Fix row to append. Next: 798 claude/visit-records-switches (9 files)
2026-12-24 10:00 UTC: 805: claude/lab-stamps-out d82805bef pushed (816 merged in, union of telemetry fields; downloader, consumer, controller, levers tests green; 8 mutants killed; client.md 12270 bytes). Next: 799 claude/nearby-strip-design (3 files), then 798, 795; CI read at each tip
2026-12-24 09:58 UTC: claimed; merges of claude/release-gather-6 f177083f8 under way in session worktrees: 805 (5 files), 799 (3), 798 (9), 795 (19). Next: resolve 805 first, push each branch as done
2026-12-24 09:58 UTC: claimed. Next: the brief.

## Result

Four branches had been left out of PR 816 (`claude/release-gather-6` `f177083f8`). Each one got 816 merged in on its own branch (no rebase). Two now follow 816 as reviewed and two stop, each with a fix row and that row's review appended.
* 805 `claude/lab-stamps-out` `d82805bef`: both sets of telemetry fields kept in one reply. Tests pass and the review's mutants plus one per new field were redone, 8 of 8 killed. CI gate on the mirror `claude/release-g6-left-out-805`: run 51563681337, all five jobs green.
* 798 `claude/visit-records-switches` `7a282b7b8`: `breaks` and 807's `memory` together are schema 6, and the receivers, their tests and the ADR follow. Tests pass and 8 of 9 mutants were killed. The survivor is an `onEnded` that no product caller passes. CI gate on the mirror `-798`: run 51563681301, all five jobs green.
* 799 `claude/nearby-strip-design`: stopped, not pushed. On the merged tree `window.test.mjs` fails twice, though each side passes alone. A dial with no run riding it issues its fill once for each waiting command, so frame 24 went on the wire 12 times. This PR's census also finds new fault places on 802's harness. Fix row: NEARBY-WINDOW-ON-GATHER-6.
* 795 `claude/reports-in-server-build`: stopped, a choice of behaviour. 816's #792 tunnels the WebSocket through nginx and counts each reader by `X-Real-IP`. 795 takes reports on that listener with a rate per TCP peer, so behind the tunnel every report would count as nginx's one address. Fix row: REPORTS-BEHIND-TUNNEL, which recommends (a): reports ride the tunnel, counted by `X-Real-IP`.
Fixtures and limits: a cloud container, Node 22 unit tests and Python tests only. The full gate was not run here: it needs a WASM build. CI's gate is read on the mirrors. Nothing was timed.
In plain words: two of the four can now go into the next gather as they are. The memory-window change broke a re-dial test once it met the newer downloader, and that is a real bug: a frame was sent twelve times. The server-side visit reports collide with the new nginx tunnel over which address a report counts as. Both have fix rows queued.
Owner: REPORTS-BEHIND-TUNNEL's (a) changes where reports are received. Say no to it if reports must not go through nginx.
