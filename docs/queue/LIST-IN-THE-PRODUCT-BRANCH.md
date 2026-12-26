state: started
started: 2026-12-26 22:34 UTC
heartbeat: 2026-12-26 23:16 UTC
by: NwSgHk9p
outputs: claude/list-in-the-product 14c71dfca

## Plan

Decided by the brief (amended 12-26 18:55): build the proposal's steps 1-3 on `claude/release-next` (`1a5f52324`), switch off.
1. Needs: both causes ended with a repair (redials: `wtransport-0.7.2-response-first.patch`, PR 1038; small jump: the rank repair
   is for the raise, which the proposal drops, and LIST-JUMP-BEGIN-CAUSE's "a message ends the bound's wait", PR 1031). Met.
2. Server, simplest first: port from `claude/list-every-gesture` only `want` (wire + planner walk), the skip of open and
   just-delivered frames, the bound `U < cwnd` (quinn patch) with a new message ending its wait, the response-first patch.
   No raise, no reset, no rank by want, no lab arm. Out of `lab-levers`; the accept says the server takes `want`.
   Rules out: the raise (proposal §4 loss 3), the reset (§1), less-arriving (§1).
3. Page: one switch, off: `?list=1` on a visit, a server setting makes it the default (sent at the accept). Off: today's bytes.
   With it on and the server saying `want`, the page sends the whole list; else today's asks.
4. WebSocket: no reading of unsent bytes there, so today's messages stay on it, said.
5. Tests, each mutated: the walk's cases, skip, bound and its wake, old page vs new server (asks unchanged), new page vs old
   server (falls back to asks), the switch off = today's frames, the 200 before ranked frames.
6. Gate as far as this container runs it; lines added/removed counted; draft PR into `claude/release-next`; line doc.

## Resume

2026-12-26 23:16 UTC: 23:16 14c71dfca: headless Chromium viewer check (client/viewer/check.mjs, ts client) passes cine and on-demand, list off and on, after a fix (a frame dropped by a later list was lost). Gate stops at its prerequisites (no WASM pkg); its runnable steps run by hand. Next: count lines, PR, line doc done, result.
2026-12-26 22:52 UTC: 22:52 page pushed (d7bdcd060): want/list in the TS client, downloader sendWant behind listed(), ?list= in the viewer, tests mutated. Next: docs/WIRE.md §The list, the gate (--brief --log), the old-trace check, the line doc, the PR.
2026-12-26 22:47 UTC: 22:47 server and its tests pushed (fb45d3cf2): lib 216 pass, 7 mutants each fail their test. Next: the page (wire.ts, frame-session.ts want/list, session.ts list=1, downloader.js sendWant behind cfg.list, viewer ?list=), its tests, then the dist bundle, docs/WIRE.md §The list.
2026-12-26 22:41 UTC: 22:41 server part pushed (1490d804d, claude/list-in-the-product): want/list messages, walk, open frames, bound, --list-default, patches; lib tests 200 pass. Next: server tests (walk, accept word, redial, bound wake), then the page.
2026-12-26 22:34 UTC: claimed. Next: the brief.

## Result
