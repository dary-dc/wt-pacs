# AV1-LOSSLESS-TO-LAB: each lossless AV1 path and who uses it

Read 2026-12-22 at `claude/av1-lossless-to-lab` = `claude/release-v0` `524e57ed0` + `claude/av1-unused-out` `db1f0cf5e`
(merged). *Read from the code*, nothing run for this list.

## What the lossy AV1 view is (both ingests)

`ingest/coded-frames/ingest.py` `lossy_header`/`lossy` and `ingest/from-parser/src/optimal.rs` `form`: grey only
(`--monochrome`, 4:0:0), one plane; bits ≤ 10 after the offset at depth 8 or 10, or unsigned D > 10 as its 10-bit
depth cut; `split` 0; flags 0 or signed; one unit a frame, groups of G. So the view uses **no** split, **no** colour
transform, **no** three-plane picture and **no** 12-bit stream. The brief's "any path it shares (the split high and low
payload, the colour transforms, the 12-bit decode)": *read here*, it shares none of the three; each goes with the route.

## Paths and their users

| path | where | used by |
| --- | --- | --- |
| lossless planning: `plan`, `optimized_split`, `encoder_args`, `encode`, `av1`, `merge`, `write_y4m`'s 4:4:4 branch, `wide`/`digests`/`metadata` for codec av1 | `ingest/coded-frames/ingest.py` | `from_dicom.py --codec av1`, `lab/av1/tools/ingest_coded.py` (no `--lossy`), `make_golden.py`, `merge_test.py`, `end_to_end_test.py` (fingerprint, colour) |
| `--codec av1`, `--preset`, the `PRESET` table, `AUTO` | `ingest/from-dicom/from_dicom.py` | lossless only (`auto` is HTJ2K; `preset` is lossless's) |
| `--representation`, `--split`, `--grey8`, `--preset` | `lab/av1/tools/ingest_coded.py` | lossless only (`--lossy` refuses `--split`) |
| 4:2:0 grey with neutral chroma (`neutral()`) | `ingest/coded-frames/decode.cpp` | `--grey8 420` only; and the native client reads such a unit as grey (review m2) |
| 4:4:4 three-plane decode | `decode.cpp`, `client/native/src/decode.rs`, `client/decode/av1-dav1d.js`, `av1-frame.js` | colour lossless only (lossy is grey) |
| split payload: `units()` two-unit frame, `merge`, `lowChecked`, `place`'s shift pass, WebCodecs' `low` stream | `client/decode/av1-payload.js`, `av1-frame.js`, `av1.js`, `av1-webcodecs.js`, native `decode.rs` | lossless grey over 10 bits only |
| RCT (`unrct`, `FLAG_RCT`), plain RGB | `av1-frame.js`, `av1-payload.js`, native `decode.rs` | colour lossless only |
| 12-bit decode: depth 12 in the header, "over 10 bits to dav1d alone" | `av1-payload.js`, `av1.js`, native `decode.rs` | lossless top streams of 11–12 bits only |
| WebCodecs probes `c8`, `c10` | `av1-probe.js` | colour lossless only; `g8`, `g10` serve the view |
| golden payloads `plain/`, `optimized/` (colour, split, 12-bit ones), `matrix/` (270 files, every split) | `client/contract/av1/payloads/` | `av1.test.mjs`, `decoder.test.mjs`, `dispatch-rig.ts`, native `decode.rs` tests |

**Stays, named:** the payload's header and its grey 8/10-bit, signed and offset paths (the view's); the dav1d WASM build
as it is (it still decodes 12-bit and 4:4:4: rebuilding it is not this row's); `decode.cpp`'s 4:4:4 decode (the lab's
lossless colour check reads through it; the native client refuses three planes itself).

**Lab:** `lab/av1/tools/lossless.py` (the planning and encode above) behind `lab/av1/tools/ingest_coded.py`; the lab
decodes a lossless payload through `decode.cpp` and its own merge, every frame checked against its source.
