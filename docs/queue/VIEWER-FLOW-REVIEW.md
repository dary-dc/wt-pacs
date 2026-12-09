state: done
started: 2026-12-09 16:26 UTC
heartbeat: 2026-12-09 16:58 UTC
by: EMmc7fdz
outputs: claude/release-v0 at a8156e2ae, then 5e818c787 (docs/lines/client.md: merged; links and comment budget OK) (claude/viewer-flow bf12a7195 merged --no-ff; tree 360d4c98f, the gated one); findings in this file; VIEWER-FLOW-REVIEW/order-trace-review.txt, mutant-builds.txt, gate-bf12a7195.txt, absence.txt; coordination §Decisions this week, one line
## Resume
Done 2026-12-09 16:58 UTC. No blocker; merged. Next: API-V0-D3-LEVERS (its need, this row, is met).
## Result

**No blocker; merged** into `claude/release-v0` (`a8156e2ae`, standing yes of Amendment 25; not `main`). PR 514 closes with it.
1. **Diff read** (*read*) against VIEWER-FLOW-PLAN.md's placement list: `View.boot` after the refusals; the ResizeObservers (`watchRoom`) after
   `delivered()`; `visit.openedAt` before `boot.viewWorker`; `pairing.catch(() => {})` right after `pairing`; each `boot.*` stamp beside its effect;
   `refuse` throwing at top level, the metadata await without a catch, connect's fail-and-rethrow (`connectView`): all kept. Every binding a view
   event touches (`progress`, `shown`, `visit`, `follow`, `exactConnected`, `numberEl`) is declared before `new View`; no TDZ on any path read.
   The `dialEarly` line verbatim (list-click.mjs's MUTANT still finds it). `?fill=0`'s `show(0)` keeps its place after `connectExact` and the panels.
2. **Order trace re-run** (*measured*, `NODE_PATH=$(npm root -g) node lab/page-open/order-trace.mjs <root at d5ec80742>`, this container):
   same sequence on all seven link forms (18/15/15/15/19/18/17 events), the three pre-registered mutants killed on the same forms as VIEWER-FLOW's.
3. **Own mutant** (*measured*): the decoder builds moved behind the head's await **survives** the trace: the head settles before any recorded
   event, so the manifest fetch stays first. Not a defect of the change (the builds line is before the first await, read), a limit of the trace (n1).
4. **Gate** (*measured*, `PYTHON=<venv of ingest/requirements.txt> scripts/gate.sh`, worktree of `bf12a7195`): every step green through the perf
   counts, the real-server refusals and the ask during a fill; stopped at the decoders' rebuild (no docker daemon). `client/decode` is unchanged
   from `d5ec80742`, whose rebuild API-V0-GATHER-EARLY-REVIEW matched to the committed bytes; the three absence checks run by hand, OK.
   Skipped by name: native painter and window (no lavapipe, Xvfb), the web host's check (no nginx), the cross-codec arm and Firefox.
5. **Nits**: n1 above (a fourth mutant, builds after `boot.metadata`, would be seen; not needed). n2: `hooks.arm` and `watchRoom` now run after
   `visit` is built, a few synchronous statements later with no await between: no effect. n3: `?overlay=1` unhides the empty overlay before the
   first await rather than after `new View` (lab-visible only).
Fixtures and limits: the trace's (24-frame 160x160 16-bit grey HTJ2K and its level series, an AV1 view whose frames the decoder refuses, a dial
refused, main thread only, loopback, no impairment); the gate's own; one 4-vCPU cloud container, headless Chromium only. **Timed open: owed**
(VIEWER-FLOW's command in docs/client/evidence/opening-order.md §3); theory says a tie, since nothing issued changed order.

For the owner, in plain words: the reorganised viewer.js is now in the release branch. I checked it independently: the page still sends
every request, starts every worker and passes every message in the same order as before on seven kinds of link, and the full test gate
passes. One limit: the order test cannot tell whether the decoder downloads start just before or just after the page's first quick wait,
so I checked that placement by reading the code instead; it is unchanged. Whether the page opens exactly as fast was not timed here.
Nothing to decide.
