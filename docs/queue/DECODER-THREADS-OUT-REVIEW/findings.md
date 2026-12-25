# DECODER-THREADS-OUT-REVIEW: findings

Reviewed: `claude/decoder-threads-out` `987df2b07` (PR 911) on `claude/release-v0` `9c7399ff8`, against
DECODER-THREADS-OUT's brief and its Result. Blind: this session wrote none of it. 2026-12-25.
Fixtures: a cloud container, Linux x86-64, headless Chromium (Playwright's); the product's built dav1d and OpenJPH,
the vendor OpenJPH package (fetched by `client/decode/wasm/fetch_openjph.sh`), `g8.av1`, `grey-16.j2c`. No emsdk: no
`-pthread` build was made, so no threaded build ran here either. Behaviour only, no time.

## B1 (blocker): two threaded lab users left without their threads

The brief: "no threaded lab variant left without its threads". Two lab pages hand a `-pthread` OpenJPH build to the
product's decoder worker with the build's own glue, not through `lab/decode-threads/loader.js`:

* `lab/downloader-cost/page.js:39-41`, `?decoder=lab:<variant>` → `labDecoder(n)` → `/client/decode/decoder.js`
  (`:48`). Run as `lab:cb2` and `lab:cb2late` by `lab/decode-bench/helper-start/run.sh:11` through
  `lab/decode-bench/builds.mjs`; `cb2` is `-pthread -DOJPH_CB_THREADS=1 -sPTHREAD_POOL_SIZE=1`
  (`lab/decode-bench/helper-start/README.md:18-22`).
* `lab/av1/decode/memory/page.js:24-28`, a variant's `openjph` → `{ glue: `${dir}/${name}.js` ... }` → the probe worker,
  which imports `/client/decode/decoder.js` (`worker.js:3`). Run with `web,cb2,cb4` by
  `lab/av1/decode/htj2k-threads/README.md:35-36` (`make_frames.py:17`); `cb2`, `cb4` are `-pthread` builds (`:18-19`).

*Measured* (behaviour): `reaches.mjs` builds each descriptor as its page does and calls the tree's
`client/decode/htj2k.js` `init` with a recorder glue. Base: `mainScriptUrlOrBlob` = its glue on both; branch: missing
on both (`reaches.txt`). *Theory* (emscripten's pthread glue, as DECODER-THREADS-OUT's own brief says): without it a
glue evaluated as a function body starts its helpers from the worker's own script, so `cb2`, `cb4`, `cb2late` cannot
start their helper. Not run on a real `-pthread` build (none can be built here).
Not affected, by reading: `lab/av1/decode/htj2k-profile/worker.js:10` and `lab/av1/decode/region/worker.js:8` call the
factory themselves with `mainScriptUrlOrBlob`; `lab/decode-bench/copy`'s `pt` starts no helper (`-sPTHREAD_POOL_SIZE=0`);
no other lab user passes `threads` or `simd-mt` (grep over `lab/` and `client/`, `*.js *.mjs *.ts *.html *.py`).

## m1 (minor): `instantiate`'s `options` has no caller

`client/decode/wasm-glue.js:6,10`: after the change no call passes a third argument (grep over `client/`, `lab/`).
It is the hook the lab option came through; dropping it is −1 parameter, and a lab glue reaches its options through
the loader anyway.

## m2 (minor, theory): the loader's start is in lab arms only

`total-time/run.mjs` and `top-first/run.mjs` now put every `lab/.openjph-build` arm (unthreaded `web` too) through the
loader: one more module fetch and import per decoder worker, which the `htj2k` (vendor) and `delivered` arms do not
pay. Between lab arms it is symmetric. B1's fix in `downloader-cost` would add it to `lab:cb2`/`lab:cb2late` and not
to `built`, on a page that measures `new Worker` to `ready`: the fix's page or README says so.

## n1: `docs/merge-readiness.md:960` (V12) says every caller passes `mainScriptUrlOrBlob`; a dated record, left.

## Rerun (passes)

The Chromium check (`DECODER-THREADS-OUT/check/`, `chromium.json` here): the loader's glue in a nested module worker
runs; dav1d through it at 1 thread decodes, at 2 `_av1_open` fails (-48) on the unthreaded build, and with the wrap
mutated out it opens; OpenJPH through it decodes `grey-16.j2c`. The `dispatch` rig over the TS client 299/299; the
flip removed in `flip.js` 297/299, `-all` made `-first` 298/299 (`dispatch-ts*.log`). `client/decode/*.test.mjs`
pass; `scripts/comment_budget.sh` ok. Nothing outside the brief changed (16 files, each the brief's or its docs).
The simpler form: the loader is 22 lines and one `data:` URL; none simpler found that keeps the product free of it.
Not run: `scripts/gate.sh` (no WASM transport build in this container); CI not read (none ran on the PR).

## Fix rows appended

DECODER-THREADS-OUT-FIX (B1, m1, m2) and DECODER-THREADS-OUT-FIX-REVIEW.
