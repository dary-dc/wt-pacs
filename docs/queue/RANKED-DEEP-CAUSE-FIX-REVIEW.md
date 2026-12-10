state: done
started: 2026-12-10 19:22 UTC
heartbeat: 2026-12-10 19:23 UTC
by: wmgAnNeG
outputs: this file; `RANKED-DEEP-CAUSE-FIX-REVIEW/rederive.py` and `rederived.txt` (an independent re-derivation from `claude/ranked-deep-cause:lab/ranked-deep-cause/rows-1210.jsonl`); nothing pushed to `claude/ranked-deep-cause` (read at `eba62b178`); no merge (the brief names none)
## Resume
2026-12-10 19:23 UTC: done, no blocker. Nothing to resume.
2026-12-10 19:22 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; HOST-OUTAGE running, heartbeat 19:10; the rows above wait on HOST-OUTAGE; RANKED-DEEP-CAUSE-FIX done 19:01, by 7bg774aK; this session wrote none of RANKED-DEEP-CAUSE (bALc2e4x), its review (s5vCDyrL) or its fix).

## What was read

* The fix's one commit, `524756347..eba62b178` (dary-dc, 19:00:56 UTC): `docs/adr/stream-shape.md` (+36 −4) and
  `docs/lines/release.md` (+7 −1), nothing else. Every change is an inserted italic correction dated 2026-12-10 beside
  the old text, which is kept (`docs/adr/disk-access.md` §2's form). No code, no rows, no summary touched.
* Every number the corrections add re-derived from the 100 rows with a script of my own
  (`RANKED-DEEP-CAUSE-FIX-REVIEW/rederive.py`; delivered = `udp_tx_bytes` − `lost_bytes`, written = the server's
  frame bytes): AB delivered / written **0.686 [0.649–0.964] J1, 0.797 [0.716–0.943] J3**; written but not delivered
  **3.75 MB [0.43–4.19] J1, 3.04 MB [0.86–4.24] J3**; crossed (7.378 MB − not delivered) / 461 KB = **7.9 J1, 9.4 J3**;
  P, AA, A, AW 1.018–1.019 in all 80 visits; AB 16 frames begun in all 20 visits, every fill completed and every
  session ended; AB 8.179 MB on the wire against AW 9.935 (J1), 16 − 9 = 7 frames; P 14 frames 6.447 MB against
  6 MiB = 6.291 MB; AW 9 frames, P 14: 5 fewer. **All equal to the fix's text.**
* `scripts/check_links.py` on `eba62b178`: 4 302 links, 0 unresolved. A `git grep` for the contradicted phrasings on
  the branch: each remaining one (ADR lines 140 and 221–222, `release.md` 70 and 73) has its correction beside it.

## Findings

**B1: closed.** No sentence in the two files now says that every frame written ahead crosses without the Cubic scope
beside it; AB's reading is stated from the rows and labelled *derived*; "the stale frames cost only their own link
time" is corrected to "mostly stay out of the fill"; the dependence on how much had left quinn is labelled *theory*;
the stream-reset sentence says nothing shows a reset would remove A's cost. The verdict on A against P (98 %) is kept,
with its scope (read where every written byte crossed).
**m1 closed** (writes begun, logged before `write_all_chunks`; the bound column *theory*). **m2 closed** (read in
spirit, AW's 5 fewer frames named). **m3 closed** ((e) "not read"; the voids decided after round 0, 7 of 10, timings
only).

No new blocker. Minors, none of which changes a verdict:

* **n1**: "delivered / written 1.019 in all 80 visits" (ADR) — P and AA in J3 read **1.018** (min = max); "1.018–1.019"
  would be exact.
* **n2**: "not delivered" is written − delivered with QUIC's ~1.9 % overhead counted as delivered frame bytes, so the
  crossed frames are slightly overstated: overhead-corrected 7.5 J1 and 8.9 J3 against the text's 7.9 and 9.4
  (*derived*, `rederived.txt`). "About 8" and "about 9" still hold.
* **n3** (outside the fix's brief): `claude/work-ledger:docs/queue/RANKED-DEEP-CAUSE.md` §Result items 1 and 3 still say
  the frames written ahead "are all sent, wanted or not" and that `bbr` "removes its cost", with no correction line; a
  reader who stops at the status file gets the retracted claim. A one-line dated pointer to the ADR's correction there
  would close it.

## Result
1. **B1 closed**, reproduced: AB delivered / written 0.686 J1, 0.797 J3; 3.75 and 3.04 MB written but not delivered;
   about 8 and 9 of 16 frames' bytes crossed. Every number in the corrections equals an independent re-derivation.
2. **m1, m2, m3 closed** as the review asked; the old text kept beside each dated correction.
3. **Nothing else changed**: two doc files, one commit; no code, no rows, no summary; links 0 unresolved.
4. Minors n1 (1.018 in two cells), n2 (overhead makes "crossed" ~0.4 frame high), n3 (the original status file's Result
   uncorrected). No fix row: none is a blocker.
5. Fixtures and limits, as the row's: one DBT volume (`dbts_b1-q8-g8`, `dbts_b1`), DEEP18 only on the rig's userspace
   relay, one 4-vCPU container, headless Chromium, software decode, 42 of 100 visits voided for timing (bytes from all
   100). Nothing re-run here: rows only.
6. **For the owner, in plain prose.** The study found why one-stream-per-frame costs extra after a jump behind a deep
   queue: the server had already started two more of the old position's frames, and with the default congestion control
   those really cross the link (98 % of the extra bytes, *measured*). Its first write-up then said such frames always
   cross; the review showed that under `bbr` only about half of their bytes ever leave, because the frames the jump asked
   for overtake them. The fix rewrote those sentences, kept the old ones visible with a dated note, and labelled the
   "why" as theory. I re-computed every number from the raw rows and they match. Nothing to decide.
