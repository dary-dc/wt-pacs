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

**Run 2, counted** (GitHub run 51166697996 at `dc3f8878c`; one `ubuntu-24.04` runner, 4 vCPU AMD EPYC 9V45, Chromium
141.0.7390.37; rows `lab/decode-bench/c-abi/raw/frame.json`, read in `frame-summary.txt` beside it). Arms' sha256 in
`arms.sha256`: `par`/`parA` `1ad0196b…`/`b0ced178…`, `cabi` `747cde54…`/`7ff1a87e…`, the bytes committed here.

* **Exact** (measured): 12 060 of 12 060 frames, every arm, every cell; the `--mutate sample` run 0 of 201.
* **Glue and module** (measured, gzip -6): `openjph.js` 55 574 → 16 869 B raw, 14 532 → 5 155 gz; `openjph.wasm`
  259 546 → 246 943 raw, 77 846 → 73 095 gz. The ≤ 6 KB gz prediction holds; `-fexceptions` kept.
* **A cold open** (measured, counted not timed; `open-counts.mjs` at `f70997681`, the TS client, the contract's
  grey-16 frame ×24, headless Chromium on this cloud container, three rounds an arm, identical across rounds): bytes to
  the first picture, the document `client/viewer/index.html` (3.7 KB gz) included, 174.6 → **160.7 KB gz (−13.9)**, 542.6 → 492.6 KB raw; the glue 14 645 → 5 174 B and the module
  78 564 → 73 652 B as the page's own gzip counts them; requests unchanged (36 at the host, the glue asked 4 times, once
  on the wire). `htj2k.js` grew by 0.4 KB gz (counted at `d03e1d773`, 51 B gz lighter than `dc3f8878c`'s; no figure moves at one decimal). Prediction (−8 KB or more) holds. Rows `raw/open-counts-{par,cabi}.json`.
* **Decode time a frame** (measured; `cabi` ÷ `par` paired by round, median [range], beside the A/A arm's median):

| set | 1× | A/A 1× | 4× | A/A 4× |
| --- | ---: | ---: | ---: | ---: |
| `g512` (87 × 512² 16-bit) | ×0.994 [0.988–1.006] **faster, resolved** | ×0.999 | ×1.029 [0.657–1.266] | ×1.035 |
| `dbt12_ea1141` (29 × 614×1359 12-bit) | ×1.009 [0.993–1.022] **slower, resolved** | ×1.000 | ×1.028 [0.878–1.148] | ×1.017 |
| `dbt12_c` (68 × 931×2124 12-bit) | ×1.004 [0.993–1.018] | ×0.999 | ×1.007 [0.949–1.044] | ×1.008 |
| `dbtproj_ge` (9 × 1914×2572 14-bit) | ×1.001 [0.993–1.020] | ×0.999 | ×0.994 [0.926–1.037] | ×1.014 |
| `syn2d_d` (4 × 2394×2850 12-bit) | ×1.005 [0.978–1.021] | ×1.000 | ×0.991 [0.952–1.089] | ×1.001 |
| `ffdm_a` (4 × 2560×3328 12-bit) | ×1.004 [0.963–1.040] | ×1.002 | ×1.025 [0.914–1.115] **slower, resolved** | ×1.006 |

  Unmarked cells lie within the A/A arm's range, lowest and highest dropped. `dbt12_ea1141` 1×: the A/A range is
  0.987–1.009, `cabi`'s median 1.009 just past it; `ffdm_a` 4×: 0.944–1.023 against 1.025.

**Verdict** (scope: Chromium 141 on one 4-vCPU runner, these six sets, 10 rounds; no phone, no other engine). Exact, the
glue under 6 KB gz and the open 13.9 KB gz lighter: those predictions hold. The decode-time prediction is **refuted as
pre-registered**: two of twelve cells are slower beyond the A/A range, by 0.9 % and 2.5 %, and one is faster by 0.6 %.
By this page's table the change is **not adopted as is**. Two slow cells are unlikely to be chance under this rule
(*derived* from the rows): with the arms exchanged within each round, the rule resolves 0.47 cells of 12 on either side
and 0.27 on the slow side (0.44 and 0.27 with all three arms exchanged), so two or more slow cells by chance come about
3 times in 100 (Poisson); `chance.py` beside `run.sh`, its output `raw/chance.txt`. *Corrected 2026-12-22, from the
review:* this said "a few cells resolved by chance on either side are expected", as if each cell's band were the
test's spread; the rule tests a median of ten ratios against the band of ten single A/A ratios, and a median rarely
leaves that band. A candidate mechanism (*theory*, not measured): the wrapper's source loops are unchanged but their
compiled body is not; in `--profiling-funcs` builds of both sources at otherwise equal flags, the parent's
`readHeader` and `decodeLevel` are functions of their own and this branch inlines both into `HTJ2KDecoder::decode`, so
the per-line clamp-and-interleave loop's layout and register allocation can differ; the call into the build is
microseconds a frame against the 2.6–179 ms here. A second run is not chosen here: it would be a new protocol,
pre-registered.

**Not changed, and why:** five lab tools call embind on the product's build directly
(`lab/av1/profiles/decoders.js`, `lab/av1/delivery/residual/{pixel,apart}.js`, `lab/av1/audit/c_arm.js`,
`lab/htj2k-tiles/improve/decode/worker.js`). Each measured the embind build at its own commit and stays valid there;
run on this tree they would stop at `new M.HTJ2KDecoder()` (not a constructor) rather than measure anything wrong.

## For the owner, in plain words

The decoder's start-up script is now a third of its size, and a first visit to an HTJ2K series downloads about 14 KB
(gzipped) less: 161 KB instead of 175 KB before the first picture. Every frame still decodes to exactly the same
pixels. Decoding a frame took the same time within noise in nine of twelve measured cases, 0.6 % less in one and 0.9 %
and 2.5 % more in two. The rule written before the run says that is enough not to adopt it as is. Those two slower
cells are probably real, not chance: were the two versions equally fast, this test would flag fewer than one of the
twelve cases on average, and two slower ones about 3 times in 100. A likely reason, not measured, is that the compiler
laid out the decoding loop differently. So the choice is 13.9 KB gz less on every first HTJ2K open against a decode
that is probably 1–2.5 % slower on two of six image sets: take it as is, or have a second, pre-registered run on those
two cells first.
