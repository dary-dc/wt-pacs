# US-ELEMENT-BUILD

state: started
started: 2026-12-08 21:46 UTC
heartbeat: 2026-12-08 21:56 UTC
by: uPWJZ6gp
outputs: claude/us-element-play (in progress)

## Resume
Claimed 21:55. Done: step 2 (0410f3867, lossy_test green with the new claims, a mutant killed), step 1 (c2471ea5d, nine mutants), step 3 and the first half of 4 (735d010ae, f3a6dc889: the element plays headless end to end on uscine_crc1-e8, first picture, loop, steps; the incumbent unchanged on the same series; no exact claim, no canvas cover yet). Setup for a resume: ingest/tools.sh; cargo build --release -p series-server -p pack-series; lab/element/paths/series.sh OUT; scripts/demo-pair.sh OUT uscine_crc1-e8; page ?play=element. Next: the harness (lab/element/paths/) and its dry run, then the canvas half (E1-E7), then the harness. Plan, each step pushed to claude/us-element-play (from 56d5d12ec, on release-v0 4c07d34da):
1. client/decode/fmp4.js: lab/element/fmp4/fmp4.js moved in, a full-range colr box; tests mutated.
2. ingest: the series' sequence header in the view's metadata (one field); its test.
3. view worker: the element module (undecoded want, whole groups in decode order, MediaSource in the worker, handle to the page).
4. page: ?play=element, the switch decided from metadata (dial skipped), the video under the canvas, E1-E7, the painter's VideoFrame input.
5. the protocol C harness (claude/us-element section 7.4) and its cloud dry run on both arms; the gate.
Carries D1-D4 (US-ELEMENT-DESIGN-REVIEW) and M1-M3 (US-PATHS-PROTOCOL-REVIEW).

## Result
