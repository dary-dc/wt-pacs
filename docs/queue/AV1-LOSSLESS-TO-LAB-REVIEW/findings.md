# AV1-LOSSLESS-TO-LAB-REVIEW: findings

Blind review, 2026-12-22, of PR 675, `claude/av1-lossless-to-lab` `bb2922223`; the row's own work is `d8dffb3f0..bb2922223`
(`d8dffb3f0` = `claude/release-v0` `524e57ed0` with `claude/av1-unused-out` merged), 417 files, +796 −1408.
Run in this session's cloud container: Linux x86-64, node 22, the ingest's coders built by `ingest/tools.sh` at their pins
(aomenc 3.15.1, dav1d 1.5.4, OpenJPH 0.31.0), the base's `libdecode.so` built from the base's `decode.cpp` over the same pins.
Nothing here is timed: every claim is about bytes and behaviour.

## Every lossy AV1 series decodes to the same bytes (measured)

Tool and raw rows: `same-bytes/` here (`same.py`, `js_decode.mjs`, `native_test.rs`, an uncommitted test in each tree's
`decode.rs`); rows in `same-bytes/rows.jsonl`, pushed at `c79fa32e6`. Base and tip interleaved in a seeded order (20261222) per set.

* **Ingest**: 7 synthetic grey sets, 16 frames of 64×48 (unsigned 5, 8, 10, 12, 16 bits; signed 8 and 10), each at
  Q 8 G 1, Q 8 G 8 and Q 24 G 4, written by each tree's `lab/av1/tools/ingest_coded.py --lossy` (the product's
  `ingest.lossy`): **21 of 21 series byte-identical**, payloads and `metadata.json` (12- and 16-bit ones as their depth cut).
* **Decode**: those 42 series, the committed `payloads/depth-cut` (8 frames, G 4) of each tree, `plain`/`optimized`
  `g8`, `g9`, `g10` of each tree, and the tip's `g8x20` units (G 8) in a payload header, through each tree's browser client
  (`client/decode/av1.js`, dav1d WASM in node; WebCodecs not reached) and native client (`Decoder`): **718 of 720 frames
  identical in each client**, frame bytes, `info` and `range`. The two others are `optimized/g10`, a split-2 lossless payload
  that the base decoded and the tip refuses by name, as briefed.
* **The harness sees a change**: with the tip's `av1-frame.js` offset off by one on signed series, 194 JS frames differ
  (`same-bytes/rows-harness-mutant.jsonl`).
* **Limits**: synthetic smooth sets at one size, not the demo's studies; WebCodecs not run here (CI's headless Chromium
  steps cover its depth-cut route); the native client decodes each unit alone, so a frame inside a group fails the same
  way on both trees (393 of 718 native rows are the same error on both): that is the native client's, before and after.

## The claims rerun

* The tip's `cargo test -p native-client --features decode -- decode:: view::` (12 pass), `client/decode/av1.test.mjs`
  (122 ok), `lossless_refused_test.py`, `lab/av1/tools/merge_test.py` (142/142): pass in this container.
* The lab still codes lossless AV1: base and tip `ingest_coded.py --codec av1` (plain and optimized, u8, u10, u12, s10)
  write byte-identical payloads, each frame checked back through `decode.cpp` by the ingest; u16 refused alike on both.
* CI: run 51180387255 at `7c3ffca03` (GATE OK, only the allowed skip); `7c3ffca03..bb2922223` removes that workflow and
  edits one line of `docs/lines/codecs.md`, nothing else. This container's `scripts/gate.sh --quick --brief` stops at its prerequisites (no
  `client/transport/wasm/pkg`, which needs wasm-pack: not installed here, by the procedure's step 6): `gate.log` here; CI's run is the gate's evidence.
* Absence: no `unrct`, `lowChecked`, `optimized_split`, `encoder_args`, `neutral(`, `--grey8`, `preset_for` or `layouts(`
  left in `client/`, `ingest/` or `server/`; `FLAG_RCT` stays in `av1-payload.js` only to refuse it by name.

## Mutants redone

The row's five, here: decode.cpp reading 4:2:0 as grey, the native split refusal, the native lossless-series refusal, the
ingest's lossless refusal, dav1d.js taking any layout (node's `av1.test.mjs` here, the browser rig on CI): **all killed**.
Mine: WebCodecs' `mono` check, `pair.js`'s lossless-series refusal, `av1-frame.js`'s three-plane refusal, the native
three-plane refusal: killed. **The native offset (`wrapping_sub(p.offset)` → 0): survives** (m1).

## Findings

**No blocker.**

* **m1 — the native client's offset is no longer tested.** At the base the same mutant fails
  `every_committed_frame_decodes_to_its_digest` (the signed split payloads `s11`, `s13`); this row removed those as lossless
  and added no signed payload of the view's own form, so the native client's sample − offset, which the lossy view's
  signed series take, is untested (the browser client's still is: 17 of 122 fail under the same mutant). Behaviour is
  unchanged (the same-bytes run above, s8 and s10). Fix row appended: **AV1-LOSSLESS-TO-LAB-FIX** and its review.
* **n1** — `docs/queue/COMPLEXITY-SUMMARY/page.md` §4 still reads "The rest waits on one run"; the owner's correction sits
  in the run's list only. A one-line correction in place at §4 (the coordinator's, not a row).

## Verdict

ready to merge: `claude/av1-lossless-to-lab`, `bb2922223` (PR 675, into `claude/release-v0`). m1 lands after it or
before, on its own branch.
