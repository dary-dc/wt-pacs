# Should the decoders be built by emscripten 6.0.11 instead of 3.1.74?

Protocol written 2026-12-22 by the session that builds the candidate, pushed before the first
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

*Misses.* Run 51138057982 (2026-12-22 18:40 UTC) stopped before a counted round: the 4× throttle's cgroup was
not writable as the runner's user, and the server's controller was not the harness's default; nothing from it is kept. Fixed in
`eec2a3ceb` and the commit after it, before any round was counted. Run 51140787368 (18:49 UTC, at `eec2a3ceb`) was
cancelled within a minute, before any round; nothing kept. Run 51140876261 (18:58 UTC) failed again: the fill and ask harness's page passed `onPreview`,
which the release's client refuses (every visit `unknown option "onPreview"`, 0 frames), and `g512` alone found no
Python environment; cancelled, nothing kept. **Counted:** the rows of the first run in which every job completes; any
earlier run's rows are misses, reported, not pooled.

### Run 51143006908, 2026-12-22 18:59–19:57 UTC (measured)

At `314de397d`; the arms' sha256 in each job's `arms-*.sha256`; rows in
[`lab/decode-bench/emsdk/raw/repin/`](../../../lab/decode-bench/emsdk/raw/repin/); read by
`node lab/decode-bench/emsdk/summary.mjs <rows> --ref del --arms delA,em6 --bar 0.97 [--key decodedMs] --aa delA`.
*Fixtures and limits:* GitHub `ubuntu-24.04` runners, 4 vCPU, one per job; Chromium 141.0.7390.37 headless; the relay
of `total-time/run.mjs` on its own core; 10 rounds. Runner times, as ratios inside a job only, not a phone's or a
reader's wait. The 4 cores hold the page, one decoder and the relay; nothing past 4× throttle is claimed.

*Exactness.* Every frame delivered was exact: 12 060 timed frames, and 24 623 through the relay (cold asks and fills). `--mutate sample` failed 201 of 201. *Misses:* 9 of 1 440 visits ended with no
frame because the throttle's cgroup could not be removed (`EBUSY`, all at 4×, spread over the three arms); the relay
voided 1 of 720 cold asks and 78 of 120 `g512` fills (synthetic, deciding nothing), none elsewhere. Every `g512` fill cell
is over 20 % `VOID` (13–26 of 30 visits), the bar at which a cell is dropped and said
([`../README.md`](../README.md) §An ask behind the decoders), with both readings reported
([`../../av1/queue.md`](../../av1/queue.md) §Protocol).

**A frame** (em6 ÷ del, median of rounds, rounds ≤ ×0.97; A/A: delA's median):

| set | 1× | 4× |
| --- | --- | --- |
| `g512` (synthetic) | ×0.998, 2/10 (A/A ×0.997) | ×0.974, 4/10 (×0.986) |
| tomosynthesis 614×1359 | ×0.975, 4/10 (×0.994) | ×1.012, 3/10 (×1.030) |
| tomosynthesis 931×2124 | ×0.982, 2/10 (×0.995), resolved | ×1.006, 2/10 (×1.040) |
| projections 1914×2572 | ×1.008, 0/10 (×1.030) | ×0.971, 5/10 (×0.991) |
| synthesized 2D | ×0.977, 3/10 (×0.997), resolved | ×0.948, 6/10 (×0.970) |
| full-field (`ffdm_a`) | ×0.940, 7/10 (×0.993), resolved | ×1.003, 2/10 (×1.021) |

**A cold ask** (`decodedMs`): ×0.963–1.053 over the 24 cells, at most 5 of 10 rounds ≤ ×0.97; within A/A in 23, and the
one resolved (931×2124, 50 Mbit, 1×) reads ×0.992. *Corrected 2026-12-22:* that cell resolves on the slow side: em6's
×0.992 lies above delA's trimmed band, ×0.944–0.991, which excludes 1.00 — an identical build reads under ×0.992 of
`del` in 9 of 10 rounds there, so the cell shows this runner's bias between arms, not a toolchain gain or loss. **A
fill:** ×0.987–1.007 on every sound cell, within A/A in every one; `g512`'s fill cells are mostly void, and dropped by
the 20 % `VOID` bar above. Both readings, for the record: strict, `g512` 50 Mbit 4× reads em6 ×1.020 on 6 pairs;
round-paired, ×1.001 on 10. Strict alone would put that cell over the rule's ×1.01; the bar is why it does not count.

**Verdict by P-EMSDK's rule: not adopted; the pin stays at 3.1.74.** No frame or cold-ask cell is ≤ ×0.97 in 8 of 10
rounds (the best, full-field at 1×, 7 of 10), so the rule fails on every set, as predicted. No fill is over ×1.01, and no
cell is worse beyond the A/A arm. Three 1× frame cells are faster beyond it, each median under delA's trimmed band:
931×2124 ×0.982 (band ×0.987–1.011), synthesized 2D ×0.977 (×0.978–1.019), full-field ×0.940 (×0.948–1.045). *Refuted:* the projections' gain (predicted ×0.85–0.93) is not seen here, ×1.008 at 1×
and ×0.971 at 4×, within A/A; this run differs from EMSDKNET in OpenJPH (0.33.0, not 0.31.0), the host (a runner, not the
lab's 4-core VM) and the server's controller, and does not say which of them moved it. *Scope:* one runner a job, ten
rounds, Chromium 141; Firefox and phones not measured.

**For the owner.** EMSDKNET's call stands, now with a second host's cells: ~~on this runner the newer toolchain is neither
faster nor slower beyond its spread on any set.~~ *Corrected 2026-12-22:* that contradicted the frame table. On this
runner the newer toolchain is faster beyond the A/A arm on three 1× frame cells, by 2–6 % (931×2124, synthesized 2D,
full-field), short of the rule's 8 of 10 rounds; it is slower beyond it nowhere that em6 ÷ del exceeds 1. What it would still give is smaller decoders (measured on the built
files, gzip -9): 6.0.11's five files are 6.4 KB smaller compressed than 3.1.74's (dav1d glue −0.7 KB, dav1d −3.6 KB,
OpenJPH glue −0.4 KB, OpenJPH −1.7 KB, the hasher −0.05 KB). Adopting it for that alone is a choice the rule does not make.
