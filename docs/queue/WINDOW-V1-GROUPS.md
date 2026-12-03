state: started
started: 2026-12-02 23:46 UTC
heartbeat: 2026-12-03 00:17 UTC
by: cwhJ6MZc
outputs: docs/queue/WINDOW-V1-GROUPS.md (this file)
## Resume
Read: ask-model.md §12-§12.15 (claude/eval-release 8233112a7), docs/av1/groups.md (the groups study: the product's
own O arm on a Q 2-32 ladder, dbts_b1's 32 slices and three clips; in-order decode), VIEW-FILL-PHONE-DIAGNOSIS,
controller.js wantFrom/nearestGroups/windowOrder, downloader.js wholeGroups/decoderFor. The product's lossy flags
(ingest.py lossy_args) are the study's O arm exactly, so its rows are the view's bytes.
Running: ingest/tools.sh (BUILD /home/user/rel/ingest/.build), fetch dbts_a1 b1 c1 usb_cine; then the sizes:
lab/av1/tools/ingest_coded.py --lossy Q G for Q 8 10 12 16 24, G 1 and 8, each set; rows to
docs/queue/WINDOW-V1-GROUPS/sizes.jsonl on this branch. If this session ends: rerun that loop, it is ~1 h on 4 cores.
Prediction written 00:18 UTC before b4, b5, c2-c5 at Q 8 are read (noise.jsonl's rho_lap: b2, b3 0.22-0.24
gained x1.06-1.07; b1 0.14 x1.012; A and C <= 0.08 x1.000-1.025): b4 (0.135) and b5 (0.115) between x1.005 and x1.04;
c2-c5 (<= 0.08) at most x1.03.
