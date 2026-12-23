# wt-start-mode: why a QUIC visit sometimes starts ~300 ms late

[`docs/transport/evidence/late-quic-start.md`](../../docs/transport/evidence/late-quic-start.md): `lab/fast-link/`'s run
on its 1000 · 40 cell, WT and WT′ only, each visit traced. Runs on GitHub's `ubuntu-24.04` runners
(`.github/workflows/wt-start-mode.yml`, on a push to `claude/wt-start-mode`). Nothing here is a result.

| file | what |
| --- | --- |
| `plan.json` | the mode (`off`, `smoke`, `counted`), the seed and the page's commit; `lab/fast-link/plan.py` reads it |
| `lab/fast-link/run.mjs --trace DIR` | per visit: the server (built with `telemetry`) writes its controller trace (`WTPACS_CC_TRACE`, a row per batch of acknowledgements) and path samples (50 ms), Chrome its net log; both kept gzipped under `DIR`, reduced into the row's `start` |
| `reduce.py NETLOG CC PATH FRAME0_BYTES` | one visit's start: the client's steps (first packet in, ready, ask, the first byte on a server stream after the ask), resent packets, gap ACKs, blocked frames, received bytes a 25 ms; the server's connection start on the same clock, its round-trip samples, window and loss at frame 0 and at the end; `reduce_test.py` |
| `split.py ROWS…` | the page's §3 reading: each visit's mode by F0, the steps' medians per mode, each theory's signature per mode |
