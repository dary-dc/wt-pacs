# Cell 11's phone path, its renderer read by pid, dry-run headless (2026-12-07)

From a fresh clone's worktree at `47cb43cab`, against a local headless Chromium 158 (`--remote-debugging-port=9222`), `adb`
stood in by `lab/window-size/adb-dry.py` (each local renderer's PSS and RSS from `/proc`, in `dumpsys meminfo`'s summary format;
the battery a fixed 30.0 °C); `dbts_b1` from `scripts/demo-series.sh`; loopback, software decode, 4 cores. It checks the path
only; no number is a phone's.

    PATH=$PWD/target/adb-dry:$PATH CDP=http://127.0.0.1:9222 HOST=127.0.0.1 TREE=. DIR=SERIES SET=dbts_b1 GS=1,8 WS=8,15,30,50,63 RUNS=1 OUT=rows.jsonl node lab/window-size/run.mjs

`rows.jsonl`: 12 visits, none failed; each names its renderer (the CPU of the visit, 13.9–22.7 s, against a runner-up's
0–0.1 s) and reads its PSS and RSS after the scroll and 5 s after `about:blank`. `rows-exit.jsonl` (G 1, W 8 and 63 and the
A/A, with the exit wait at `run.mjs`'s next commit): **one renderer served every visit of a G** (one origin a G), and it stayed
15 s after its page closed (`rendererExitMs` null), so a visit's reading includes what that renderer kept from the visit before
(W 8 513 MB, then W 63 1 050 MB, then the A/A 643 MB PSS: it does give back between visits); and 5 s after `about:blank` the
PSS had not fallen (back-forward cache or a GC not yet run, not told apart here). Whether the phone's Chrome does the same is
what its rows will say.
