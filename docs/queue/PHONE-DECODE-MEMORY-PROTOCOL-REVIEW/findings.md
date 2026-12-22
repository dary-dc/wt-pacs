# PHONE-DECODE-MEMORY-PROTOCOL-REVIEW: findings

Blind review (this session wrote none of the work) of PR 606, `claude/phone-decode-memory` at `f1177f383` (base
`claude/phone-viewer-driver` `a684cfa5a`), against its brief (`docs/queue-measure-2026-12-22.md` §PHONE-DECODE-MEMORY-PROTOCOL)
and §Reviews. Read 2026-12-22 02:40–03:30 UTC.

## What holds

* **Pushed before any counted run.** The page `docs/client/evidence/exact-decode-and-frame-memory-on-a-phone.md` landed at
  `008750ca1`, before the driver's cells (`c6590dab6`); no counted row exists anywhere (§5 "None yet").
* **The page opens with the decision** (C9, and which links are wire- or decode-bound), each outcome and what it leads to,
  predictions with what refutes each, the frame sizes named, fixtures and limits named before the run.
* **Its numbers recompute from their sources.** 133–135 ms ÷ 1.74–1.24 = 76–109 ms a decoder (the page rounds to 78, as
  `claude/link-targets:docs/transport/link-profiles.md` does with 26–36 ms × 3); 2.15 MB × 8 ÷ 36–26 ms = 478–662 Mbit/s;
  the interval's coverage for 6 and 7 pairs (96.9 %, 98.4 %) and its *k* for 9 (96.1 %) are what `median_interval` returns.
* **C9's rule as `claude/paths-inventory:docs/paths-inventory.md` §Proposals states it** ("lower than transferred's in every
  interleaved pair, by more than the pairs' 95 % interval, and its fill is no slower"), read the strict way, and
  `frame_memory_rule` computes it as the page writes it: memory clause, then the fill clause on the lower bound of
  shared − transferred.
* **Arms differ by `pixels` alone**, both through `?opts=` (so both load `lab/viewer/levers.js`); E's cached open fails unless
  every frame came from the cache, and the cache holds coded frames (`client/transport/downloader.js` `read` → `inHand`), so
  the cached arm does decode. The wipe clears `localStorage`, so the preset is the default `nearby` (no keep part).
* **Claims rerun:** `viewer_cells_test.py` 33 tests OK; `scripts/comment_budget.sh` passes. Nothing outside the brief changed
  (the page, the driver and its tests, `lab/phone/README.md`, one line each in two `design.md`s and two line docs).
* **The simpler form:** extending `viewer_cells.py` (which already opens the viewer over DevTools and reads its report) is
  simpler than a second driver; `lab/devices` has no viewer open or PSS sampler to reuse.

## Blocker

**B1. The renderer PSS is every app's sandboxed processes, not Chrome's.** `RENDERERS_PSS_SH` takes every process whose name
holds `sandboxed_process` (`awk '/sandboxed_process/'`). On Android that matches every WebView renderer of every other app
(`com.google.android.webview:sandboxed_process0:…`) as well as Chrome's (`com.android.chrome:sandboxed_process…`). The page
(§3, §4) and the README say *Chrome's* renderers. It is not a constant: under memory pressure, which the page predicts for the
shared arm on `dbts_b1` and `dbts_c1`, Android's low-memory killer removes background processes first, so another app's
renderer vanishing lowers that arm's sum, biased toward shared (*theory*). The rows would not be what the page says.
*Fix:* match Chrome's own processes (`/^com\.android\.chrome:sandboxed_process/` on the NAME column, or by Chrome's package),
a test on a `ps` listing holding a WebView renderer.

## Major

**M1. The page's thermal stop rule is not in the driver.** §3 *Stop rules*: "Battery over 40 °C at a pair's start: pause until
under 38 °C, noted in the rows." `viewer_cells.py` records `batteryC` per open but never pauses or notes a pause. *Fix:* the
pause at a pair's start (a row `{"kind": "pause", …}`), tested; or the page says the operator does it by hand, before the run.

**M2. Six mutants of the new rule and read survive** (redone here, each alone, the 33 tests run):
`fill[0] > 0` → `fill[1] > 0` (the fill clause's bound: a fill interval straddling zero then removes shared; this is the
page's predicted tie); dropping the void-pair removal (both renderers killed); `setdefault` → overwrite (the last open of a
pair's arm instead of the first); dropping the `ok or killed` filter (a failed, unkilled open counted); `decoders()` → 3 (no
test with fewer than three cores); `mem[0] > 0` → `>= 0`. The code is right on each (read here); the tests do not hold it.
*Fix:* a case for each. (The `all(x > 0 …)` clause's removal also survives, but it is equivalent at 6–8 pairs and needed at 9
or more, as the page says: not a finding.)

## Minor

**m1. `--read` omits Q1's own refutation tests**: `dbts_b1`'s median cached decode inside 78–109 ms, the three volumes' decode
a megapixel within 25 %, and each cold open's decode floor ÷ fill (refuted above 0.8). Each recomputes from the rows, but the
read should print them as it prints C9's verdict.

**m2. The crossover's frames are not the bytes' frames.** `coded_bytes` divides `view.bytes` (the downloader's arrivals) by
`frames.received` (the page's frames); the report carries `view.linkFrames`, the same counter's frames. Under `nearby` they
agree (*theory*); use `linkFrames`.

**m3. The achieved sampling interval is not reported.** §4 bounds a missed peak by "a second's growth"; one `dumpsys meminfo`
per renderer may take longer than a second on a phone (*theory*, not measured here). `--read` should print each cell's median
interval between samples so the limit can be checked against the rows.

## Note

* The README's dry run uses a 90 × 70 frame held whole, so M's main case (decodes past the memory window) never ran off a
  phone; the page and README say so. The dry run was not rerun here: `ingest/tools.sh` needs `meson`, not installed in
  this container, to build OpenJPH's `ojph_compress` (the procedure forbids installing it); the fix row's dry run reruns it.
* `scripts/gate.sh --quick` cannot run in this container: `client/transport/wasm/pkg/transport_wasm_bg.wasm` is missing and its
  toolchain is not installed (the procedure forbids installing it). No CI gate runs on this branch (§Merges: only `claude/release-*`).
