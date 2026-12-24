# CINE-LOG-ON-ASK-REVIEW: findings (2026-12-24)

Blind review of `claude/cine-log-on-ask` `9feac3a88` (draft PR 808 into `claude/release-v0`), against its brief in
`docs/queue-measure-2026-12-22.md` §CINE-LOG-ON-ASK and §Reviews. The reviewer wrote none of the work.

## Verdict

No blocker. **Ready to merge: `claude/cine-log-on-ask`, `9feac3a88`.**

## What was checked

* **The code against the brief's simplest form** (read). `Cine` takes `log`, `null` by default; `tick` does `this.log?.push(...)`;
  the view worker gives `[]` only when `lab.logCine` was set at `start`; `viewer.js` sets it as `Boolean(levers.cine)`, which is
  set only when the page has `?cine=` (`lab/viewer/levers.js`). The product page passes no lab parameter, so its cine allocates
  nothing a paint. The worker's `cine` call still answers `[]` without a log. The one reader of `view.cine()` is
  `lab/viewer/levers.js:89` (read with `git grep`). Nothing outside `client/view`, `client/viewer/viewer.js`, the evidence
  file, the harness, its rows and the line doc changed.
* **The tests rerun** (at `9feac3a88`, this container): `clock` 4/4, `view worker` 5/5, `view` 18/18; the 40 `.test.mjs` files
  the gate runs all pass; `scripts/comment_budget.sh` ok.
* **The mutants redone**, each made and reverted: `clock.js` log always `[]` (3/4), push dropped (1/4); `view-worker.js` log always
  `[]` (4/5), never (4/5); `view.js` ask dropped from start (17/18), always sent (17/18). All six killed.
* **The measurement.** Protocol commit `044e5ffc4` (04:18:10 UTC) precedes the first counted row's commit `316dde73e` (04:19:00,
  one row at 0 s); the code and harness at `044e5ffc4` equal `9feac3a88`'s (empty diff). Order in the rows: after, before,
  before, after, before, after: the page's seeded order. Recomputed from `lab/frame-clock/rows/cine-heap-2026-12-24.csv`:
  0–600 s growth before 1 531, 1 531, 1 538 kB; after 222, 215, 215 kB; 60–600 s before 1 221, 1 221, 1 227 kB; after 42, 35,
  27 kB; playing at every sample. The page's table holds.
* **A short rerun** (measured, this container, 4 cores, the harness's headless Chromium, the same grey 3-frame series at 30
  frames/s, 120 s, 2 pairs in the harness's seeded order; `cine-heap-rerun-120s.csv` here): before grew 443.5, 443.5 kB; after
  180.3, 179.7 kB. The difference, 263–264 kB in two minutes, is about 132 kB a minute, as the page's 60 s pilot and counted runs
  show. A container's heap: behaviour, not a phone's.
* **The lab still reads its paints** (measured, `levers-check.mjs` here, the harness's series and servers, page
  `?post=…&cine=2`): 60 draws at a 33.3 ms period over 2 000 ms. With `viewer.js`'s `logCine: Boolean(levers.cine)` mutated to
  `false`: 0 draws, so that line is held by this check, not by a gate test (m1).
* **Merge onto `claude/release-v0` `8d8f81d40`** (its tip, unmoved since the branch's base): clean; `docs/lines/client.md`
  12 287 bytes (limit 12 288); `check_links.py` 3 unresolved, the same 3 as on `claude/release-v0`.
* **The simpler form looked for.** The brief words the ask as made "at `play`"; the branch carries it on `start`, in the
  constructor's `lab`, the existing lab channel (`docs/design/api-v0.md` D2's door is not built). Carrying it on `play` would put
  a lab argument on the product's `View.play` and its message; the `start` route leaves the product's surface as it was. Not a
  finding: the evidence file names the route.

## Not run here

The full `scripts/gate.sh`: it stops at its prerequisites (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; no
`wasm-pack` in this container, not installed by the procedure's rule). Server tests and the decoders' rebuild are untouched by a
client-only change and were not run. CI runs no gate on this branch (§Merges: only on `claude/release-*`): the coordinator's merge
into the release reads that run.

## Minors (no fix row; for the row that gathers minors)

* **m1.** No gate test holds `client/viewer/viewer.js`'s `logCine: Boolean(levers.cine)`: mutated to `false`, every gate test
  passes; only the lab page check above sees it (0 draws).
* **m2.** The evidence file's "within the minute-to-minute steps of its own curve (0 to 20 kB)": the rows' steps for the after arm
  run from −9 to 20 kB.
