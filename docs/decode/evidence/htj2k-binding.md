# Does the HTJ2K decoder need embind?

Opened 2026-12-22 by the session that builds the change, from the open's count (`claude/work-ledger:docs/queue/WASTE-OPEN/page.md`
fix B): the product's OpenJPH build is linked with `--bind`, and its glue was 55 574 B raw against dav1d's 10 779 on
plain exports. This page was pushed before the first counted run; its commit is cited in the result below.

## The decision

Replace `htj2k_decoder.cpp`'s `EMSCRIPTEN_BINDINGS` with `extern "C"` exports in `dav1d_wrap.c`'s form, drop `--bind`,
and have `client/decode/htj2k.js` call them (it keeps taking npm's package, which the contract rig runs, in its embind
objects). Same pins (emscripten 3.1.74, OpenJPH 0.33.0), same flags otherwise, `-fexceptions` kept.

| outcome | leads to |
| --- | --- |
| glue ≤ 6 KB gz, every frame exact, the open lighter by ≥ 8 KB gz, a frame not slower beyond the A/A spread | adopt: the branch goes to review for `claude/release-v0` |
| glue above ~6 KB gz (`-fexceptions` or the C++ runtime keeps it) | stop, report the size |
| any frame not exact | not adopted; the cause is found first |
| a frame slower beyond the A/A spread in any cell | not adopted as is; the cell and its size are reported |

## Predictions

* **Glue** (measured as the build's output before this page, not a run): `openjph.js` 16 869 B raw, 5 155 B gzip -6
  (was 55 574 / 14 532); `openjph.wasm` 246 943 B raw, 73 095 gzip -6 (was 259 546 / 77 846): embind's C++ side goes
  with its JS. Prediction: ≤ 6 KB gz holds.
* **A cold HTJ2K open's bytes** by `lab/page-open/open-counts.mjs` (`claude/waste-open` at `f70997681`), the product's page, TS
  client: **−8 KB gz or more** (theory, from the sizes above: about −14 KB, the glue fetched once a visit, the `.wasm`
  once). Refuted if the count falls by less than 8 KB.
* **Decode time a frame** (theory): a tie. The decode is OpenJPH's code either way; what changes per frame is one embind
  dispatch replaced by a direct export call and a `FrameInfo` read from the heap instead of an object built by embind,
  microseconds against milliseconds. Refuted if `cabi`'s median ratio lies outside the A/A arm's range (lowest and
  highest dropped) in any cell, slower side.
* **Exactness**: every frame's digest equal to the set's, every arm; the `--mutate sample` run fails every frame.

## Protocol

* **Arms.** `par`: `claude/release-v0` `524e57ed0`'s committed `openjph.{js,wasm}` (embind); `parA`: the same files under
  a second name (A/A); `cabi`: this branch's build. All three through this branch's `client/decode/decoder.js` and
  `htj2k.js` (the embind path for `par`/`parA`, the C ABI for `cabi`).
* **Run.** `lab/decode-bench/c-abi/run.sh g512,dbt12_ea1141,dbt12_c,dbtproj_ge,syn2d_d,ffdm_a`: `lab/av1/tools/newer/decode.mjs`,
  10 rounds, throttles 1× and 4×, Chromium 141 (Playwright 1.56.1), a fresh browser a cell, arms in a Williams order every
  round; the sets as `docs/decode/evidence/emscripten-6-pin.md` (`claude/decoder-repin` at `0f9e7e204`) ran them, `ffdm_a` for
  full-field. One GitHub `ubuntu-24.04` runner (4 vCPU), `.github/workflows/openjph-c-abi.yml` on this branch.
* **Read.** `node lab/decode-bench/emsdk/summary.mjs frame.json --ref ojph-par-3.1.74 --arms ojph-parA-3.1.74,ojph-cabi-3.1.74 --bar 1 --aa ojph-parA-3.1.74`
  (the arms by the names the harness writes).
* **Build and gate.** The same workflow runs `scripts/gate.sh` in full, as `gate.yml` does: the decoders rebuilt from
  their pins must be the committed bytes, and the contract rig's decoder clauses run on both decoders.
* **Limits.** A runner's times are quoted only between these arms; no time here is a phone's or a reader's.

## Results

**Run 1, not counted** (GitHub run 51163357174 at `d03e1d773`, rows `lab/decode-bench/c-abi/raw/run-1/`): `cabi` decoded
0–6 frames of a set exact and failed the rest with "Cannot perform %TypedArray%.prototype.set on a detached ArrayBuffer".
The cause was this branch's `htj2k.js`, not the build: `M.HEAPU8.set(bytes, M._htj2k_encoded(…))` reads the heap's view
before the call that sizes the codestream's buffer, and once that call grows the heap the view is detached. Fixed by
taking the address first; `htj2k.test.mjs` now decodes over a stand-in whose buffer call grows the heap, and fails on the
old order (mutated: 2 checks fail). Node's `level.test.mjs` had passed on the real build because its frames never grew
the 4 MB heap. The same run's gate stopped at `check_links.py` on two of this page's paths, named since beside their
commits. Run 2 is the counted run.
