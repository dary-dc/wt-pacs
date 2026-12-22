state: started
started: 2026-12-22 16:31 UTC
heartbeat: 2026-12-22 16:31 UTC
by: EskavAsX
outputs: (none yet)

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

2026-12-22 16:31 UTC: claimed. Next: the brief.

## Result
