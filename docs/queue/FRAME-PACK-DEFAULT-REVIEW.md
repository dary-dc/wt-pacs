state: done
started: 2026-12-05 19:06 UTC
heartbeat: 2026-12-05 19:18 UTC
by: mSKy9fbL
outputs: claude/frame-copy 81edb0a83 (docs and rows only: §3.5 corrected in place twice, the re-run's rows, the client line); derive.py and mutants.txt in docs/queue/FRAME-PACK-DEFAULT-REVIEW/; not merged (the brief)
## Result
**No blocker.** The native pack as the default (`15e8b0819`) is correct, and FRAME-PACK-DEFAULT's verdict stands, reproduced blind.
* Code: `begin()` takes `copyRows` only for an unsplit, one-plane, unsigned frame with no offset whose heap and output share an element size; otherwise `place()` as before. `init` turns it on unless `{"pack":"loop"}`. Both routes share `begin()`, so dav1d-WASM changes too (pass W covers it). Unit tests 724 ok.
* Rows re-derived by an independent script (`derive.py`): every ratio, median and range of §3.5's tables matches; arms' order rotated in every round; no load errors; every T and M load on av1-webcodecs, every W load on av1-dav1d; the client code the same in both rows' trees. Protocol `df0dbcf1e` 17:29:55 before the first vmstat line 17:37:48.
* **m1, corrected in place**: §3.5 said D lower than A "in every round of every cell"; true of decode, not of fill (one clip round 1.056).
* **n1, corrected in place**: the worst memory round is +44 MiB by the rows, not +45.
* **m2, not fixed**: the signed guard is unpinned by a test (N4 survives): a signed payload with offset 0, which the parser accepts, is in no cell; the guard is right, a test cell would hold it. N3 and N7 are equivalent on reachable inputs (`mutants.txt`).
* **Re-run** (*measured*, one cell family, at `aab3de931`, series made again here): D ÷ A decode 0.551 [0.484–0.570] `dbts_b1-q8-g1` (A 243 ms), 0.610 [0.583–0.750] `usb_cine-q8-g8`; A′ ÷ A 0.988 and 0.958; D lower in every round, decode and fill; held-frame digests the same in all arms and byte-identical to the author's pass T. Rows `lab/viewer/rows/frame-pack-default-rerun.jsonl`.
* Fixtures and limits: one 4-core cloud container, headless Chromium (Playwright's), software decode, loopback; `dbts_b1` (Q 8 G 1) and `usb_cine` (Q 8 G 8, not a breast clip); 4 rounds, time only (no memory re-run, no dav1d re-run, no `dbts_a1`); host at ≥ 95 % busy 5 of 126 s. No phone, Firefox, WebKit or colour.
* Checks run: unit tests, comment budget, doc links (0 unresolved). Gate not re-run whole: the review's commit is docs and rows only, the author's `--quick` gate green on `aab3de931`.

**For the owner, in plain words.** After the browser decodes a slice, the page copies the grey picture into the frame it keeps. FRAME-PACK-DEFAULT made the fast way of doing that copy (a row at a time with the browser's own copy, then one pass for the darkest and brightest values) the default. I read the change, checked it only takes the fast way when the result is bound to be identical, broke it seven ways on purpose to see whether the tests notice (five caught, two changes that cannot matter, and one safety check no test pins, which is fine but worth a test later), recomputed every number from the raw results, and rebuilt the test series from scratch and ran the comparison again myself. Same answer: a DBT slice comes out of the decoder in about half the time (243 → 134 ms here), and the pictures are bit-for-bit the same as with the old copy, even matching the author's run. Two sentences in the write-up overstated slightly and are corrected. All of this is one cloud machine, not a phone; the phone's check is still one command away.
## Resume
Done 2026-12-05 19:18 UTC. Nothing owed by this row. claude/frame-copy goes into RELEASE-1207 by its brief (FRAME-PACK-DEFAULT adopted D).
