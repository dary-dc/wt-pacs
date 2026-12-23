# wt-start-mode: why a QUIC visit sometimes starts ~300 ms late

[`docs/transport/evidence/late-quic-start.md`](../../docs/transport/evidence/late-quic-start.md): `lab/fast-link/`'s run
on its 1000 · 40 cell, WT and WT′ only, each visit traced. Runs on GitHub's `ubuntu-24.04` runners
(`.github/workflows/wt-start-mode.yml`, on a push to `claude/wt-start-mode`). Nothing here is a result.

| file | what |
| --- | --- |
| `plan.json` | the mode (`off`, `smoke`, `counted`), the seed and the page's commit; `lab/fast-link/plan.py` reads it |
| `plan-clock-at-start.json` | the same for the page's §10 (`.github/workflows/wt-start-probe-rtt.yml`, on a push to `claude/wt-start-probe-rtt`): arm `WTs`, WT on the server built with `lab-probe-rtt-clock-at-start` (`--server-clock-at-start PATH`), against WT |
| `plan-first-sample.json` | the same for the page's §15 (`.github/workflows/wt-start-first-sample.yml`, on a push to `claude/wt-start-window-read`): arms `WTs` (the feature's patch at `1cf3b2aa2`) and `WTf` (the feature with its first sample, `--server-first-sample PATH`), against WT |
| `lab/fast-link/run.mjs --trace DIR [--net-log] [--server-untraced PATH]` | per visit: the server (built with `telemetry`) writes its controller trace (`WTPACS_CC_TRACE`, a row per batch of acknowledgements) and path samples (50 ms), and with `--net-log` Chrome its net log (run 1 had it on; it changes Chrome's receive path, the page's §6); kept gzipped under `DIR`, reduced into the row's `start`. Arm `WTu` is WT on the untraced `PATH` build, no trace |
| `rows/` | run 1 (`1000-40-run-1.jsonl`; `.rereduced.jsonl`, its `start` recomputed from the kept traces; `split-run-1.md`), then stage 2 |
| `reduce.py NETLOG CC PATH FRAME0_BYTES` | one visit's start: the client's steps (first packet in, ready, ask, the first byte on a server stream after the ask), resent packets, gap ACKs, blocked frames, received bytes a 25 ms; the server's connection start on the same clock, its round-trip samples, window and loss at frame 0 and at the end; `reduce_test.py` |
| `split.py ROWS…` | the page's §3 reading: each visit's mode by F0, the steps' medians per mode, each theory's signature per mode; per arm, BBR's modes before frame 0 and at it |
