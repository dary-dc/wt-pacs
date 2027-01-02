# LARGE-SERIES-VIEW-FIX: two breaks in the view's controller for large series

2027-01-02, by the worker. Branch `claude/large-series-view-fix` from `claude/release-v0` (`c03da8432a`), tip `52d8dc48e9`, draft PR 1116 into `claude/release-v0`. Nothing merged; no default changes.

## What changed

1. `client/view/controller.js` `wantOrder`, with a direction: the two sides were taken with `ahead.shift()` and
   `behind.shift()` inside the loop, O(groups²). They are now read by two indices; the order is unchanged frame for frame.
2. `memoryWindow`: `Math.floor(256 MiB / decoded bytes)` is 0 for a frame over 256 MiB, so the opening want was empty
   and nothing was shown. It is now `Math.max(1, w)`; metadata without a size still gives `Infinity`. No flag.

## Checked (measured, Node 22, 4-core cloud container, functions only)

| claim | test | mutant, and its result |
| --- | --- | --- |
| the directed order is the old code's | equality against the old `shift()` version copied into the test: n = 61, every current frame, g = 1, 3, 8, toward ±1, with and without held groups | a changed tie order in the held groups: only this test fails (86/87) |
| linear at size | n = 200 000, g = 1, toward 1: best of three under 100 ms; measured 70-99 ms a call (g = 8: about 20 ms; no direction: about 65 ms) | `shift()` restored: 7 110 ms, fails |
| a frame over the budget is shown | 12000² 16-bit (288 000 000 bytes): window 1; every preset's opening want at n = 500 is `[0]` | the floor removed: fails |
| nothing else moved | the existing order tests and the client's node tests pass unchanged | — |

Gate: `scripts/gate.sh --brief` (and `--quick --no-browser`) stops at its prerequisites in this container:
`missing client/transport/wasm/pkg/transport_wasm_bg.wasm` (needs `wasm-pack`, not installed here, and a worker installs
nothing); log: `gate.log` beside this page. Run instead: `scripts/comment_budget.sh` (ok) and every client node test
that needs no build (all pass). CI's gate on PR 1116: green at `52d8dc48e9` (gate product, gate lab, deploy, parts); red once at `30fd134925` only on `docs/lines/client.md` over its 12 288 bytes, trimmed.

## Limits

Functions in Node only: no series opened, no browser, no phone, no real series of several GB. The 100 ms bound is wall
time on a shared host, best of three; a loaded CI host could come near it (the measured margin is about 1.3×; the old
code is about 70× over it). The window fix makes a huge frame shown, not fast: one such frame still needs its full
decode and about 288 MB in a tab, which the map's later rows (LARGE-SERIES-RUN) measure.

## For the owner, in plain words

When the reader scrolls through a very long series, the viewer works out which frames to fetch next. It did that in a
way whose cost grew with the square of the number of frames: at 200 000 frames each step cost seconds. It now costs a
few tens of milliseconds, and it fetches exactly the same frames in exactly the same order as before. Separately, a
single frame bigger than the 256 MiB the viewer sets aside for pictures made it fetch nothing at all, so the screen
stayed empty; now it always keeps at least the frame being looked at. Nothing else changes, and nothing is merged until
its review.
