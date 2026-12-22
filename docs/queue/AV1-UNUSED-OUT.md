state: started
started: 2026-12-22 16:31 UTC
heartbeat: 2026-12-22 17:09 UTC
by: EskavAsX
outputs: claude/av1-unused-out 29c728e8a

## Plan

Decided by the brief: COMPLEXITY-SUMMARY item 4's two pieces go now, nothing else of the lossless AV1 route; no product behaviour changes.
1. **4:2:0 grey** (client only): `neutral` (`av1-frame.js`), its two callers (`av1-dav1d.js`: grey is layout 0; `av1-webcodecs.js`: a
   one-plane frame of a non-`mono_chrome` stream refused by name), Firefox's RGB read of a subsampled stream (`grey`, reached only by
   4:2:0 grey: the engine table, Firefox refuses 4:0:0), the `g8f` probe and layout, the `grey420` golden payload and their tests.
   The ingest's `grey8="420"` stays: a lab argument the lab's tools call, never passed by `from_dicom.py` (shown by grep).
2. **Spatial-layer walk**: the JS loop goes; a unit with spatial layers is refused by name (`av1_top_layer`, kept), so dav1d's base
   layer is never shown as the frame. The rig's three scalable checks become one refusal check; WebCodecs' scalable check stays only
   if it does not rest on the walk. C: `av1_next`, `av1_layer` go only if the WASM can be rebuilt to its pins (no docker daemon here:
   CI's gate rebuilds and diffs under CI=true); otherwise left, named as owed.
3. Checked by: lines removed per piece; the tests that covered each; `git grep` absence; mutate the new refusals (drop each,
   watch its test fail); `scripts/gate.sh --brief` here (docker rebuild skipped by name) and CI's gate green on the PR.

## Resume

2026-12-22 17:09 UTC: 18:30 UTC: waiting on run 51114471114 (av1-unused-out-gate at 29c728e8a). Next: read it, remove the workflow, PR (body drafted), line doc, done.
2026-12-22 16:49 UTC: 18:05 UTC: runner gate run 1 failed one rig check (g8x20 unit 2 is a delta); fixed at 29c728e8a with a mutant step. Next: read the new run of av1-unused-out-gate (gh api actions/runs?branch=claude/av1-unused-out), then remove the workflow, PR.
2026-12-22 16:38 UTC: 17:25 UTC: gate here cannot run (no wasm-pack; installs not allowed); one-off workflow av1-unused-out-gate.yml pushed at 661ad03a4 runs gate.yml's job on this branch. Next: read its run (gh api actions/runs?branch=claude/av1-unused-out), remove the workflow, PR.
2026-12-22 16:36 UTC: 17:10 UTC: rig + docs at 621544e66. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/AV1-UNUSED-OUT/gate.log; then C av1_next/av1_layer (rebuild) decision; PR.
2026-12-22 16:35 UTC: 16:58 UTC: decode JS + node tests done at 8860d980f on claude/av1-unused-out (3 mutants caught). Next: dispatch-rig scalable checks to one refusal, drop l2g8x20/notop fixtures, C av1_next/av1_layer (needs rebuild), docs, gate, PR.
2026-12-22 16:31 UTC: claimed. Next: the brief.

## Result
