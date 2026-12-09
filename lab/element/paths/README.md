# Protocol C's harness: the element against our path, in the product's page

The protocol is `claude/us-element:docs/design/us-element.md` §7.4 at `130618eaf` (pre-registered 2026-12-08, reviewed). This directory runs
its cells P2 (measures 1 and 2) and S2 (measure 3) in the product's own page, both paths behind one switch (`?play=element`,
`docs/design/us-element-play.md`), on any Chromium Playwright drives: headless in the cloud (the dry run), and the phone's Chrome
through the device kit later.

```bash
ingest/tools.sh                                           # the ingest's coders, once
cargo build --release -p series-server -p pack-series
lab/element/paths/series.sh OUT                           # each set's exact series and its views SET-e8, SET-e16 (4:2:0, Q 8)
NODE_PATH=$(npm root -g) node lab/element/paths/race.mjs OUT ROWS.jsonl [--rounds N] [--sets a,b] [--arms E,O-hw,O-sw8,O-sw16]
node lab/element/paths/read.mjs ROWS.jsonl                # a line per run and fixture
node lab/element/paths/read.test.mjs                      # the reader's claims, in the gate
```

**Arms.** E: `?play=element`. O-hw: our path, WebCodecs asked `prefer-hardware` (`?opts={"acceleration":…}`; the dry run asks
`no-preference`, `HW=` names another). O-sw8: our path as the product runs it (`prefer-software`). O-sw16: the same on the G 16
view. Each fixture opens a fresh view served by `scripts/demo-pair.sh`; each run is a fresh browser; each arm runs twice a
round, mirrored (`lab/order.mjs`), its two runs its A/A spread.

**One definition a measure.** The page is driven through `?paths=1` (`lab/viewer/hooks.js`), the same calls for every arm.

1. *First picture*: the page's first rendering step once frame 0 is shown, from the view's connect (`issuedAt`). Both arms end
   on the view's `shown` event: ours when the view worker painted it, the element's when the canvas over the paused video was
   painted from the video's own frame 0 (`client/view/element-page.js`). The protocol's start, just before the first byte is
   handed over, is the connect here: the same point for both arms, E's `MediaSource`, its `sourceopen` and init segment made
   after it as our decoder is (the build's review, 2026-12-08). The element's modules load before it, with the page: not timed.
2. *On time*: per loop, frames 1 … n−1; presentation is ours the first rendering step at or after the paint's end, the
   element's the callback's `expectedDisplayTime`; on time by the loop's anchor plus i/fps plus P, the anchor the median of
   presentation minus i/fps over the loop (the protocol review's M3). Two of our paints before one step: the earlier is not
   shown (M2). The element's frames with no callback are counted late in the low bound and on time in the high (M1).
3. *Steps*: paused, from frame 0, every frame forward, every frame back, then seeded jumps (at most 63, 63 and 64); each from
   the call to the first rendering step after the view's `shown` for that frame; median, 90th percentile, n, the share over
   1.3 P, and moves never seen in 3 s.

**Not here.** Measure 4 (CPU and PSS) and 5 (energy) read the phone (`docs/decode/hardware.md` §24 on `claude/hardware-table`,
§5.1's readers); cell T needs the phone's screen recorder; the protocol's mutants (a 40 ms wait in every fourth paint of ours,
E without frame 7's fragment, our window at 2 frames, frame 37 numbered 38) are each owed before its cell counts. The headless
dry run claims nothing about a phone: software decoders, SwiftShader, no display but Chromium's own rendering steps.
