# PAGE-MESSAGES-TRIM-REVIEW: findings

Blind review of PR 684, `claude/page-messages-trim` at `b79ccae91` (base `claude/release-v0` `524e57ed0`), by the queue's
§Reviews for code, 2026-12-22 23:24–23:40 UTC. Reviewer wrote none of the work.

## What was rerun (measured, a cloud container, Node 22, headless Chromium with SwiftShader)

* The gate's 40 distinct `node …test.mjs` files: all pass.
* `npx tsc` over the four configs the gate names (after `client/transport/ts/build.sh`): `typed`.
* `node client/paint/check.mjs`: every 1:1 whole-pixel cell equals the reference; the oversize frame refused by name.
* `sh deploy/web-files_test.sh`, `scripts/comment_budget.sh`: pass.
* Mutants redone, each on `b79ccae91` with one product change undone, its test run: 8 of 8 killed: the consumer's own
  `closed` reason (`m.reason` back), `perDecoder` back in `PRODUCT_KEYS`, `join` made to dial, the telemetry reply without
  the stamps, the recycle stamp dropped, the controller's `resumedAt` merge dropped, `join` carrying a `url`, a handler back
  in `paint-worker.js`.
* Not run: `scripts/gate.sh` (no WASM build here, as the row's own log says), the dispatch browser contract. No Actions run
  exists for the branch's head (`actions/runs?head_sha=b79ccae9…`: none), so CI's gate has not been read either.

## Readers looked for, per removal (by reading, `lab/`, the device kit in `lab/devices/`, an embedding app per `docs/design/api-v0.md`)

| removal | reader found |
| --- | --- |
| decoder `done.byteCount` | none in the product; lab decoders still send it (harmless, nothing reads it) |
| coded `frame.decoded` | none |
| `closed.reason` | none (the dispatch rig waits on `kind` only) |
| `connect`'s url/certHash/opts on the dialled path; `View.dial`'s url/certHash/config | `viewer.js` only, changed with it |
| `worker` option of `View.dial`/`connectExact` | none |
| `perDecoder`, `askDepth` to `LAB_KEYS` | the dispatch rig (lab keys still accepted: no behaviour change) |
| `resumed`/`recycled` kinds → `telemetry()` | session-survival, fill-cut, top-first, total-time pages and the dispatch rig: moved. **`lab/downloader-cost`: not moved (B1)** |
| `paint-worker.js`'s handler | the paint check, through the new `painter-worker.js`; `settle-count-worker.js` imports the module only |

## Blocker

**B1. `lab/downloader-cost` loses its resume count silently.** `lab/downloader-cost/page.js:95,184` sets
`result.stats = { ...c.stats(), mediaReads }` from a `DownloaderClient`; `reads.mjs:121` reads
`resumes: r.stats.resumedAt?.length ?? 0` and prints it in its table's "resumed (visits, resumes)" column. After the
trim `stats()` has no `resumedAt` (`consumer.js:203`), and `?. ?? 0` turns that into 0 with no error: a visit that resumed
is reported as clean. Fix: the page reads `(await c.telemetry()).resumedAt` before it closes, as the four moved pages do;
`reads.mjs` drops the `?.` so a missing field fails loudly. Checked by: a unit or a dry check that `reads.mjs` throws on a
result without `resumedAt`.

## Minor

* **m1. `telemetry()` after close answers without the stamps.** `#ended()` (`consumer.js:214`) returns
  `{ link: null, arrivals: null, cached }`; a reader of `.resumedAt.length` throws there, where `stats().resumedAt` was an
  array before. No current caller reads after close (each lab page calls `telemetry()` before `close()`; the controller's
  `ledger` runs on a live view), so nothing breaks today. Fix: `resumedAt: null, recycledAt: null` in `#ended()`, as
  `arrivals` does, and the README's sentence says so.
* **m2. A fifth argument to `View.connect` is now ignored, and dials a second downloader.** Before, `connect(url, hash,
  opts, issuedAt, dialled)` joined `dialled`; now the fifth argument is dropped and `View.dial` runs again: two
  downloaders, two dials, no error. The viewer is changed; an app that copied its call would not be told. SURFACE-CENSUS-REVIEW
  M2 asked for "stays or is named an app change". Fix: `connect` refuses a fifth argument by name (pointing at `join`), and
  `docs/design/api-v0.md` §4's *Today* list names `join` (it lists `View.dial` and `connect`, not `join`).

## Nit

* n1. The trim's Result counts "39 node tests"; the gate names 40 distinct test files. Nothing hangs on it.

## The simpler form

Looked for: `#open(opts, dial)` with a no-op for `join` is the smallest shared start; `CLOSED` as one constant is simpler
than the reason on the wire. Nothing simpler found.

## Verdict

Not ready to merge: B1. PAGE-MESSAGES-TRIM-FIX (B1, m1, m2) and its review appended to `docs/queue-measure-2026-12-22.md`.
