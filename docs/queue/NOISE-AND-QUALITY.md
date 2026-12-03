state: done
started: 2026-12-03 22:27 UTC
heartbeat: 2026-12-03 22:32 UTC
by: gt6fiQmf
outputs: claude/noise-and-quality d83dba00f (from main cf8e0176a), no PR (the brief asks none; NOISE-AND-QUALITY-REVIEW merges into claude/release-next)
## Resume
Done. Nothing owed by this row but the liver clips' row (below).

## Result
* Home: `docs/av1/visually-lossless.md` §4 (it owns what a lossy view is measured against; frame-groups.md owns why groups pay,
  noise-ratio.md the ratio's theory); glossary rows *noise*, *speckle*, *PSNR* point to it. Line doc: `docs/lines/codecs.md`.
* Noise (M, WINDOW-V1-GROUPS/noise.jsonl): neighbour correlation of the finest noise -0.006..0.082 on A and C, 0.115..0.238 on B.
  Sources read (S): Zhao and Zhao 2008 abstract (NPS shaped by angular range and reconstruction filters); no source gives a value.
* Speckle (S, secondary): Finn, Glavin, Jones (InTech 2011) quoting Burckhardt 1978 "essentially deterministic"; Burckhardt's text
  refused by the publisher's page: unverified at the source. Tuthill 1998 abstract: spacing computed from speckle decorrelation.
* Groups (M, table.txt): G1/G8 at Q 8 x0.999..x1.068, median x1.012 on fifteen DBT volumes; Spearman with rho 0.80 (D, recomputed;
  the row wrote 0.78). Liver clips x1.96..2.10, sweeps x1.27. Clunie RSNA 2012 slides: "modest (3%) improvement" (quoted).
* Table (M, curves.tsv and shard-*.jsonl): dbts_a1, b1, c1 at G 1 as the product codes them (a1, c1 top 10 bits), ustrus_1/2 at G 8;
  Q 8 and 24: PSNR, RMS error in units and % of range, sigma, e_N/sigma, SSIM, JOD. JOD for a1/c1 exists only on the 12-bit stream,
  marked. b1: sigma 5.48 of 1023, e_N/sigma 0.80 at Q 8, 1.03 at Q 24 (G 1; the brief's 1.04 is G 8 and 16).
* Not done: the three liver clips (no fixture or encoder build here; not attempted). Fixtures: three timed DBT volumes of one dataset
  (EA1141), two prostate sweeps; no breast ultrasound clip stored without loss exists.
* Checks: check_links.py 0 unresolved, personal paths, comment budget. The gate whole not run: its prerequisites step stops on the
  missing WASM client build in this container (docs-only change).
* For the owner, in plain words: noise is random, but it is born at the detector and a DBT volume is rebuilt from a few shared
  exposures; even so, at the finest scale neighbouring slices share almost none of it (a few per cent of correlation on two systems,
  up to a quarter on the third). That is why coding DBT slices in groups saves only about 1 % at the view's quality: the part a slice
  shares with its neighbour is small next to its own fresh noise. Ultrasound speckle is different: it is the probe's interference
  pattern, the same while nothing moves, so clips halve in groups. As for quality: PSNR measures the average squared difference
  against the image's maximum; on the timed volumes at Q 8 the view's typical error is a quarter to a third of a per cent of the
  range, and in the finest band it is 0.8 to 1.0 times the image's own noise. An average cannot see a small lost detail, and
  nothing here says what a reader would see.
