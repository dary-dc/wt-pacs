state: done
started: 2026-12-03 11:06 UTC
heartbeat: 2026-12-03 11:55 UTC
by: EVKakv8N
outputs: claude/phone-build-m5 52853819c (3 commits on claude/eval-release c5b811b9b); draft PR not opened (refused to this session), body docs/queue/PHONE-BUILD-M5/pr-body.md; review row PHONE-BUILD-M5-REVIEW appended
## Resume
Done. The PR waits to be opened from claude/phone-build-m5 into claude/eval-release with pr-body.md; then PHONE-BUILD-M5-REVIEW.
## Result
1. Cause of the old stop (derived from the code): ingest.decode gives dav1d 1 << 20 samples; 2048 squared is 4 Mi, and -2 is
   decode.cpp's "out holds fewer than its samples". make_hw_units.py now sizes the buffer to the frame.
2. Built: make_hw_units.py BUILD SET_DIR OUT writes SET-forms.sbnd, dbts_b1's frame 25 of 50 (2560 x 3328) as g10f, g8f
   (top 8 bits) and g10, lossless, each checked by native dav1d, plus its luma at 10 and 8 bits; the kit's button
   "M5 hardware forms" (run hw-forms) runs D0's probe on it; WebGL2 reads back 64 rows at a time (one read: 136 MB).
3. Measured here (4-core container, headless Chrome for Testing 158, SwiftShader, software only): bundle 31 MB in 140 s;
   the probe's test all PASS (paint SKIP) on hw-units.json (205 s) and on the bundle (409 s); software decode of each
   form exact; prefer-hardware unsupported (no device). Mutants: luma ignored turns 2 claims; strips equal one read in
   24/24 cells; a broken strip is seen by that comparison only (10/18 cells), no standing claim kills it.
4. Gate: green up to the decoders' rebuild (Docker Hub 429 on the pinned image; the PR touches no decoder); the three
   absence checks after it OK. Not built: M5's HEVC, VP9 and H.264 units and dbts_c1's.
5. Fixtures and limits: one slice of one DBT volume (dbts_b1, EA1141, CC BY 4.0); lossless units only, not the view's
   lossy stream; no phone has run it, so the cell's question (hardware decode at this size, bits reaching the painter)
   is unmeasured.
For the owner: the phone kit can now ask the phone's hardware AV1 decoder for a real DBT slice at full size in the
4:2:0 form hardware takes, and see how many bits reach the painter. Before, the build stopped at 2048 x 2048 because a
buffer was sized for a million samples, not because the encoder failed. Nothing in the product changes; only a phone
can give the answer, in the next round, by one press.
