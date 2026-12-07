# The window's sliding arm, dry-run headless (2026-12-07)

WINDOW-SLIDING-ARM, at `8885effd1` plus the summary's sliding lines. It checks the path only; **no number here is a phone's**.

**Fixtures and host**: `dbts_b1-q8-g1` and its exact series (50 × 2560×3328, 10-bit) from `scripts/demo-series.sh`; one 4-vCPU
cloud container (Xeon, 15 GB, no swap), the browser and servers pinned to three cores; a local headless Chromium 158 driven over
DevTools (`--remote-debugging-port=9222`), as the phone is; `adb` stood in by `lab/window-size/adb-dry.py` (dumpsys from
`/proc/<pid>/smaps_rollup`, `cat` of `/proc` as it is); software AV1 decode, a software GPU, loopback.

    PATH=$PWD/target/adb-dry:$PATH CDP=http://127.0.0.1:9222 HOST=127.0.0.1 TREE=. DIR=<series> SET=dbts_b1 GS=1 \
      ARMS=S-transfer,S-transfer,S-shared OUT=rows.jsonl node lab/window-size/run.mjs
    GS=1,8 WS=15 RUNS=1 OUT=rows-latency.jsonl node lab/window-size/run.mjs      # the same shell; the latency arms after the refactor

**Results** (*measured*, this host; [`summary.txt`](summary.txt), [`rows.jsonl`](rows.jsonl), [`rows-3-passes.jsonl`](rows-3-passes.jsonl)):

* All three visits whole, 10 passes each, none failed; 439 s for the three (fill, 10 passes of 13.1–14.6 s, the blank and the exit wait).
* Each visit ran in its own DevTools browser context, and its renderer was not running before it (`fresh`); it left within 20–38 ms of
  the context's close.
* The counters: 30 frames decoded by the fill (W 30) and **40 a pass** in every pass of every visit, each 17 039 360 B delivered
  (2560 × 3328 × 2): the predicted ~20 let go of and decoded again each way (§4). No step stalled.
* RSS + swap (no swap on this host), pass 1 → peak → pass 10: S-transfer 1 004 → 1 029 → 970 MB (÷ 0.966) and 1 054 → 1 054 → 914
  (÷ 0.867): flat, as §4 predicts. **S-shared 1 618 → 2 904 (pass 3) → 1 216 MB (÷ 0.752)**: it piled up to 2.8 times S-transfer's
  peak, then this browser collected it. By §4's pass-1-against-pass-10 reading alone S-shared would read as "did not grow".
* The latency arms after the change (G 1 and 8, W 15 and the A/A, one round): back 247–301 ms (G 1) and 496–521 ms (G 8), the scroll
  0 and 3 stalls, inside §3's ranges: the refactor of the walk kept cell 11's visit.

**Limits**: one desktop-class host whose collector ran; a phone's Chrome under memory pressure is what §4 asks about. `adb-dry.py`'s
`dumpsys` is our own print of `/proc`, not Android's.
