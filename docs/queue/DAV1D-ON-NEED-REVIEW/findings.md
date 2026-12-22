# DAV1D-ON-NEED-REVIEW: findings

Blind review of DAV1D-ON-NEED (`claude/dav1d-on-need` `9bc229895`, draft PR 649), 2026-12-22, by a session that wrote none of it.

## What was checked

* **The protocol before the run.** `c4d370904` (the protocol) was pushed at 16:41:27 UTC (the repository's push activity for the
  branch); the first counted row ends 16:41:43 and the rows of that route take about 6 s each, so it started after the push. Holds.
* **The rows are what the page says.** 162 loads, 9 rounds × 3 routes × 2 series × 3 arms, one row a cell, none missed, none with
  an error.
* **The numbers recomputed** from `lab/dav1d-fetch/rows/2026-12-22.jsonl` with this review's own script (`recompute.py` here, not
  the row's `summary.py`). Accepted: median (c − a) −263 ms (`dbts_a1-q8-g8-cut`) and −253 ms (`dbts_b1-q8-g8`); A/A p90 33 ms
  nearest-rank (26 ms by linear interpolation; T = 33 either way the rule holds); (c) asks no dav1d file in any of 18 loads, (a) and
  (aa) 636 450 B. Refused: −67 and −195 ms, A/A p90 63 ms; every frame received on `av1-dav1d` in every arm (read from the status
  line's routes, which `summary.py` does not check: it reads the first route only). Failed: frames 3 to 7 unshown in all 54
  loads, |F(c) △ F(a)| = |F(aa) △ F(a)| = 0. Every number the page and the Result quote is reproduced. *Measured*, by the row.
* **No arm below its best:** (a) and (aa) are `claude/release-v0` `55da266aa` unchanged; (c) is that commit plus the change alone.
* **Code.** `client/decode/av1.test.mjs` and `client/viewer/list.test.mjs` pass. Mutants redone: dav1d fetched whatever the layouts
  (fails `av1.test.mjs`); no fetch on a refusal (fails); `head.js` preloading dav1d again (fails `list.test.mjs`); the list fetching
  dav1d again (fails `list.test.mjs`); `viewer.js`'s `<= 10` guard dropped (passes: m1).
* **Gate**, at `9bc229895` in this container: stops at its prerequisites (no `client/transport/wasm/pkg/transport_wasm_bg.wasm`;
  no wasm-pack here, not installed by rule). Run by hand: comment budget, the two tests above, `decoder.test.mjs`,
  `viewer-names.test.mjs`, `view.test.mjs` pass; `check_links.py` finds the same 3 unresolved links on the parent `55da266aa`
  (not this change); the worker-safe check needs both client builds. `gate.log` here.

## B1 (blocker): the series list no longer warms dav1d, for the readers that need it

`client/viewer/list.js` `DECODER_CODE.av1` drops `av1-dav1d.js`, `dav1d.js` and `dav1d.wasm`, for every AV1 series. The list
fetches the viewer's code while it is read so that a first visit's click finds it in the HTTP cache
([`docs/client/evidence/list-preload.md`](../../client/evidence/list-preload.md) §1, *measured*: about one round trip, "plus the
decoder's bytes (dav1d 243 KB gzipped: about 0.5 s at 4 Mbit/s, *derived*) off the path where the link is slow"). After this
change, a reader whose WebCodecs refuses (the evidence page's own theory: Firefox 157 refused every grey payload, every AV1 frame
on an iPhone goes to dav1d) and every exact AV1 series over 10 bits (always dav1d) fetch dav1d cold after the click, where before
it was cached. **Theory, not measured**: the run opened each view directly, cold; the list path is outside its fixtures. This is
the cost rule 2 ("no cost where it refuses") exists to exclude, on the path a first visit takes. The README (`client/README.md`
"the decoders its series name") and `list-preload.md` §1 ("AV1: six modules, dav1d's glue and WASM") are left untrue, and the
evidence page's "an exact AV1 series (it fetches dav1d at start as before)" omits that it loses the list's and the page's preload.

Not a finding: the page's preload in `head.js` removed for every AV1 series. The refused route measures that mechanism (the worker
fetches dav1d at start, no page preload): no cost, Chromium, cold.

Fix (simplest first): the list keeps dav1d's three files in `DECODER_CODE.av1` as on the parent (the list's bytes are fetched at
low priority while the list is read, off the view's first picture; that the list costs about 0.4 MB on an empty cache is
`list-preload.md`'s measured trade, unchanged); `list.test.mjs`'s exception for `av1-dav1d.js` goes back out; the evidence page's
scope sentence says what an exact series and the list do. Only if the owner wants the list's dav1d bytes cut too is that a new
measured row (the list path, a refusing engine), not this fix.

## m1: `viewer.js`'s `<= 10` guard is an equivalent mutant

Dropping it passes every test: a `g12` (or any unnamed layout) has no probe in `av1-probe.js`, so `webcodecs` refuses and dav1d is
fetched at start anyway. Either the simpler form (`layouts` whenever `m.lossy` names a depth), or a test that holds the guard.
No test covers what `startOf` names as layouts at all.

## m2: the hint probes `g8` where an 8-bit series may be coded `g8f`

`av1-payload.js` `layouts` gives `g8f` for 8-bit grey coded 4:2:0 (`ingest.py --grey8 420`, opt-in; the default is 4:0:0); the
metadata's depth alone gives `g8`. An engine passing one probe and refusing the other gets the other form's fetch: dav1d fetched
where unused (Firefox exact on `g8f` only), or fetched at the first payload as form (b) where `g8` passes and `g8f` fails. No such
series in the demo set; theory. Action: the fix row names it in the evidence page's scope; a metadata key for the chroma layout is
not built for an opt-in ingest flag no served series uses (CLAUDE.md: no speculative build).

## Not a defect

The refused route's gain (−67 / −195 ms, the prediction −50..+50 refuted on the good side) is unexplained by the page; the rows
show (a) asking 18 and 16 dav1d files a load against (c)'s 15 and 13, consistent with the page's own theory that the page preload
only warms the HTTP cache and is fetched again by the workers. Cause not shown here either.
