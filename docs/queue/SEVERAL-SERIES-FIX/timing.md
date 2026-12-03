# The one-series page `/`, 8bf7f6552 against its parent 81317d41e

`time-default.mjs` (SEVERAL-SERIES's, unchanged): `node time-default.mjs <child> <parent> time-rows.jsonl 60`, 60 pairs,
the order alternated each pair, one `series-server`, a new browser context each load. Paired medians, 10 000 bootstrap
resamples (seed 1). *Measured*, 2026-12-03.

| | parent median | this median | paired difference, median (95 % CI) | this faster / slower |
| --- | ---: | ---: | ---: | ---: |
| first picture | 124.5 ms | 123.5 ms | +0.5 ms (−4.0 to 3.0) | 28 / 30 |
| fill | 128.0 ms | 128.0 ms | +2.0 ms (−4.5 to 4.0) | 28 / 32 |

A tie: both intervals include zero. Every load exact (24 of 24). Fixtures and limits: the contract's grey 16-bit HTJ2K
frame ×24, 160×160, loopback, one 4-core container, headless Chromium on SwiftShader; no real series, phone, link or GPU.
