# CODE-THE-PRODUCT-RUNS-REVIEW: findings (2026-12-25)

Reviewed: PR 858, `claude/code-the-product-runs` at `b1caadc78`, against its brief (CODE-THE-PRODUCT-RUNS, plan (1)–(5)) and
§Reviews. Reviewer: a session that wrote none of it. Fixtures of every rerun here: one cloud container (4 cores, Linux), headless
Chromium from playwright 1.63 (SwiftShader), the contract's grey-16 frame three times as `run_check.sh` packs it; no WASM client
(`wasm-pack` absent, so `--client wasm` and the gate past its prerequisites were not run); every read a page-cache hit. Coverage, not
time: nothing here is timed.

## What holds (rerun)

* **Pre-registered before the first counted run.** `248a88af1` (01:33) holds the question, prediction, fixtures, visits and classes;
  the raw rows land in `b1caadc78` (01:57); the pre-registered part is unchanged after it (`git diff 248a88af1 b1caadc78`, additions only).
* **The server's numbers recompute** from `server-both.tsv`: 2 175 lines, 1 341 run, 834 not; `server-visit.tsv` 1 185. The lab-arm
  class's 322 is the sum of its files' unrun lines (loss_bound 109, restart 100, tuning 33, fod 17, frame-envelope 21, wire 16, plus
  `serve_raw` and `Link::Raw`).
* **The tool's own test and its two mutants** reproduce: `browser-coverage.test.mjs` ok; no worker coverage → `TypeError … 'fns'`;
  a zero count taken as run → `neverOnPage: the function and its body agree` fails.
* **The guard is green** on the branch with the ledger fetched, and **red on an empty owners file** (16 flags and `threads`).
* Comment budget green; line docs within 12 288 bytes; `check_links.py` red on the same three links as `claude/release-v0` `2b7610d05`
  (`docs/av1/queue.md:180`, `docs/cloud-queue.md:9`, `:230`). CI ran nothing on `b1caadc78` (0 check runs).

## Blockers

**B1. The page's line counts include lines of functions that never ran** (measured). V8 resets counts at each take; in a take that
falls while an async function waits on an `await`, the function's own count is 0, so V8 leaves out the nested functions it holds that
never ran (their parent is not covered), and reports the continuation after the `await` as one counted block. `innermostRun` then
marks every line of those nested functions run. Repro, `repro/` here: `open()` awaits 450 ms, then defines `remember`, never called;
the preload reports line 4 (`return i * 2`, inside `remember`) as run, while `remember` itself is reported never run. In the committed
rows: `client/transport/cache.js` 91 of 91 lines run with `read`, `remember`, `drop`, `room` never run (`page-visit.json`);
`client/viewer/viewer.js` 429 of 429 with 24 functions never run (`page-both.json`). Rerun here (the ts client's checks of
`run_check.sh` and its other checks, `fallback-check.mjs` among them): `fallback-check.mjs` alone gives `cache.js` 91/91, the others
62–87/91; over the union, a line inside a function no take ran is not run (`repro/report-fixed.mjs`, one condition) moves `cache.js`
91 → 81, `viewer.js` 429 → 380, the total 3 423 → 3 355 of 7 229 (−68 lines, about 1 point). Scope: my rerun, no WASM client and no
reader's visit; the committed 85 % is likely about 1–2 points high, and the per-file rows more. The list of functions never run is
not affected (it is read from function ranges); the verdict "mostly one way" likely holds, but the published numbers are not what the
tool measured and CODE-NOT-RUN-IS-TESTED would inherit the hidden lines.

**B2. The guard never checks an owner** (measured). `product_files` keeps `scripts/settings-owners.txt` (only `scripts/unset_settings`
is excluded), and every owners line is `--<flag> <owner>`, so `grep -qe "--$f\b" $files` finds each owned flag in the owners file
itself and `owned` never runs. With `LAB-FLAGS-OWNED` replaced by `NO-SUCH-ROW-DONE` the guard stays green (exit 0); with the owners
file excluded (`-e "^scripts/settings-owners"`) it turns red on the same edit, and stays green as committed. So the page's "a row
that ends done with its setting still in the code turns the gate red" is false for every flag; it holds for `threads` alone (an
owners line has no `threads:`).

## Majors

**M1. The deploy's proxy path is filed as error handling.** `deploy/compose.yml` (the default deploy) starts the server with
`--websocket --websocket-behind-proxy` and `VISIT_REPORTS=1` (`--reports`); `visit.mjs` starts it as `compose.host.yml` does
(`--websocket`, no proxy, no reports). `websocket.rs`'s `named_reader` and `admit` (the reader from `X-Real-IP`, its admission) are
the default deploy's path for every WebSocket reader, not error handling; the page's class table puts them in "error handling (about
255)". The pre-registration's "the server as the deploy starts it" holds for the host form only. Fix: those lines in "the product's
path, not visited" (as the cold read), the visit's scope named as `compose.host.yml`'s.

**M2. Settings the guard cannot see** (read). (a) An environment setting in the default build: `WTPACS_READ_PATH=pool`
(`server.rs:193`, `read_path.rs:30–44`), the tile reader's pool instead of the ring, set by no product or deploy file. (b) An option
read without `??`: `cfg.networkChange` (`downloader.js:700–707`), which the page itself names a lab arm. (c) An option "set" by
turning it off: `readMin` (`frame-session.ts:107`, the BYOB reader `byobReader`/`readEnvelopeInto`/`readInto`, a second way of reading
a stream) passes because `ws-session.ts:17` writes `readMin: undefined`; only `client/contract/dispatch-rig.ts` and the telemetry tests
set it. The guard's claim covers `#[arg(long)]` and `x ??` only; the page should say so, and these three need owners or removal.

**M3. A second way the page does not list.** `readMin`'s BYOB path (M2 c) never ran in either bundle (`page-both.json`: `byobReader`,
`readEnvelopeInto`, `readInto` never, in `session.js` and `ws-session.js`) and is absent from the page's account of the unrun functions
and from the held fix rows. It belongs with UNCALLED-CODE or LAB-FLAGS-OWNED, for the owner's word, and on WHAT-STAYS-LIST.

**M4. `--advise-tile-names` has no live owner** (the brief's check). `scripts/settings-owners.txt:8` names SIMPLIFY-NOW, whose step 4
no longer removes it (LEFTOVERS-CENSUS-FIX: kept while PR 648's run is owed, arm A2, `lab/disk-readers/run.sh:40` on
`claude/disk-readers`). Every DISK-READERS-PLAN row is done and no row runs PR 648's hosts' runs ("which the coordinator schedules",
DISK-READERS-PLAN-FIX-2-REVIEW). Once B2 is fixed, SIMPLIFY-NOW ending turns the gate red on a flag kept on purpose. Fix: the
coordinator queues the run (held if it must be); the owners line names that row. Until it exists, the owners line stays and the page
says the run has no row.

## Minors

* m1. `browser-coverage.cjs` keys a take by its largest reported function end, not the served length: a later take that reports fewer
  functions gets a new, shorter key (the repro shows `/mod.js@157` and `@156`). `report.mjs`'s shift is then 0 for a file served
  changed (`fallback-check.mjs`'s `session.js`), so that take's ranges sit 32 characters off. Fix: key by the script's length
  (`Debugger.scriptParsed`'s `length` or the top-level range when present) or by URL alone with the served prefix known.
* m2. The pre-registered "a refused series" reached no server: `?series=no-such-series` stopped at `dev-server.py`'s 404 for
  `dev-transport.json` (`visit.log`), so `SeriesRefusal::*` and `log_series_refusal` were not exercised by the visit that named them.
* m3. `product_files` takes all of `scripts/`, the measurement drivers too: `--force-pool-reads` counts as set by
  `scripts/perf_counts.mjs` alone; `--bind`, `--port` by `pgo_build.sh` and `wtcompat.py` among others.
* m4. The gate was not run here past its prerequisites (no WASM client in this container); the steps this PR touches were run by hand.

## Fix rows

CODE-THE-PRODUCT-RUNS-FIX and its review, appended to `docs/queue-measure-2026-12-22.md`. CODE-NOT-RUN-IS-TESTED, which runs the same
tool, now also needs CODE-THE-PRODUCT-RUNS-FIX done (B1 hides exactly the lines it looks for).
