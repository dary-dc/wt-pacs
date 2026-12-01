state: done
started: 2026-12-01 18:52 UTC
heartbeat: 2026-12-01 19:15 UTC
by: ofFmDRDu
outputs: `claude/release-texture` `409f8bbd1`, draft PR 456 into `claude/eval-release`
## Resume
Done. Test `d5430711a`, fix and mutants `229b9f7d7`, docs `e54ea2784`, line doc `409f8bbd1`; timed (`RELEASE-TEXTURE/paint-bench-*`);
gate green (`RELEASE-TEXTURE/gate.txt`); draft PR 456. Next: RELEASE-FIXES-REVIEW reviews PR 456.
## Result
* The painter (`client/paint/paint-worker.js`, both views) reads the smaller of `MAX_TEXTURE_SIZE` and
  `MAX_VIEWPORT_DIMS` at start; a frame wider or taller is refused by name, the canvas cleared, the reason on the
  viewer's status line through the controller's existing `failed` event.
* Test first, failing on `709c30963` (measured): an 8193 x 1 frame on SwiftShader (limit 8192) painted black, no error.
* Mutants (measured): no limit, height unbounded, `>=` at the limit, no clear: each caught; the viewport's bound
  dropped survives, since SwiftShader's two limits are equal (8192).
* Timed interleaved against the parent, 32 rounds (measured): fix/parent 0.987 (512 new), 1.000 (4096x3072 window
  change); 4096x3072 new frame bimodal alike in both arms; a tie.
* Gate: OK in 845 s, six named skips, none on the painter.
* Fixtures and limits: synthetic 8-bit frames; headless Chromium on SwiftShader, one 4-vCPU container; no GPU,
  phone or Firefox run.
* For the owner: a frame larger than the GPU can hold used to show as a silent black square; now it is cleared and
  the status says why, with the limit. Nothing in our fixtures reaches a 4096 limit. No owner decision.
