state: done
started: 2026-12-22 20:48 UTC
heartbeat: 2026-12-22 20:53 UTC
by: C5D53C81
outputs: claude/stop-keep-reach, a50e1e4c8, PR 664

## Resume

2026-12-22 20:50 UTC: a50e1e4c8: docs follow (page, T3, CLIENTS, WIRE, line); next: gate --brief log to ledger, PR 664 and 632 owner lines, done
2026-12-22 20:49 UTC: 2d3613cb3: the call out, keepReach inlined, three stop tests out; next: page §8 What lands, design T3, line doc, PR 632 owner line, m2; gate
2026-12-22 20:48 UTC: claimed. Next: the brief.

## Result

Done 12-22 on `claude/stop-keep-reach` (draft PR 664 into `claude/jump-wait`), nothing rerun. B1: by the jump-wait page §8's DROP
outcome the downloader's `stopFrames` call is removed (`2d3613cb3`); `git diff c795c2248 -- client/transport/downloader.js` is
exactly `lab/jump-stop-viewer/no-stop.patch` (`keepReach()` inlined back, so no difference left); tests removed, each testing only
the stop: aWantThatLeavesItsRunStopsWhatItDropped, aFrameItsHeldSuccessorNeedsIsNotStopped, aJumpStopsTheKeepPartPastItsReach (the
test file is again byte-identical to its state before the stop, `4bb4789f9~1`). The session's `stopFrames` and contract clauses stay,
named on the page as having no caller in the downloader. `a50e1e4c8`: the page's *What lands* corrected in place (the cap landed at
`1c52edcab`, then the call went by the rule); design T3 and its Open item, `docs/CLIENTS.md`, `docs/WIRE.md` and the transport line
follow; m2: the line gives the rule's outcome first, the derived reading second; m1 closes with B1. PR 664's and PR 632's owner
lines say the stop is not proposed for the viewer.
Checked: `scripts/gate.sh` stops at its prerequisites in this container (no `wasm-pack`; not installed, by the procedure); its
client steps by hand, green (TypeScript build to its pin and contract tests, downloader, consumer, cache, controller, window,
decoder, comment budget): `docs/queue/STOP-KEEP-REACH-FIX/gate.log`. No CI run on the branch's push to read.
In plain words, for the owner: the test written before the viewer runs said that if stopping downloads on a jump did not help on
the real viewer, it comes out. It did not help, so the viewer no longer does it; the transport can still stop a frame, unused.
Nothing is asked of you here; the fix's blind review (STOP-KEEP-REACH-FIX-REVIEW) is next.
