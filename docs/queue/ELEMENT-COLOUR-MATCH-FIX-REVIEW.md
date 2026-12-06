state: done
started: 2026-12-06 11:37 UTC
heartbeat: 2026-12-06 11:40 UTC
by: Nw3QTGkj
outputs: findings in this file; the rerun's medians in docs/queue/ELEMENT-COLOUR-MATCH-FIX-REVIEW/rows/ (claude/work-ledger); nothing merged, nothing pushed to claude/us-element
## Resume

Done 2026-12-06 11:40 UTC. Next: nothing for this row. Reviewed ELEMENT-COLOUR-MATCH-FIX at claude/us-element d9b39f25f against its parent 61162b402
(the branch's later commits 3751cd74f and 8da0c7bb1 are EXACT-SWAP-DESIGN-FIX's and were not read). To rerun this review's check, with
D a scratch folder, R the ledger's docs/queue/ELEMENT-COLOUR-MATCH-REVIEW and a checkout of d9b39f25f as the working directory:
`PYTHON=python3.11 OUT=$D/av1 lab/av1/fetch_data.sh uscine_crc1`; `lab/av1/.venv/bin/python lab/element/colour.py $D/av1 $D/colour uscine_crc1`;
from $D: `python $R/colr_forms.py colour/uscine_crc1 colr/uscine_crc1`; back in the checkout:
`SETS=uscine_crc1 NODE_PATH=/opt/node-tools/node_modules node lab/element/colour.mjs $D/colr $D/runcolr 1 chromium` (and
`runcolrff ... firefox` with PLAYWRIGHT_BROWSERS_PATH set, lab/element/README.md); from $D: `python $R/median.py runcolr colr chromium`.

## Findings

Read by a session that wrote none of ELEMENT-COLOUR-MATCH, its review or its fix. The fix's diff (61162b402..d9b39f25f) touches six
files, all named by the brief: `element-colour-match.md`, `docs/design/us-element.md` (the colour row), `docs/lines/codecs.md` (the
colour line) and the review's colr rows copied to `lab/element/rows/element-colour-2026-12-06/colr/`. Nothing else changed.

Fixtures and limits: `uscine_crc1` (grey cine, 21 frames, 552 × 421, fetched and checked against its pinned SHA-256 by
`fetch_data.sh`) for the rerun; the committed `scores.jsonl` (three sound sets) for M1; one 4-core cloud container, headless Chromium
158.0.8127.88 and Playwright's Firefox 155.0, software decode and compositing; no phone, no Safari, no breast clip; nothing timed.

* **B1 closed** (*measured*, rerun here). The colr rows on the branch are byte-identical to the review's
  (`colr-medians.txt`, `colr-chromium.jsonl`, `colr-firefox.jsonl`). A fresh fetch, `colour.py`, `colr_forms.py`, one round in each
  engine and `median.py` reproduce the review's medians **exactly**, both engines (`rows/colr-medians-chromium.txt`,
  `rows/colr-medians-firefox.txt`), and every one of the 14 capture rows equals the review's as JSON; Firefox refuses `g-400` and
  `g-400-colr` with "video error 3 AV1 sequence header was corrupted", as written. The page's new table matches the rows line for
  line; the 19-byte box is `colr_forms.py`'s `nclx` (8 + 4 + 7 bytes, BT.709, full-range bit 0x80). §2, §4 (1), the plain words, the
  design's row and the codecs line now say: either the description or a full-range `colr` is enough in Chromium, a limited `colr`
  is ignored beside a description, the 4:0:0 form plays right with a `colr` added, Firefox limited whatever is written. Each
  correction is dated with its first text kept as *Was* (`docs/adr/disk-access.md` §2's model). The owner's decision gains (c).
* **M1 closed.** The three added rows equal `scores.jsonl` (round 0, canvas): Chromium crc `c601-full-unsig` max 198, mean 5.39,
  G bias −4.68, ΔE00 1.64 / 11.11 / 49.98, in colour 20.63 / 49.98; apollo max 255, 3.44, −2.13, 1.07 / 6.29 / 55.24, 13.27 / 55.24;
  Firefox `g-full-lossless` max 19, 3.53, −3.07, 1.05 / 4.26 / 4.45, 18 frames (0–2 left out). 6.29 is the largest p99 of the seven
  Chromium apollo forms.
* **M2 closed.** max 1, mean 0.149 (crc) and 0.011 (apollo) equal `checks.txt`; labelled *derived by the review*, said in §1's note,
  §2, §3, the plain words and the codecs line.
* **M3 closed.** The five pairs are named; 4.36 to 4.32, 1.05 to 1.04, largest unchanged equal `checks.txt` (4.3576, 4.3189;
  1.0463, 1.0437; 6.0138).
* **M4 closed.** §3 calls the threshold a chosen rule, sourced from nothing, and states the two limits as the review's reading.
* **m closed.** "up to 22 codes (21 or 22 by form)"; no "21 codes" or "21 levels" left in the three files.

Nits, none blocking:

* n1. The note under the table adds a cause the brief did not ask for: the `c601-full-unsig` forms read with BT.709 "which is why
  apollo's p99 is the largest". The colorSpace rows show BT.709 and limited range (*measured*), but the cause is unlabelled and
  the crc set does not show it (`c601-full-unsig` p99 11.11 against `c709-full-unsig` 11.53). Label it *derived* or say "likely".
* n2. The colr table's control `g-full` reads 193 where the range table above reads 192 for Chromium: different forms (Q 8 against
  the lossless form), so not an error; one clause would stop a reader from taking it for one.

Outside this fix, pre-existing (from ELEMENT-COLOUR-MATCH, present at 61162b402), as the fix itself noted:

* p1. `lab/element/colour.sh` line 8 defaults `DATA`, `FORMS` and `RUN` under `$HOME`, and `scripts/check_personal_paths.sh` fails
  on it ("a personal path above"); `scripts/gate.sh` line 69 runs that check, so the gate is red on `claude/us-element` until it is
  fixed. Whoever carries the branch into a release needs it fixed first. `scripts/check_links.py` (0 unresolved) and
  `scripts/comment_budget.sh` pass on d9b39f25f. The full gate was not run: this row merges nothing.

## Result

ELEMENT-COLOUR-MATCH-FIX at d9b39f25f: **no blocker; B1, M1 to M4 and m closed**; two nits, one pre-existing gate failure outside the
fix. B1 was rerun here from a fresh fetch on headless Chromium 158 and Firefox 155 (software, `uscine_crc1` only): the medians and
all 14 capture rows equal the review's. M1 to M3 equal the committed `scores.jsonl` and `checks.txt`. Nothing merged. Fixtures:
one grey cine for the rerun, three sound sets in the committed rows; no phone, Safari or breast clip.

In plain words, for the owner: the page about whether the video looks the same as our exact frame had one wrong explanation, which
the earlier review found. The fix rewrote it, keeping the old text marked as replaced, and I ran the test again from scratch: the
browsers gave the same numbers to the last value. So it now stands that Chrome shows our full 256 grey levels when the file says so
in either of two places, one of them a small tag in the file's wrapper that costs no re-encoding; Firefox never does, and still
refuses our grey-only video form. The extra rows and the small corrections are right against the stored measurements. One unrelated
thing: a script on that branch defaults to a home-folder path, which the project's own check rejects, so the branch's gate fails
until that line is changed.
Decision for the owner (unchanged by this review, none forced; for the phone run's forms): (a) limited range, both engines; (b) full
range with the colour description, Chromium only; (c) the 4:0:0 form kept with a `colr` box added at the mux, Chromium only.
