# DECODER-REPIN-REVIEW: findings

Blind review (the reviewer wrote none of the work; DECODER-REPIN's status file is `by: 1WhujNCY`) of `claude/decoder-repin`
at `0f9e7e204` (draft PR 657, base `claude/release-v0`), against DECODER-REPIN's brief (with its B2 correction) and §Reviews
of `docs/queue-measure-2026-12-22.md`. 2026-12-22.

## Verdict

The verdict stands: **not adopted by P-EMSDK's rule, the pin stays at 3.1.74**; every number on the page recomputes from
the committed rows. One blocker in the owner's paragraph (M1), which misstates the page's own table; fix row
DECODER-REPIN-FIX and its review appended. Not merged (the brief): the branch carries the 6.0.11 build, which is not the pin.

## What was rerun (this session)

Fixtures: the committed rows of run 51143006908 (GitHub `ubuntu-24.04`, 4 vCPU, Chromium 141, 10 rounds, arms
`del`/`delA`/`em6`), read with the branch's `lab/decode-bench/emsdk/summary.mjs`; the built files at both commits; the
glue test in Node in this container. Nothing was timed here.

* **Page before the run (checked).** The protocol landed at `366e1eb0e` (18:33 UTC); the later page edits before the run
  (`fa92dd013`, `314de397d`) changed the controller line and "which run counts"; the counted run 51143006908 started
  18:59:51 UTC on `314de397d`. `ade82e4fa` only replaced "None yet" with the results; no protocol line changed after.
* **The rule is quoted right.** `docs/decode/README.md:3055-3056`: "adopt when ≤ ×0.97 on every set at 1× and 4× in ≥ 8
  of 10 rounds and no fill over ×1.01".
* **Rows recomputed (derived, from the rows).** The frame table (12 cells: medians, rounds ≤ ×0.97, delA's median,
  "resolved") matches to the third decimal. Cold ask over 24 cells: ×0.963–1.053, at most 5 of 10 ≤ ×0.97, one resolved
  (931×2124, 50 Mbit, 1×, ×0.992): matches. Fill on the five sets other than `g512`: ×0.987–1.007, all within A/A: matches.
  Exactness: 12 060/12 060 frames, 24 623/24 623 through the relay; `--mutate sample` 0/201 exact; 9 of 1 440 visits
  with no frame, all `EBUSY` at 4×; 79 `VOID` (1 ask, 78 `g512` fills): all match.
* **Arms are the bytes named.** In all nine jobs' `arms-*.sha256`, `del` and `delA` equal `claude/release-v0`'s manifest
  for `openjph.{js,wasm}`, `em6` equals the branch's. The build job reproduces the committed bytes (the bench jobs run
  only when it does; run 51143006908's build succeeded). No arm below its best: one recipe, `-O3`, only the toolchain
  and the API list differ.
* **The new test, mutated.** `node client/decode/wasm-glue.test.mjs`: ok. Mutant A (the client stops passing
  `wasmBinary`): both glues read their `.wasm` twice, 2 failed. Mutant B (each glue as a build without `wasmBinary` in
  `INCOMING_MODULE_JS_API`: `if(Module["wasmBinary"])wasmBinary=Module["wasmBinary"];` removed, the manifest updated so
  only the new check can catch it): 2 failed. Both killed.
* **Sizes (measured, gzip -9 of the built files).** −680, −3 591, −382, −1 733, −50 bytes: −6 436 B, the page's 6.4 KB.
* **Scope.** pins, `inside.sh`, the glue test, built files and notices, the workflow, the bench script and its rows,
  `summary.mjs --aa`, the evidence page, the codecs row and line doc, and `total-time/page.js` (the release's
  `configOf` throws `unknown option "onPreview"`, `client/transport/consumer.js:236`). Nothing outside the brief.
  The workflow keeps §CI machines: push to its branch only, `contents: read`, no secret, actions pinned by commit.
* **Not run: `scripts/gate.sh`.** `--quick` stops at its prerequisites, `client/transport/wasm/pkg` missing (no
  wasm-pack here; not installed, procedure step 6); log `gate.log` beside this file. Run instead: `comment_budget.sh` ok;
  `check_links.py` the same 3 unresolved links as `claude/release-v0`, none new.

## Findings

**M1 (blocker, the page's owner paragraph and the status Result).** "On this runner the newer toolchain is neither faster
nor slower beyond its spread on any set" contradicts the page's own frame table: three 1× frame cells are resolved
*faster*, each median below delA's trimmed band: 931×2124 ×0.982 (band 0.987–1.011), synthesized 2D ×0.977
(0.978–1.019), full-field ×0.940 (0.948–1.045). Correct in place (first wording kept, struck or quoted): the newer
toolchain is faster beyond A/A on three 1× frame cells by 2–6 %, short of the rule's 8 of 10 rounds; slower beyond
it nowhere that `em6 ÷ del` exceeds 1. The verdict does not change.

**m1 (the cold-ask "resolved" cell).** 931×2124, 50 Mbit, 1× resolves *above* delA's trimmed band (0.944–0.991; em6
×0.992): by the page's own definition em6 sits on the slow side of the A/A arm there, while em6 ÷ del < 1. The band
excludes 1.00, so in that cell an identical build reads under ×0.992 of `del` in 9 of 10 rounds: the cell resolves the
runner's bias, not the toolchain. The page says "the one resolved … reads ×0.992" without its direction; say both.

**n1.** A stray line ends the page: " The rows will land under `lab/decode-bench/emsdk/raw/repin/`." (left from before
the run). Remove.

**n2.** `g512`'s fills are dropped as "mostly void" without the rule that drops them (`docs/av1/queue.md` §Protocol, a
cell over 20 % `VOID`: every `g512` fill cell is). Name it; strict, `g512` 50 Mbit 4× reads em6 ×1.020 on 6 pairs,
round-paired ×1.001, which is why the rule matters to "no fill over ×1.01".

**n3.** Run 51140787368 (`eec2a3ceb`, cancelled within a minute, no round) is not among the reported misses; one clause.

**n4.** `total-time/page.js` keeps `previews` and `previewPixels` declared and reported, now never filled. Lab harness;
leave or drop, but not as a second fix row.

**n5.** The new page's opening names a queue row ("queue row DECODER-REPIN"), which `CLAUDE.md` §Docs keeps out of
`docs/`; say "the session that builds the candidate" alone.

## Owner (plain prose)

The newer compiler was measured fairly and lost by the rule's own terms: it is never slower, it is a few percent faster on
three of the twelve single-frame cells, and it would make the decoders about 6 KB smaller to download — but the rule asks
for a 3 % gain in 8 of 10 rounds on every image set, and no set reaches it. The page's summary for you understates the
gain (M1); the fix row corrects that sentence. Whether to adopt it for size alone stays your call.
