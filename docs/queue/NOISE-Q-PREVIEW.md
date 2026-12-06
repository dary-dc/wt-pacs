state: started
started: 2026-12-06 22:06 UTC
heartbeat: 2026-12-06 22:08 UTC
by: 6d89nyDZ
outputs: claude/noise-q-preview (from main), docs/av1/noise-point.md new section
## Resume
Found: PREVIEW-RUN's e_N/sigma (1.74 full size, 0.95 painted on dbts_b1) is taken over all samples
(lab/resolution-preview/quality.py scores(): sigma(x) unmasked), while the noise rule is in-window; on dbts_b1
all-sample sigma_min is 1.402 against 5.258 in-window (noise-point.md NOISE-INGEST-MEASURE P4). So the 1.74 is not
the rule's measure. Building the coders (ingest/tools.sh) and fetching dbts_a1/b1/c1 (lab/av1/fetch_data.sh) for the
one bytes and quality cell a fixture at the rule's Q (G 8: a1 Q 4 cut, b1 Q 8, c1 Q 4 cut, noise-point.md T2),
measured in-window and all-samples, full size and placed. Branch claude/noise-q-preview from main.
