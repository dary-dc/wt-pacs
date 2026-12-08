state: done
started: 2026-12-08 22:52 UTC
heartbeat: 2026-12-08 22:55 UTC
by: BDz3Ay2C
outputs: this file (findings); docs/lines/codecs.md (one line). Reviewed: docs/design/view-decision-2026-12.md at claude/work-ledger 4a53bf47b. Nothing built, no PR.

## Resume

Done. Nothing to resume. Next: findings F1 to F4 go to the page's next touch (the coordinator's, or the row that next moves it); none is a blocker.

## How it was read

Blind: each number on the page re-read from the raw rows under `docs/phone-rows/raw/2026-12-08/` at `4a53bf47b`, not from the page
or from the sittings' files. Summaries were read and, where the page derives, recomputed from the rows by script (per-run CPU sums,
PSS start-to-peak, per-round fill and latency medians). The pre-registered rules were checked against their sources:
`claude/us-element:docs/design/us-element-exact.md` §5.5 (lines 451-468) and `claude/hardware-table:docs/decode/hardware.md` §21.2, §23.2, §23.4.
Which draw M's W arm used was read from the card (`run-card-2026-12.md`: "In M, S against W is the decoder **and** the draw (S draws
`copy`, W `frame`)"), so the page compares the player with the cheaper of W's two draws, which is the fair way round.

**Re-read and matching** (measured unless marked): cell 4 (L and V 1 184 of 1 184 exact, 1 of 3 504 late, decode medians 6.9, 5.5,
11.9, 3.8 ms, first decodes 63.9 and 65.3 against 13.7 and 9.2 ms); cell 5 (every paired median and A/A spread; the totals 18.1, 12.2,
5.0 ms a frame recomputed from the rows' `cpuS`, *derived*: 18.05, 12.17, 5.04; PSS growth 51.7, 58.0, 50.6 MiB); cell 6 (6 876 moves,
the three TM misreads, callback medians 26.7-28.6 and p90 78.1-127.1 ms, slow 77-91 %; the D reading at a 31.25 ms period, *derived*);
P (E420 0 dropped in 1 of 10, E400 in 0 of 10, loops 1 999-2 049 against 2 219 ms; every E400 open has a dav1d-worker thread and no
MediaCodec thread, every E420 open the reverse); F (99.7 against 100.0 ms, E - W +14.3, -16.1 to +97.5, A/A 50.6; the delay plant
137.8 - 14.3 = 123.5 ms); M (every paired median and spread; shown 2 785; W late 0-1); GPU (every count; `r8_420` 8 of 8 on every
path); cell 1 (the fits 5.25 + 1.75 ms/MP and their round intervals; software b 24.6-31.7; crossover 0.086 MP and 5.7 against 9.8 ms
at 0.23 MP, *derived*); cell 2 (every median, paired range, depth 698, 180, 660, 177, windows 64, 18, 64, 17, errors 2.70, 6.12, 2.70,
2.20; 1 600 software slices; 96 of 96); 2 at G 8 (every median and paired range, 700 levels, the G 8 over G 1 and fill ratios, *derived*);
the fixtures (charger or battery per cell, 30.8-38.6 °C) against the sittings' tables.

## Findings (no blocker)

* **F1, wording that overstates the memory gap.** M's `pssPeakMiB` (E 34.2, S 83.7, W 101.9) is each open's **growth** from its
  start to its peak, not its peak (row `seq 0`: (364 906 - 331 303) kB / 1 024 = 32.8 MiB). The page calls it "PSS peak", and the
  verdict and the owner's paragraph say the player uses "a third of the memory". The whole-Chrome peak, recomputed from the same rows
  (*derived*, median of 6): E 366.4, S 415.1, W 434.1 MiB, so the player's peak is about 84 % of W's. Correct to "a third of W's
  memory growth over the run (peak 366 against 434 MiB)". The verdict does not move: the cost clause fires on CPU alone (E - W
  -5.56 ms a frame against an A/A spread of 0.82), and the memory gap is still beyond the spread.
* **F2, a miscount.** "rate against x2 undecided (6 of 8 rounds below 2)": the rows give G 1 `full` `fill3` ratios by round
  (*derived*, median fps a round) 1.59, 1.97, 2.09, 1.94, 1.98, 1.95, 1.98, 1.95: **7 of 8** below 2. The reading stays undecided.
* **F3, a scope left out.** "one hardware decoder against three software is x1.9-2.2" holds at `full` only (1.91-2.16 by round,
  *derived*); at `crop` it is 1.47-1.62. Say `full`.
* **F4, a reading that is absent, not zero.** M's row for E says "0 late". The summary's `late` for E is `{"n": 0}`: the player
  reports dropped frames, and no late count exists for it. Say "late: not read (the player reports drops only)".

## A reading the page left open, done here

**G 8 over G 1, round by round** (*derived*: each round's median `output` at G 8 over the same round index's median at G 1; the two
sittings are 4 h apart, so the rounds are matched by index, not paired in time). `full`: hardware 4.78-5.36, software 4.21-5.04;
`crop`: hardware 4.57-5.19, software 3.34-4.46. Every round of every arm lies inside 3-6 x: §23.4's prediction is **held** round by
round, not only on the medians. G 8's `fill3` hardware over software by round: `full` 2.47-2.66, `crop` 1.96-2.24.

## Fixtures and limits

Read only, at the ledger's `4a53bf47b` for the page and the rows: no phone, no tool of the kit run. The rows are one S23 (Android 16,
Chrome 158.0.8127.107), three ultrasound clips (cost on `uscine_crc1` alone), one DBT volume (`dbts_b1`); this review claims nothing
past them. Not re-checked: the device logs (`logcat.txt.xz`) beyond `hwdbt_log.txt`'s counts, and the prior evidence the page cites
from other branches (BROWSER-DRAWN, `element-step.md`, `element-colour-match.md`) beyond the two rule sources above.

## Result

* No blocker: every number on the page re-reads from its rows, and both verdicts (W is not the ultrasound view on this evidence;
  the hardware DBT view passes every registered test but G 1's rate) follow from the pre-registered rules as quoted.
* F1: M's memory is growth over a run, not the peak; "a third of the memory" should read "a third of W's growth" (peak 366 against
  434 MiB, *derived*). F2: 7 of 8 rounds below x2, not 6. F3: x1.9-2.2 is `full` only (crop 1.47-1.62). F4: E's "0 late" is no reading.
* Done here: G 8 over G 1 holds round by round at both sizes (hardware 4.6-5.4 x, software 3.3-5.0 x, *derived*), closing the page's
  first open DBT item.
* Fixtures: documents and rows only; one S23, three clips (cost on one), one DBT volume.

**For the owner, in plain words.** I re-did the arithmetic of tonight's decision page from the phone's raw records, and it holds.
The video chip through our own code is exact but the costliest way to show an ultrasound clip on this phone, and the DBT chip is
several times faster. One thing reads stronger on the page than in the data: the browser's player does not use "a third of the
memory". It adds a third as much memory while playing (34 MB against 102 MB). The phone's total for Chrome is 366 MB against 434 MB,
so the player needs about 16 % less. The processor saving alone is enough to trigger the rule written beforehand, so the conclusion
stands. I also checked the DBT groups-of-8 result round by round, not just on its medians: it holds in every round.
