state: done
started: 2026-12-07 17:41 UTC
heartbeat: 2026-12-07 18:04 UTC
by: 2NzA2Q1x
outputs: claude/window-size-trade 72819d6cd (code 8885effd1; dry rows 94276dcff, 72819d6cd); no PR (lab only, the card pins it after review)
## Result
1. Built behind lab switches, nothing in the product: lab/window-size/run.mjs ARMS=S-transfer,S-transfer,S-shared (GS=1, W 30, PASSES=10 of 0-49-0 at 100 ms after each paint); S-shared is ?opts={"pixels":"shared"}. Each sliding visit opens its own DevTools context (a new renderer; fresh recorded).
2. Counters: frames decoded and bytes delivered, counted where the view worker takes each frame, in the served controller (lab/window-size/served.mjs). Limit: a digest mismatch's second decode is not counted.
3. Memory per pass: renderer PSS (dumpsys) and VmRSS + VmSwap (/proc/<pid>/status through adb, meminfo.mjs statusKb).
4. Tests: served.test.mjs (planted count of 5 deliveries, 60 B), meminfo.test.mjs 8 of 8, renderer 7 of 7; lab/window-size/mut.sh 8 of 8 mutants killed.
5. Dry run (measured, one 4-vCPU cloud host, headless Chromium 158 over DevTools, adb stood in by adb-dry.py, dbts_b1-q8-g1; no phone number), docs/client/evidence/window-size-sliding-dry-2026-12-07/: three visits whole, 439 s; 40 decodes a pass of 17 039 360 B each; S-transfer RSS last/first 0.966 and 0.867 (flat); S-shared 1 618 -> 2 904 MB at pass 3 -> 1 216 MB (collected by this browser). Latency arms re-run after the refactor: within window-size.md §3's ranges.
6. window-size.md §4 amended before any phone row: the peak over passes is read too (S-shared counts as growing when its peak exceeds S-transfer's by more than 10 %); S-transfer's refutation unchanged. Phone commands written there; about 7-8 min, after cell 11 on its ports.
Not run: scripts/gate.sh (lab and docs only; the three tests and comment_budget.sh ran green).

In plain words: the phone test that checks whether a window sliding along a long series leaks memory now exists. It scrolls back and forth ten times and, after each pass, records how much memory the browser tab holds and how many slices it had to decode again (40 a pass, as the arithmetic predicted). On a cloud machine the current kind of memory buffer stayed flat at about 1 GB; the old kind climbed to 2.9 GB before the browser freed it. That rise-then-free means the phone run must look at the peak, not only the last pass, so the reading was widened before any phone data exists. It takes about eight minutes of the phone and runs right after the window-size cell.
## Resume
Done. Next: WINDOW-SLIDING-ARM-REVIEW (blind), then PHONE-CARD-COMPLETE folds it in.
