state: done
started: 2026-12-06 10:41 UTC
heartbeat: 2026-12-06 10:44 UTC
by: yiPXn5ae
outputs: findings in this file; nothing merged, nothing pushed to claude/us-element (reviewed at 451a0a572)
## Resume

Done 2026-12-06 10:44 UTC. Nothing to resume. No blocker, so no fix row appended; M1, M2 and m1-m3 are for whoever next touches the page.

## Result

Read blind at `451a0a572` (`hevc-and-h264-beside-av1.md`, `lab/element/codecs/`, the two one-line edits). **No blocker.**
Checked: protocol `4384532f7` pushed 09:20:24, rows `eaf22fad8` 09:26:08 (GitHub's push log); `compare.py` re-run on the 192
rows prints `compare-2026-12-06.md` byte for byte; an independent re-derivation (linear and cubic in log bytes) agrees, cubic
moving every ratio up by at most 0.016; every arm monotone; chroma deviation 0 throughout; `bytes.py`'s settings match §1's
table and `ingest.py` `lossy_args` (less `--monochrome`); fixtures' limits carried; the page says it informs AV1 and does not
reopen it. Sources re-opened 2026-12-06 and found verbatim: PS3.5 §8.2.10, PS3.6 Table A-1 (no "AV1"), chromium.org, the AOM
licence, both Via LA rate tables, the Access Advance categories, the Android CDD H-0-6 and H-1-14, the WebKit post.
* **M1** §2 "the slower effort does not close either gap": for HEVC it nearly does (1.01, 1.02, 1.04; at Q 8 within the
  interpolation's own 0.007-0.013). Say HEVC is 1-6 % at the default effort and 1-4 %, near parity at Q 8, at the slower.
* **M2** the protocol was written by the session that ran it, with no prediction and no review before the run (queue-2026-11-24
  rule 2, CLAUDE.md §Measurement). Push order holds; label the cell so. Not a blocker: it informs, it decides nothing.
* **m1** §2's pooled table reads H.264 1.20 at slow Q 24; `compare.py` prints 1.21 (the text's 10-21 % is right).
* **m2** "noise ratio within 0.05 of AV1's": 0.058 at `uscine_crc3` default Q 24 (HEVC 1.02, AV1 1.08). Say 0.06.
* **m3** §4 "$0.30 or $0.20 a unit": the page ties them to sales regions R1 and R2; say so.
* Nits: fixed QP gives x264/x265 key frames a lower QP than P (x265's `--qp` text, quoted in `sources-2026-12-06.md`) while
  aomenc holds one q, so equal mean PSNR hides unequal key frames; no cell re-encoded here (no fixture data, no aomenc in this
  container); the row ran no gate, `scripts/comment_budget.sh` passes on both scripts.
Fixtures and limits: three grey liver clips of one scanner (21, 25, 28 frames, 552 x 421), no breast clip, bytes only.

**For the owner, in plain words.** The comparison holds up: re-running its sums on the saved results gives the same table, and
every quoted standard, licence and browser page says what the write-up says. AV1 is the smallest of the three at equal
picture quality on these three liver clips; H.264 clearly costs more (about 10 to 21 %). HEVC is closer than the page's
wording suggests: given more encoder time it is within 1 to 4 % of AV1, practically a tie at the quality the view uses. So
the choice between AV1 and HEVC rests on hardware and licences, not bytes: AV1 is free and decodes everywhere in software;
HEVC has a DICOM syntax and plays on iPhones older than the 15 Pro. The test was set up by the same session that ran it,
which is weaker than our rule asks, but it only informs a decision already made.
