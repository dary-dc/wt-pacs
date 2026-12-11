state: done
started: 2026-12-11 16:55 UTC
heartbeat: 2026-12-11 16:56 UTC
by: DYdzmJtK
outputs: this file (findings below); claude/dk-simplify 5addef0f7 (docs/lines/client.md, one dated line); nothing else changed, nothing built, run or timed
## Resume
2026-12-11 16:56 UTC: done. Nothing left. No blocker, so no fix row.
2026-12-11 16:55 UTC: claimed. Skipped in table order (queue-2026-12-09): H2-ARM-RUN-REVIEW, TCP-IDLE-CHECK-REVIEW, PHONE-ROUND-SITTING-RANKED-REVIEW, H2-ARM-EXT and the BBR reviews (needs not done), BBR-RATE-CAP-BUILD-REVIEW (its row blocked, not done); no row stalled (H2-ARM-RUN, BBR-FILTER-FIX, BBR-CUBIC-RANDOM heartbeats under 60 minutes).

## Result

Reviewed: DK-ONE-KIND-FIX, `claude/dk-simplify` `2b4e40335` (`docs/design/dk-simplify.md` §7) and `ea8de620b` (`docs/lines/client.md`),
as a diff against `d2ab3f1de` (DK-ONE-KIND), each finding read against `docs/queue/DK-ONE-KIND-REVIEW.md` §Result and the fixture tree
`claude/release-v0` `7c5d22c4a`. A session that wrote none of DK-ONE-KIND, its review or its fix. Labels: (D) derived from the text,
the code, `git` or arithmetic; nothing measured.

**Verdict: no blocker.** The diff touches those two files only (D, `git diff --stat`: +57 −4 on the page, +4 on the line doc); every
correction is a dated "*corrected 2026-12-11 after DK-ONE-KIND-REVIEW …*" note beside the text it corrects, the old text kept.

* **B1 closed (D).** The clause is quoted verbatim: `WIRE.md` lines 231-233 on `7c5d22c4a` read "the window alone gave the same asks,
  so the gain is the window's. A rerun beside an ask stream of its own kept the queue with the window as the candidate, its one fill
  cost +31 ms at 103/92 CoDel, the strict reading undecided on that host.", as the page now quotes it. §7.5's note and §7.9's
  owner paragraph both say the gain is the window's (ranked streams, in the release), the queue costs the fill (+45, +14, +31 ms),
  a jump tie to check and a fill cell. The two old sentences ("Ranked streams now do what the send window did there"; "a tie for
  jumps until …") stay as kept text, each followed by its correction; §7.9's says "the two claims above are wrong". A search of the
  page for *faster*, *tie for jumps*, *send window did* finds no other line telling the owner October predicts a faster jump.
* **B2 closed (D).** Re-made: −78 −51 −14 −14 = −157; +16 +15 +6 = +37; net −120. Client: −129 +31, net −98. §7.4's note, §7.8's note
  and §7.9's paragraph ("about 120 ... about 100 in the browser alone", 6b's ~95 the downloader alone) agree with it; the old
  "−60 to −80" (line 240), "about as much" (317) and "60 to 80 lines" (334) are kept text with a correction beside each.
* **m1-m4, n1, n2 (D):** each as the review states it, its citations copied unchanged; spot-checked on the fixture tree:
  `frame-session.ts:131` refuses a second ask, `FRAME_TIMEOUT_MS` 15 000 (`:9`); `--fill-resumes-after-asks` at `lab_levers.rs:37/:70/:100`.
  m1's check is added to §7.7, m3's branch count is the review's verbatim.
* **n (not a blocker):** the m1 and m2 notes each add a remedy the review did not write ("unless a run carries a timer of its own";
  "the sample has to skip, or subtract, a run outranked while it ran"), both labelled T. They follow from the findings and change no
  claim, so they are read as in scope.

**Fixtures and limits.** The page at `ea8de620b`, the diff from `d2ab3f1de`, the fixture tree `claude/release-v0` `7c5d22c4a`; the review's
line citations spot-checked, not all re-made; nothing built, run, timed or measured; no relay, browser, server, phone or lab host.

**For the owner, in plain words**: the corrections are right and complete. The page now says the batch-with-a-priority idea removes
about 120 lines across browser and server (about 100 in the browser), and that the October test does not promise faster jumps: the
speed-up there came from the send limit the release already has, and keeping the old batch running cost the batch time. The honest
expectation it now gives you is jumps about the same, fewer lines and one class of bug gone, with the batch's time to check, and
the server half can be measured with a switch that already exists. Nothing is decided: the wire change is still yours, after
that one measurement.
