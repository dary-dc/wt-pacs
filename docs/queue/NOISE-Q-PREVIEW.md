state: started
started: 2026-12-06 22:06 UTC
heartbeat: 2026-12-06 22:13 UTC
by: 6d89nyDZ
outputs: claude/noise-q-preview (from main), docs/av1/noise-point.md new section
## Resume
Found: PREVIEW-RUN's e_N/sigma (1.74 full size, 0.95 painted on dbts_b1) is taken over all samples
(lab/resolution-preview/quality.py scores(): sigma(x) unmasked), while the noise rule is in-window; on dbts_b1
all-sample sigma_min is 1.402 against 5.258 in-window (noise-point.md NOISE-INGEST-MEASURE P4). So the 1.74 is not
the rule's measure. Building the coders (ingest/tools.sh) and fetching dbts_a1/b1/c1 (lab/av1/fetch_data.sh) for the
one bytes and quality cell a fixture at the rule's Q (G 8: a1 Q 4 cut, b1 Q 8, c1 Q 4 cut, noise-point.md T2),
measured in-window and all-samples, full size and placed. Branch claude/noise-q-preview from main.
Progress 22:15: lab/av1/metrics/screen_scale.py and dbts_a1's rows pushed on claude/noise-q-preview (rule Q integer 6,
ladder 4; Q 8 reproduces PREVIEW-RUN's PSNR and all-sample ratio to the digit). c1 (Q 4, 7, 8) and b1 (Q 8, 11) running:
P=lab/av1/.venv/bin/python; $P lab/av1/metrics/screen_scale.py ingest/.build lab/av1/data/dbts_c1 lab/av1/metrics/rows/screen-scale-2026-12-06 --q 4 8
(then dbts_b1 --q 8). Needs ingest/tools.sh and OUT=lab/av1/data lab/av1/fetch_data.sh dbts_a1 dbts_b1 dbts_c1 first. Then the section in docs/av1/noise-point.md.
