state: done
started: 2026-12-09 15:26 UTC
heartbeat: 2026-12-09 16:16 UTC
by: BAm8dEmL
outputs: claude/viewer-flow at bf12a7195 (ae7ea2889 viewer.js, 7a6c430ef lab/page-open/order-trace.mjs, bf12a7195 docs/client/evidence/opening-order.md and docs/lines/client.md), draft PR 514 into claude/release-v0; not merged

## Result
* viewer.js (447 to 471 lines) reorganised by VIEWER-FLOW-PLAN.md: elements and switches; decoder builds; the opening in data-flow
  order; the bindings view events write declared before new View; controls and report unchanged; then the opening's steps in call
  order and what the view tells the page. New names: pairFetched, connectView, connectExact(pair), panelsOn, watchRoom, viewEvents;
  size() a declaration. Moved earlier, pure: fillMode, keepAhead, options, n, cineFps, transport, numberEl, metricsEl, and
  overlayEl.hidden (now before the first await; only ?overlay=1 sees it). The dialEarly line kept verbatim (list-click.mjs's MUTANT).
* Order (measured, headless Chromium, SwiftShader, 127.0.0.1, no impairment): lab/page-open/order-trace.mjs, parent d5ec80742 against
  the change, seven link forms (pair, dialling, exact, level on 70 px, fill 0, window v0, exact+fill 0+metrics): same sequence on
  each, two runs. Mutants killed: boot after the metadata (7 forms), pairing after connect (4), dial after the metadata (dialling).
  Fixture: grey 160x160 16-bit HTJ2K x24 and its level series; an AV1 view's metadata dialling the grey server, so its frames are
  refused by its decoder; the dialling link's dial refused (no /id/ path served); main thread only; metadata held 1.5 s.
  Left out of the sequence: boot.pair (network-placed) and the layout's size messages. Rows: lab/page-open/rows/order-trace-1209-run*.json.
* Timed: owed. No nginx and no ingest/.build on this host; the REF arm and command in docs/client/evidence/opening-order.md §3.
* Gate: scripts/gate.sh --quick OK; the full gate passed every step up to the decoders' docker rebuild (no docker daemon here).

For the owner, in plain words: viewer.js now reads top to bottom in the order the page's data arrives: first what the page is,
then the opening step by step, then the controls, with each helper defined below in the order it is called. Nothing the browser
does changed order: a test that watches every request, worker and message the page sends found the same sequence before and
after on seven kinds of link, and it does notice when one of the early starts is moved late on purpose. Whether it is also
exactly as fast was not timed here (this machine cannot run the timing rig); theory says a tie. Nothing to decide.

## Resume
Done. Next: VIEWER-FLOW-REVIEW (a session that wrote none of this).
