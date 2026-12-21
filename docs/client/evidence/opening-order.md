# The opening's order kept when viewer.js is reorganised

**The question.** `client/viewer/viewer.js` starts each piece of the opening as soon as its inputs exist (the decoder builds,
the view worker's boot, a dialling link's dial, the pair's fetch beside the connect), so the file read out of data-flow order.
Reorganised so that it reads in the order its data arrives, does the page still issue every fetch, worker and message in the
same order, with each overlap started where it was? Asked by the owner, 2026-12-09 (the work ledger's VIEWER-FLOW plan,
`claude/work-ledger:docs/queue/VIEWER-FLOW-PLAN.md`); the protocol below is that plan's §Proof, fixed before the run.

## 1. Protocol (*pre-registered* in the plan, 2026-12-09 15:20 UTC)

* **Order, deterministic.** `lab/page-open/order-trace.mjs` opens the page from two client roots, the parent
  (`claude/release-v0` `d5ec80742`) and the change, and records in the page, in order: each `fetch` path, each `new Worker`
  script, each worker message's `kind`, each `boot` stamp, and when a series' metadata lands. An event counts when viewer.js's
  opening issues it (its outermost viewer.js frame is top-level code or one of the opening's steps), up to the page's report
  listeners and one task after. Two events are left out because the network and the layout place them, not the code: the stamp
  set when the pair lands, and a resize the layout asks.
* **Seven link forms**: today's link to an AV1 view with a pair; a dialling link; `?delivery=exact`; `?delivery=level` on a
  70 px canvas (the level series used); `?fill=0`; `?window=v0`; `?delivery=exact&fill=0&metrics=1` (what follows the connect).
* **Three mutants** of the change, each of which must change at least one sequence: the view worker booted after the metadata,
  the pair fetched after the connect, the dial after the metadata.
* **Timed**: `lab/page-open/list-click.mjs` with a before/after arm, interleaved; predicted a tie (§3).

## 2. Results (*measured*, 2026-12-09, cloud session, headless Chromium, SwiftShader)

**Fixture and its limits.** The contract's grey HTJ2K frame (160 × 160, 16-bit) as a 24-frame series and its level series,
each on a series server on 127.0.0.1; an AV1 view's metadata naming them, its transport the grey server, so the view's
connect and the pair's own downloader run but every view frame is refused by its decoder; the metadata held 1.5 s by the
host so the dial's place against it is not a race; no link impairment. The dialling link's dial is refused (the grey server
serves no `/id/` path), so that form traces the dial and the refusal, not a fill. Main thread only: the view worker's and the
downloader's own order is not recorded (the change does not touch them).

| link form | events | parent = change (run 1, run 2) |
| --- | --- | --- |
| AV1 view with a pair | 18 | yes, yes |
| dialling link | 15 | yes, yes |
| `?delivery=exact` | 15 | yes, yes |
| `?delivery=level` | 15 | yes, yes |
| `?fill=0` | 19 | yes, yes |
| `?window=v0` | 18 | yes, yes |
| exact, `?fill=0&metrics=1` | 17 | yes, yes |

| mutant | changes the sequence of |
| --- | --- |
| view worker booted after the metadata | all seven forms |
| pair fetched after the connect | pair, dialling, `fill=0`, `window=v0` |
| dial after the metadata | the dialling link |

The pair's sequence, as both roots issue it: the manifest fetch; the view worker; the metadata lands; `boot.metadata`; the
pair's metadata and transport file fetched; `openedAt`, `boot.viewWorker`, the worker's `start`; `boot.connect`; the
downloader, `link`, `start`, `connect`; the pair's metadata lands; the exact series' downloader, `link`, `connectExact`.
Raw rows: [`lab/page-open/rows/order-trace-1209-run1.json`](../../../lab/page-open/rows/order-trace-1209-run1.json),
[`-run2.json`](../../../lab/page-open/rows/order-trace-1209-run2.json).

**Timed: owed.** This session's host has neither nginx nor the ingest's build (`ingest/.build`), which `list-click.mjs`
needs. The arm and its command are §3's.

## 3. Verdict and scope

**Same order** (*measured*): on the seven link forms above, the reorganised `viewer.js` issues the same fetches, workers,
messages and stamps in the same order as its parent, twice each, and the test sees each of the three overlaps it was built to
guard move. *Theory*: the timed open is a tie, since nothing the browser does changed order; not measured. Owed, on a host
with nginx and `ingest/tools.sh`'s build: a `REF` arm in `list-click.mjs` serving `client/` with `viewer.js` from a ref, as its
`MUTANT` does, then

```
BUILD=ingest/.build NODE_PATH=$(npm root -g) REF=d5ec80742 node lab/page-open/list-click.mjs 12
```

interleaved, `manifest-preload.md`'s rule for a tie, and `MUTANT=1` on the new file still losing the dial's saving.
