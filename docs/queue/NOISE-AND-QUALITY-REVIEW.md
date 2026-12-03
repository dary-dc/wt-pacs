state: done
started: 2026-12-03 22:46 UTC
heartbeat: 2026-12-03 23:25 UTC
by: rCWjeWtQ
outputs: line doc 815b6b9f7 (docs/lines/codecs.md; check_links and comment budget ok); merged --no-ff into claude/release-2026-12-03 as 0d614a8aa (parent ba40a884f), gate whole green on it (GATE OK in 494 s, NOISE-AND-QUALITY-REVIEW/gate-0d614a8aa.txt); created claude/release-2026-12-03 from claude/release-next a53cbb433 (Amendment 15); findings below
## Resume
Done. Nothing owed by this row. Owed elsewhere: the liver clips' quality row (NOISE-AND-QUALITY's own gap), nits N1 and N2 below.

## Result
* Verdict: **no blocker**; three nits. Every number in the section re-derived from its rows and matches; every quotation opened at its
  source and verbatim; theory labelled (T) where only theory says it.
* **The dated branch**: `claude/release-2026-12-03` created by this row at 23:08 UTC from `claude/release-next` a53cbb433, once
  RELEASE-NEXT was done (Amendment 15: a plain push of a new branch). Everything merges there from now on; RELEASE-NEXT-REVIEW opens
  its draft PR into main.
* **Merge**: `--no-ff` into `claude/release-2026-12-03`, 0d614a8aa on ba40a884f (after FINGER-SCROLL's merge); gate whole green on that tree,
  GATE OK in 494 s, 9 steps skipped by name (ingest build, native painter and window, stacks end to end, nginx: none reads docs).
  Earlier greens on b9e27396a and d59abeacf, superseded as the branch moved.
* Fixtures and limits (the section's, checked): three timed DBT volumes of one dataset (systems A, B, C), two prostate sweeps; fifteen
  DBT volumes for the group ratios; one middle slice pair per volume for the noise correlation; no liver-clip quality row; no breast
  ultrasound clip stored without loss exists.
* For the owner, in plain words: the new page says why DBT slices barely gain from being coded together (their finest noise is new on
  each slice, a few per cent shared, a quarter at most on one system) while ultrasound clips halve (speckle is the probe's interference
  pattern and repeats while the probe holds still), and how close the view is to the exact picture: at Q 8 its error in the finest
  detail is about the size of the picture's own noise (0.8 to 1.0 of it). I checked each number against the measurement files and each
  quote against its paper or slide; they hold. One correction worth keeping: the correlation between shared noise and group savings is
  0.80, not the 0.78 an earlier row wrote. Two small things to fix later: the glossary should say that speckle depends on the scanner's
  settings more than on the tissue, as the same source says, and the raw numbers should be copied into the lab folder so the page does
  not lean on the work ledger. The page is ready to show as it is; it makes no claim about what a reader would see.

## Findings (reviewed claude/noise-and-quality d83dba00f against main cf8e0176a; docs only, 3 files)
**No blocker.**
* Numbers, every one re-derived (D, by this session): the table's PSNR, SSIM, e_N/sigma and JOD equal `lab/av1/metrics/rows/curves.tsv`
  (forms top10 G 1 for dbts_a1/c1, 10bit G 1 for b1, 8bit G 8 for the sweeps; JOD 12bit G 1 for a1/c1, starred) to the rounding shown;
  sigma equals the shards' series rows (median of the frames: 11.23, 5.48, 12.92, 1.64, 1.66); the RMS column is peak / 10^(PSNR/20)
  and matches for every cell. The top10 form is mapped back and compared with the 12-bit source at peak 4095 (`cell.py` measure,
  `form.back`), so its RMS in 12-bit units and the "depth cut among them" are right. Groups (WINDOW-V1-GROUPS at 9d283660d): rho
  -0.006..0.082 on A and C, 0.115..0.238 on B; G1/G8 at Q 8 x0.999..x1.068, median x1.012, dearest two b3 and b2 (both B); liver
  x1.96..2.10; sweeps x1.27 (x1.275, x1.271); Spearman 0.798 (tie-averaged ranks), so the section's 0.80 is right and the row's 0.78 is not.
  `noise.py`'s divisor: four-neighbour Laplacian, sqrt(20)/6 = 0.745 of white noise's sigma: right. README sec. 4.4 (0.67 at 1 px blur) and
  4.7 (cvvdp 0.5.7, 420 cd/m2, GSDF, dark room, 2x height, 15 slices/s, middle 8 frames, 1024 square) match.
* Sources, every quotation opened (S, 2026-12-03): Finn, Glavin, Jones, InTech 2011, cdn.intechopen.com/pdfs/26226.pdf sec. 2: the
  Burckhardt sentence, "far more significant than additive noise sources such as sensor noise", "of similar size to the resolution
  of the scanner": verbatim. Zhao and Zhao 2008 and Tuthill et al. 1998 abstracts (Europe PMC): verbatim, citations right. Clunie,
  RSNA 2012 slides (dclunie.com), "Assessment of Results": "modest (3%) improvement relative to single frame" (a line break inside
  the source), N = 25 images: verbatim.
* Labels: every claim that only theory supports is marked (T); the speckle persistence is (T) in the section.
* Presentable as it is: yes, one prose page and one table; it states what an average cannot say and claims nothing about a reader.
* Product claim checked: the sweeps "in groups of eight" as the product codes them: `scripts/demo-series.sh` groups() gives 8 for every
  non-DBT set; DBT views G 1 by Amendment 9.

Nits (not blocking; for whoever next edits the page):
* N1. Glossary *speckle* states "it persists from frame to frame while the probe holds still" bare, where the section labels it (T),
  and "set by the tissue and the probe" leaves out the same source's next lines: "There is no direct relationship between the imaged
  medium and the observed speckle pattern however. [...] the speckle pattern has only a tenuous relationship to the imaged medium, and
  is instead dependant on the parameters of the imaging system" (InTech 26226 sec. 2). A presenter asked "is speckle anatomy?" needs it.
* N2. Footnote 1's raw rows live on the work ledger under a row-named path (`docs/queue/WINDOW-V1-GROUPS/`), which CLAUDE.md sec. Names
  keeps out of docs/; `docs/server/session-cost.md` on main does the same, so it is precedent, not new. Copying noise.jsonl, table.txt and
  noise.py into lab/av1/ beside their kin would make the evidence live on main.
* N3. "+6 dB is half the error" is arithmetic (20 log10 2 = 6.02), unlabelled; true.
