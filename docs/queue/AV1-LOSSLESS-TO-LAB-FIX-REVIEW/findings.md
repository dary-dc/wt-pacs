# AV1-LOSSLESS-TO-LAB-FIX-REVIEW: findings (2026-12-23)

Blind review of `claude/av1-lossless-to-lab-fix` `c03b02bc6` (PR 691) against its base `bb2922223` and the brief
(`docs/queue-measure-2026-12-22.md` §AV1-LOSSLESS-TO-LAB-FIX). The reviewer wrote none of the work.

## What changed (`git diff --stat bb2922223 c03b02bc6`)

Seven files, +32 −9: `client/contract/av1/payloads/lossy/s10.{av1,sha256,xxh3}` (new), `client/native/src/decode.rs`
(the test only: `av1/payloads/lossy` added to the directories read, the count `(7, 11)` → `(8, 11)`, its doc comment),
`lab/av1/tools/make_golden.py` (`--signed-lossy`), `docs/FIXTURES.md`, `docs/lines/codecs.md`. No product line changed.
The one-off workflow added at `2192552cd` is removed at `c03b02bc6`; `d9505cb54..c03b02bc6` is that removal only.

## The fixture's form (measured, parsed here from the committed bytes)

* Payload header: version 1, bits 10, depth 10, split 0, flags 1 (signed, no `rct`), offset 300, count 1.
* AV1 sequence header: profile 0, reduced still picture, `high_bitdepth` 1 (10-bit), `mono_chrome` 1 (4:0:0), 64×48.
* Frame header: `base_q_idx` 32, not 0: a lossy frame, not a lossless one re-added (the brief's ruled-out case).
* Regenerated with `make_golden.py ingest/.build --signed-lossy` at the pinned coders: the three files byte-identical.

That is the lossy view's form the brief asks for: grey, 10 bits, offset ≠ 0, no split.

## Mutants (measured, this container; dav1d 1.5.4 and OpenJPH 0.31.0 built by `ingest/tools.sh`)

`cargo test -p native-client --features decode -- decode::`:

| `decode.rs:76` | at `bb2922223` | at `c03b02bc6` |
|---|---|---|
| unchanged | — | 4 passed |
| `wrapping_sub(0)` (the review's mutant) | **survives** (4 passed) | **killed**: `every_committed_frame_decodes_to_its_digest` fails on `lossy/s10.av1` |
| `wrapping_sub(p.offset - 1)` | not run | killed (two tests) |
| `wrapping_add(p.offset)` | not run | killed |

Browser: `client/decode/av1-frame.js:44` `heap[s] - offset` → `heap[s] - 0`: `av1.test.mjs` 17 FAIL (122 ok unmutated).

## CI

Run 51203989095 (the branch's one-off workflow, push-triggered on the branch only, `permissions` set, actions pinned) at
`d9505cb54`: success, including the gate step, "No skip but those the runner cannot open" and "The native offset mutant
must fail its test". Its tree differs from the tip only by that workflow file.

## Findings

No blocker. No minor that needs a row.

* n1 (nit, no row): to fit `docs/lines/codecs.md` within its 12 288 bytes, the fix shortened two neighbouring entries
  (PR 643's "into `claude/release-v0`", PR 675's wording); facts unchanged.
* n2 (note): the browser's `av1.test.mjs` does not read `lossy/s10`; its own offset mutant is killed by its existing
  cases, so nothing is owed.

Simpler form looked for: adding a directory to the existing digest test is the smallest test there is; none simpler.

Container note: to run the native decode here the reviewer installed `meson` (pip) and the ingest's Python requirements
to build `ingest/tools.sh`'s coders; nothing in the repository or the gate was changed.

**ready to merge: `claude/av1-lossless-to-lab-fix`, `c03b02bc6`** (after PR 675's branch, which it builds on).
