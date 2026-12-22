# PHONE-DECODE-MEMORY-PROTOCOL-FIX-REVIEW: findings

Blind review (this session wrote none of the protocol, its review or its fix) of PR 606, `claude/phone-decode-memory` at
`23048eb7b`, against `PHONE-DECODE-MEMORY-PROTOCOL-REVIEW/findings.md` (reviewed at `f1177f383`) and
`docs/queue-measure-2026-12-22.md` §Reviews. Read 2026-12-22 03:10-03:40 UTC.

## Each finding

* **B1 closed.** `RENDERERS_PSS_SH` keeps a process only when the NAME column (`$2`) starts `com.android.chrome:sandboxed_process`;
  the new test runs the real shell string under `sh` against a fake `ps` listing (Chrome's browser, renderer and GPU
  process, a WebView renderer, another app's sandboxed process) and reads 102, Chrome's renderer alone.
* **M1 closed.** `cool_down` runs once per (cell, pair) in `drive` (a pair spans all arms, origins and series in `plan`, so
  this is the page's "a pair's start"); over 40 °C it polls every 30 s until under 38 °C and writes `{"kind": "pause", ...}`.
  `Phone.state` divides `dumpsys battery`'s tenths by 10, so the °C compare is right (read). The page's stop rule now says
  the driver does it.
* **M2 closed.** The six listed mutants redone here, each alone, 40 tests: five killed; `mem[0] > 0` -> `>= 0` survives and is
  equivalent (*derived*): `median_interval` returns order statistics of the data, so with `all(x > 0)` its lower end is
  positive already.
* **m1 closed.** `decode_predictions` prints `dbts_b1`'s cached median against 78-109 ms, the megapixel spread against 25 %
  and each series' cold floor ÷ fill against 0.8 (verdict on `dbts_b1`, as §2 refutes on it only); `MEGAPIXELS` match §3's
  frame sizes. **m2 closed:** `coded_bytes` divides by `view.linkFrames` (`client/viewer/telemetry.js` sets it from the
  same arrivals as `bytes`). **m3 closed:** M's rows carry the median and longest gap between PSS samples.
* **The page's predictions and rule unchanged.** Its diff touches only the dated note (top), §3's measures and the stop
  rule's wording; §1 and §2 are byte-identical.
* **Nothing outside the brief:** six files, the page, the driver, its tests, `lab/phone/README.md`, two line docs.
* **Rerun:** `viewer_cells_test.py` 40 OK; `scripts/comment_budget.sh` OK. Not rerun: the desktop dry run (OpenJPH's build
  needs `meson`, absent here) and `scripts/gate.sh` (`client/transport/wasm/pkg` and `wasm-pack` absent; installing is
  forbidden); no CI gate runs on this branch.

## Mutants redone (32, `mutants.py` here; each alone, the 40 tests run)

24 killed, including every mutant of B1's filter and M1's pause (threshold, wait condition, row, call, once a pair).
Survivors, none a blocker (the code is right on each, read here):

* **n1.** `decode_predictions` dropped from `read()` survives: the tests call it directly, none checks that `--read` prints
  it. A `read()` test over E rows asserting a "holds"/"refuted" line would hold m1's wiring.
* **n2.** Dropping `r["ok"]` in `decode_predictions` survives: no failed E open in its test (a failed cached open still
  carries a decode time).
* **n3.** A wrong `MEGAPIXELS` constant (`dbts_a1` 1142 × 1142) survives, and the boundaries (`>=` 25 %, `<` 78/109) do too:
  the test's values sit far from each bound.
* **n4.** `mem[0] > 0` is dead code beside `all(x > 0 ...)` (above); dropping `all(...)` survives too, equivalent at 6-8
  pairs only, as the protocol's review said. The simpler form keeps `all(...)` alone, or a 9-pair test holds both.
* `$2 ~ /^com.../` -> `$0 ~ /com.../` survives and is equivalent on a `PID NAME` listing.

## Verdict

No blocker. **Ready to merge: `claude/phone-decode-memory`, `23048eb7b`** (PR 606, into `claude/phone-viewer-driver`; not
merged by this row). n1-n4 may ride with the phone sitting's next change to the driver; none changes a row or a verdict.
