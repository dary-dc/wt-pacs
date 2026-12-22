# Should the decoders be built by emscripten 6.0.11 instead of 3.1.74?

Protocol written 2026-12-22 by the session that builds the candidate (queue row DECODER-REPIN), pushed before the first
counted run. The rule is P-EMSDK's, as written in [`../README.md`](../README.md) §P-EMSDK; nothing here rewrites it.

## The decision

The candidate is `claude/decoder-repin`: `client/decode/wasm/build/pins.sh` at emscripten 6.0.11 (release `f6264d4a`)
and its Node 24.19.0, `inside.sh` adding `wasmBinary` and `mainScriptUrlOrBlob` to 6.0.11's default
`INCOMING_MODULE_JS_API` for both glues (the recipe fix §P-EMSDK owed), every other pin unchanged (OpenJPH 0.33.0,
dav1d 1.5.4, xxHash 0.8.4). `client/decode/wasm-glue.test.mjs` checks that each glue reads one `.wasm`, the one checked
against the manifest; it fails when `wasmBinary` is not passed (mutated 2026-12-22).

| outcome | leads to |
| --- | --- |
| The rule holds: a frame and a cold ask ≤ ×0.97 on every set at 1× and 4× in ≥ 8 of 10 rounds, and no fill over ×1.01 | the PR goes to its review as the new pin |
| The rule fails and no cell is worse beyond the A/A arm | the pin stays at 3.1.74; the cells go to the owner beside EMSDKNET's (below) |
| A cell is worse beyond the A/A arm | the pin stays; the cell is named, and the Result says why nothing ships to fix |

**The owner's pending call.** EMSDKNET (§EMSDKNET of the README) ended "the cells, for the owner": nothing worse, the
projections better, six frame cells not conclusive on its host. The codecs page did not adopt the pin "by its every-set
rule" (`docs/codecs/README.md`, the emscripten row). This run does not replace that call; where the rule fails it adds
a second host's cells to it.

## Arms, cells, order

* **Arms.** `del`: the decoders as `claude/release-v0` commits them (3.1.74). `em6`: `claude/decoder-repin`'s build,
  made by CI from this branch's recipe. `delA`: `del`'s two files under a second name, sha256 equal — the A/A arm.
* **Sets** (P-EMSDK's): `g512` (synthetic, 87 × 512², reported), tomosynthesis 614×1359 (`dbt12_ea1141`), 931×2124
  (`dbt12_c`), projections (`dbtproj_ge`), synthesized 2D (`syn2d_d`), full-field. *Full-field is `ffdm_a`*
  (4 × 2560×3328, EA1141), not the earlier run's `ffdm_d`, which cannot be fetched since its source's version 2
  ([`../../FIXTURES.md`](../../FIXTURES.md)); the cell is the protocol's "full-field" on another detector, said.
* **Measures.** A frame (`lab/av1/tools/newer/decode.mjs`), a cold ask (`--fill 1`) and a fill
  (`lab/av1/delivery/total-time/run.mjs`) at 50 Mbit (`r50000`) and `lte-good`, 1× and 4× CPU throttle, 10 rounds,
  Williams-ordered by the harnesses, the three arms inside each cell. The server runs the release's default controller,
  BBR, in every arm (EMSDKNET ran `cubic-restart`, then the lab's); the toolchain is the only difference between arms. Every frame checked exact against the set's
  checksum; `--mutate sample` run once and must fail every frame.
* **Machine.** GitHub's standard `ubuntu-24.04` runner (4 vCPU), Playwright 1.56.1's Chromium. One job holds every arm
  of its cells, so the arms of a cell are always on one machine; cells in different jobs are not compared. Runner
  times are quoted only as one arm ÷ another in the same job (§CI machines of the queue file), never as a reader's wait.
* **A/A.** A cell is *resolved* when `em6`'s median round ratio (÷ `del`, paired by round) lies outside the range of
  `delA`'s round ratios with its lowest and highest dropped. The A/A arm adopts nothing; it names what this runner can
  tell apart. Misses (`VOID` visits, failed rounds) are counted and reported.

## Predictions (theory from the earlier runs, not measured here)

* A frame: the projections better, ×0.85–0.93 (EMSDKMEASURE ×0.886–0.931, EMSDKNET ×0.850–0.929); every other set
  ×0.95–1.03 with fewer than 8 of 10 rounds ≤ ×0.97. **So the rule is predicted to fail**, on the frame cells of the
  tomosynthesis volumes and `g512` first.
* A cold ask ×0.96–1.02; a fill ×0.99–1.01 (the wire is the fill's clock).
* Refuted if every set reaches ≤ ×0.97 in ≥ 8 of 10 rounds (the newer OpenJPH 0.33.0 or the runner changing the
  picture), or if any cell is worse beyond A/A (a toolchain loss the earlier hosts did not see).

## Results

*Misses so far.* Run 51138057982 (2026-12-22 18:40 UTC) stopped before a counted round: the 4× throttle's cgroup was
not writable as the runner's user, and the server's controller was not the harness's default; nothing from it is kept. Fixed in
`eec2a3ceb` and the commit after it, before any round was counted. Run 51140876261 (18:58 UTC) failed again: the fill and ask harness's page passed `onPreview`,
which the release's client refuses (every visit `unknown option "onPreview"`, 0 frames), and `g512` alone found no
Python environment; cancelled, nothing kept. **Counted:** the rows of the first run in which every job completes; any
earlier run's rows are misses, reported, not pooled.

None yet. The rows will land under `lab/decode-bench/emsdk/raw/repin/`.
