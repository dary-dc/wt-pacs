# VIEWER-FLOW: the plan (the owner's yes, 2026-12-09 15:20 UTC)

The owner: viewer.js keeps work started early for overlap, but "it doesn't go along with how naively we would expect the data
flow ... I would like to preserve the optimization and improvements that we made based on that, but I would love to organize
more the code in that file", so that it reads as the view API's worked example. Proposed by a read-only design pass on
`claude/release-v0` d5ec80742 (viewer.js 447 lines), accepted as below.

## Why it reads out of order today

1. Work starts where its inputs exist, not where its result is used: the decoder builds (line 41) need nothing; `View.boot` (69)
   needs only "not refused"; a dialling link's dial (75) needs only the link, so it runs before the metadata (76); the pair (110)
   needs only `meta`, so it starts before the view and is awaited after the connect (266).
2. Hoisting: `delivered` (88), `startOf` and `dialEarly` (221-249), `connectExact` (296) sit after their calls.
3. The view emits while `connect` awaits, so what its events touch (`status`, `showQuality`, `on`, `numberEl`, the state `let`s)
   must exist before `new View` (187): it is wedged into the opening.
4. Layout: the ResizeObservers and the `paired` class come after `delivered()` measured the canvas.
5. Accretion: `?metrics` and `?strip` landed between the pair's await and `connectExact`.

## The shape (one file, top-level await kept; no `open()` wrapper, whose locals the controls and the report would need)

```
imports
// The page: its elements and the link's switches; nothing fetched.
// Started before the first await (client/README.md §The viewer, Opening).
const builds = …                                    // overlap 2 starts
// The opening, in the order its data arrives.
const [levers, headTransport] = await …(head.js)    // overlap 1 in flight since head.js; refusals verbatim
hooks, options; dial = dialChecked(…) or refuse      // verbatim
const booted = View.boot();                          // overlap 3 starts
const boot = {}; let issuedAt = 0;
const dialled = dial && await dialEarly(dial)…       // overlap 4: this line verbatim (lab/page-open/list-click.mjs greps it)
const served = await globalThis.viewerMetadata; boot.metadata = now();   // overlap 1 awaited
delivery = await delivered(…) or refuse; meta, n, levels, cineFps, transport
const pairing = pairFetched(meta); pairing.catch(() => {});   // overlap 5 starts
the paired class
// What the view's events write: declared before the view, which emits while it connects.
let progress, shown, … view, exactConnected; const errors, visit
hooks?.arm(…); watchRoom(); const follow = sliceSlider(…); const on = viewEvents();
boot.viewWorker = now(); view = new View(booted, …)  // overlap 3 consumed
await connectView();                                 // overlap 4 joined, or startOf (overlap 2 awaited) + View.dial; overlap 6 in the worker
const pair = await pairing.catch(…);                 // overlap 5 awaited
sliceEl.hidden = false; if (pair) connectExact(pair); // overlap 7
panelsOn(); if (!fillMode) show(0);
// The reader's controls (as today)
// The visit report (as today)
await hooks?.run(…)
// The opening's steps, in call order: refuse, dialChecked, dialEarly, startOf, delivered, pairFetched, connectView, connectExact
// What the view tells the page: viewEvents, fail, unshown, showQuality, status, size, makeRoom, watchRoom, pollMetrics
```

Rule: below the opening only function declarations and statements that run after it; every binding a view-event handler reads
sits above `new View`. Keep the names `startOf`, `dialEarly` (docs cite them). Not a split into files: a new module needs the
modulepreload in `index.html`, the warm list in `list.js` and `list.test.mjs`, `deploy/web-files.sh`, `check_equivalence.sh`,
and a missed preload puts a fetch on the cold path.

## Placement that must not move

`View.boot` after the refusals; the ResizeObservers after `delivered()`; `visit.openedAt`; `hooks.arm` (the lab's capture
window); `pairing.catch(() => {})` right after `pairing`; each `boot.*` stamp beside its effect. Error paths as today (`refuse`
throws at top level; the metadata await has no catch: kept, any fix a separate commit; connect's fail-and-rethrow kept).

## Proof that no overlap is lost

1. **Order, deterministic** (new, lab only, about 80 lines, e.g. `lab/page-open/order-trace.mjs`): a Playwright init script logs
   `fetch` URLs, `new Worker` scripts, `Worker.postMessage` kinds and the `boot` stamps in order, for today's link with a pair,
   the dialling link, `?delivery=exact`, `?delivery=level`, `?fill=0`, `?window=v0`; parent and change give equal sequences;
   three mutants must change them (boot after the metadata, pairing after connect, dial after the metadata).
2. **Timed**: `lab/page-open/list-click.mjs` with a before/after arm (copy `client/` with `viewer.js` from a ref, as its
   `MUTANT` and `manifest-preload.mjs`'s per-arm copy do, about 15 lab lines), Williams-interleaved; manifest-preload's rule;
   predicted a tie. `MUTANT=1` on the new file must still lose the saving.
3. `scripts/gate.sh` whole (`crafted.mjs` holds the refusals' words and order).

Size: about 150 lines moved, about 30 changed, net about +10; comments stay under the budget. Review with
`git diff --color-moved=zebra --color-moved-ws=allow-indentation-change`.

## Order against pending branches

`claude/api-v0-d2` does not touch viewer.js. `claude/api-v0-d3` changes `startOf` and already conflicts with the release
(`copyBuffer`, `pack` gone); it is merged after this, by API-V0-GATHER, with API-V0-D3-LEVERS's fix.
