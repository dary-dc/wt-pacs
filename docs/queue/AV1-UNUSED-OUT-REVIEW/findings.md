# AV1-UNUSED-OUT-REVIEW: findings

Blind review (§Reviews) of `claude/av1-unused-out` at `db1f0cf5e` (draft PR 643), against its merge base `55da266aa` on
`claude/release-v0`. 2026-12-22. The reviewer wrote none of the work.

## Verdict

**No blocker. Ready to merge: `claude/av1-unused-out`, `db1f0cf5e`.** It merges cleanly into `claude/release-v0` at
`524e57ed0` (`git merge-tree`; the 7 commits since the base touch none of its files). Not merged by this row.

## Checked (measured here unless said)

* **Scope.** 81 files, +90 −187: the client's AV1 decode (`av1-dav1d.js`, `av1-frame.js`, `av1-payload.js`, `av1-probe.js`,
  `av1-webcodecs.js`), their tests, the dispatch rig, the native digest test's count (109 → 108), `make_golden.py`, the
  scalable fixture script, 64 fixture files and docs corrected in place. Only the two pieces of COMPLEXITY-SUMMARY item 4.
  The product's ingest writes neither: `ingest.py` defaults `grey8="400"`, the lossy path passes `--monochrome`, and no
  product ingest sets spatial layers (grepped). The one-off workflow is gone at the tip (`29c728e8a..db1f0cf5e`: the
  workflow's removal and `docs/lines/codecs.md`, nothing else). No queue name added to `docs/`. Comment budget ok.
* **Claims rerun.** `node client/decode/av1.test.mjs`: "706 ok", the golden payloads through the committed WASM (not
  skipped). `decoder.test.mjs` passes. `git grep` outside `docs/`: `g8f`, `grey420` and `neutral(` are gone from
  `client/`; `l2g8x20` and `notop` gone everywhere; the hits left are in `lab/` and `ingest/` (m2, m3).
* **CI.** Run 51114471114 (av1-unused-out-gate at `29c728e8a`, read from its job log): `GATE OK in 1169 s`, the only
  SKIPPED line the one gate.yml allows, and the rig's mutant (layer refusal dropped) fails `scalable: frame 1 fails`. The
  one-off was gate.yml's `gate` job; its `deploy` job did not run (behaviour on a runner, nothing timed).
* **Mutants redone** (node, each restored after): the layer refusal dropped → 1 FAIL ("a unit with spatial layers is
  refused by name"); the `mono_chrome` refusal dropped → 1 FAIL; the RGB refusal dropped → 1 FAIL. One survives: m1.
* **Simpler form.** None simpler found: dav1d's grey is `layout === 0`, WebCodecs' two refusals are one line each.
* Not run here: `scripts/gate.sh` (no `wasm-pack` in this container; a worker installs nothing).

## Minor (none blocks)

* **m1. dav1d's refusal of a 4:2:0 stream is untested.** Mutant `const grey = layout <= 1;` in `av1-dav1d.js` (a 4:2:0
  stream shown as grey, its chroma dropped): 0 FAIL in `av1.test.mjs` and `decoder.test.mjs`. The same mutant on the base
  (`neutral` dropped) also passes, so the gap predates the change; but `payload-format.md` now states this refusal
  (`layout 1 … neither grey nor 4:4:4`). A test: the base's `g8f` probe unit (`55da266aa:client/decode/av1-probe.js`)
  through the built dav1d, refused by name.
* **m2. The native client still reads 4:2:0 grey, now untested.** `client/native` decodes through
  `ingest/coded-frames/decode.cpp`, whose `neutral()` path stays (the ingest's `--grey8 420` verifies through it); the
  native digest test's `grey420` payload was its only coverage. So `payload-format.md`'s "a series written with it no
  longer decodes in the client" holds for the browser client, not the native one.
* **m3. A lab tool now fails on start.** `lab/av1/decode/grey-path/products.mjs` patches `av1-frame.js`'s
  `if (heap[s] !== mid) return false;` and throws when it is not found. A finished protocol's tool (pre-registered at
  `e0474332`); `lab/av1/delivery/grey-420` and `lab/devices/make_hw_units.py` still name `g8f`/`420` for their own runs.

**Action (same day):** all three sit inside AV1-LOSSLESS-TO-LAB's scope (the ingest's lossless options, `--grey8 420`
among them, and the decoder paths only they need, into `lab/`): appended to its brief as inputs. Nothing a reader, the
server or the network pays for today: no product series is 4:2:0 grey.

Fixtures and limits: the committed 16×16 probes, 64×48 golden payloads and the `l2g1` scalable set; node 22 here; headless
Chromium on a GitHub runner for the rig (read, not rerun). Nothing timed.
