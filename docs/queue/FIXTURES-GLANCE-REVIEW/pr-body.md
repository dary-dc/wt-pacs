# docs/studies.md: the studies we use, in plain words, with links

Head `claude/fixtures-at-a-glance`, base `claude/eval-release`. Adds `docs/studies.md`: every public study the project is
tested on, in plain words, with a link to the archive's public viewer and to the original file; `docs/FIXTURES.md` points
to it. Documents only.

This session (FIXTURES-GLANCE-REVIEW) was refused the PR's creation by its permission layer; this file is the body to
paste when the PR is opened.

## Review (FIXTURES-GLANCE-REVIEW, 2026-12-03)

**Verdict: no blocker.** Four plain-word errors and one wording error were corrected in place on the branch (8d084f19b);
nothing else changed. Merge by the queue's rule once the PR exists and the gate is green on the merged tree.

What was checked, and how (measured unless labelled):

1. **Figures of §The main ones against `FIXTURES.md` §AV1 data.** All eleven rows agree on frames, dimensions and bits
   (`dbts_b1` 50 of 2560×3328, 10 bits ... `usb_cine_rgb` the first 64 of 413).
2. **Every link against `lab/av1/data.json`.** 96 of 96 sets on the page, none missing either way; every viewer link's
   series identifiers and every file link's key equal the pin.
3. **Identifiers read again from the files' own headers**: 242 files, every set with a file link (up to four files a set),
   by HTTP range reads parsed with pydicom 3.0.1, `stop_before_pixels`. Every file's series is the link's; every study is
   the viewer link's but `usrgb_crc`'s (item 5). Sizes on the page agree with the archive's byte counts (e.g. `dbts_c1`
   339 MB against 338.5 MB).
4. **Ten viewer links opened** in headless Chromium (25 s each): `dbts_b1`, `dbts_c1`, `dbts_a1`, `dbts_a2`, `dbts_b_max`,
   `uscine_crc1`, `ustrus_1`, `ffdm_a`, `ffdm_b`, `dbtproj_ge`, and `usrgb_crc`. Each shows its series with the page's
   frame count (e.g. `dbts_b1` "R CC Breast Tomosynthesis Image ... (1/50)"). Where the viewer lists several pictures
   (`dbts_a1` 11 and 56, `dbts_a2` 18 and 87, `uscine_crc1` 1, 21, 25, 28) the page's note "ours is the one with the
   number of frames given here" holds.
5. **The plain words (views, sides, scanners)** against `ImageLaterality`, `ViewPosition` or `ViewCodeSequence`,
   `Manufacturer` and `ManufacturerModelName`. Every explicit side and view on the page matches but these, corrected:
   * `ffdm_b` said "2 views of one breast"; the headers are R CC and L CC, one view of each breast (the viewer agrees).
     `FIXTURES.md` already had it right; `lab/av1/data.json`'s `what` still carries the old words (a label only, left).
   * `usrgb_crc` named one scanner; its eight images are 1 Philips EPIQ 7C image (one exam, an echocardiogram) and 7
     Siemens S2000 images (another exam). The viewer link names the first exam, so it shows only that image. The row
     now says both.
   * `syn2ds_a1`...`a5` said "views not in the header"; the views are there, in `ViewCodeSequence` (CC and MLO), only
     `ViewPosition` is absent. Corrected here and in `FIXTURES.md` §AV1 data's row.
   * `dbts_b1` said each slice has "almost four times the pixels of a phone's screen": 2560 × 3328 = 8.52 Mpx against
     the project's 1080 × 2400 phone, 2.59 Mpx, is 3.3 times (derived). Now "more than three times the pixels of a
     1080 × 2400 phone screen".
   * `dbts_c1` gave no side; the header says R CC, added as the other main rows have it.
   Scanner letters A, B, C on the page match the headers (GE Senographe Pristina, Hologic Selenia Dimensions, GE
   Senographe Essential).
6. **`ffdm_d`.** Its four pinned keys answer 404 on the archive's three public buckets, and so do 36 of its collection's
   series sampled (MG, MR, CT: prefixes list empty), while the archive's own index (idc-index 0.13.5, data v25.0.5, the
   latest on PyPI today) still lists them at those keys. The source collection's page says, verbatim: "Data Access
   Version 2 : Updated 2026/12/01 Corrections were made to all files in this Collection. Please note that series
   instance UID have changed. Version 1 is deprecated." So the set was **moved (replaced by a corrected version), not
   withdrawn**; the archive has dropped version 1 and does not yet serve version 2. `FIXTURES.md` §AV1 data now says so
   and that it is re-pinned from the archive's next release; `studies.md`'s row and closing line say the same.
7. **Link check**: the 298 distinct non-viewer URLs on added lines (276 archive files, 20 DOIs, 2 Zenodo files) all
   answer below 400. Relative links (`FIXTURES.md`, `../studies.md`) resolve.
8. **Gate**: `scripts/gate.sh --quick` on the branch at cc0e14c61, which already contains `claude/eval-release`
   ca3383225 (the merged tree is the branch): GATE OK in 657 s. Skipped by name: the ingest builds, numpy and pydicom
   steps, Mesa lavapipe and Xvfb, the fetched stacks end to end, Firefox and the cross-codec arm, nginx, and --quick's
   decoder rebuild and absence checks.

Fixtures and limits: public archive files read by header only (no pixel data compared, no frame digest recomputed); up
to four files a set, so sets of more files (the CT and MR stacks, the projections) were read in part; ten of 96 viewer
links opened, in one headless Chromium on a 4-vCPU container; the viewer links' 4xx side requests (one to four a page)
were not chased since every series displayed. `ffdm_d`'s cause rests on its source's page and the bucket listings, not
on a statement by the archive.

In plain words: the new page lists every public study we test on and how to look at it. I opened the original files and
read what the scanner wrote into them, and compared that with what the page says. The numbers were all right. Four
descriptions were not: one pair of mammograms is both breasts, not one; one set of ultrasound images comes from two
scanners and two exams; one set does name its views; one size comparison with a phone screen was rounded up too far.
I corrected them on the branch. One old mammography set can no longer be downloaded because the archive that publishes
it replaced every file with a corrected version two days ago and the new one is not served yet; the fixtures page now
says that. Nothing here changes code or any measurement.
