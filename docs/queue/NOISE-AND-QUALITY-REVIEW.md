state: started
started: 2026-12-03 22:46 UTC
heartbeat: 2026-12-03 23:16 UTC
by: rCWjeWtQ
outputs: findings here; reviewed claude/noise-and-quality d83dba00f; merge b9e27396a (--no-ff, into claude/release-next from c2176f34b) built locally, gate running on it, not yet pushed
## Resume
Done: claim; every number re-derived; every source opened; verdict no blocker; merge b9e27396a built in a worktree
(`git worktree add /home/user/rn origin/claude/release-next`, `git merge --no-ff origin/claude/noise-and-quality`, clean).
Gate whole on b9e27396a (release-next c2176f34b + this merge): GATE OK in 875 s, 9 skips by name (ingest build, native, fixtures, nginx).
**Created `claude/release-2026-12-03` from claude/release-next a53cbb433** (23:08 UTC; RELEASE-NEXT done at 23:00; Amendment 15: plain push of a new branch, nothing deleted or forced). From now on everything merges there.
Gate whole on d59abeacf (a53cbb433 + this merge): GATE OK in 459 s; the dated branch then moved (FINGER-SCROLL-REVIEW's merge, ba40a884f).
Running: the merge redone on ba40a884f as 0d614a8aa, gate whole on it, pushed to claude/release-2026-12-03 only if green and the tip unchanged. Earlier: (README Prerequisites installed, `client/transport/wasm/build.sh` run, dockerd started, meson 1.9.1).
Next: gate green -> `git pull --rebase` onto origin/claude/release-next (re-merge if it moved, re-gate the docs checks) and push; state done.
If resumed by another session: redo the merge from the current tip of the release branch (or claude/release-2026-12-03 once it exists,
Amendment 15) and run the gate; the review below stands.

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
