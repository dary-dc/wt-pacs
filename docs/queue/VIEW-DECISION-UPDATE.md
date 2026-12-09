state: done
started: 2026-12-09 01:52 UTC
heartbeat: 2026-12-09 01:54 UTC
by: KdCZf5Ak
outputs: claude/work-ledger: docs/design/view-decision-2026-12.md at 92373f3d2 (updated in place, dated); docs/lines/codecs.md (one line). Nothing built, no PR.
## Resume

Done. Nothing to resume. Next: VIEW-DECISION-UPDATE-REVIEW (another session; blind, the new numbers re-read from the rows).

## How it was done

The new numbers were read from `docs/phone-rows/raw/2026-12-08/sitting-3/cell-5-copies-uscine_crc{2,3}/copies/` (`copies.json` for
the paired medians, spreads, counts and PSS; `rows.jsonl` for the totals, each run's `cpuS` at `at: end` of the `cine` pass summed and
divided by 2 880 frames, the median of 6 runs, *derived*). The same script on `uscine_crc1` gives 18.04, 12.16, 5.04 (the page's 18.1,
12.2, 5.0; the review's 18.05, 12.17, 5.04). `mutate=draw` PASS and the conditions are from `docs/queue/PHONE-ROUND-SITTING-3.md`.

## Result

* **Cell 5 holds on all three clips** (measured, paired within rounds; A/A spread in brackets), `uscine_crc2` then `uscine_crc3`:
  copy - software +13.01 (0.23), +13.19 (0.15); frame - software +7.30 (1.31), +7.30 (0.15); frame - copy -5.69 (1.31), -5.89 (0.15)
  ms a frame, each beyond its spread. Totals (*derived*): copy 18.2, 18.2; frame 12.4, 12.4; software 5.1, 5.1 ms a frame, against
  `uscine_crc1`'s 18.0, 12.2, 5.0. Exact 25 of 25 and 28 of 28 check frames on every arm; late copy 6 and 12, frame 0, software 0.
* So the page's provisional clause is lifted for the incumbent against W: W is the costliest of the three on every clip. The player
  (cell M) ran on `uscine_crc1` only, so A against the incumbent stays one clip's reading, and protocol C still decides it.
* Folded in from VIEW-DECISION-PAGE-REVIEW: F1 (M's memory is growth; Chrome's peak 366 against 434 MiB, about 16 % less), F2 (7 of 8
  rounds below x2), F3 (x1.9-2.2 at `full` only), F4 (the player's late count not read), and G 8 over G 1 round by round (closes that
  open item). Colour cells C1-C3 marked out (the owner, 12-08: the flag stays off).
* Fixtures and limits: one S23 (Android 16, Chrome 158.0.8127.107) on the laptop's USB charge, brightness 1, 31.1-33.2 degrees C;
  three clips 552 x 421 (21, 25, 28 frames), 8-bit, one form pair each; 3 rounds a clip; the laptop's load 3.79 during `uscine_crc3`
  (it serves the forms; no cell times it). No breast cine, no second phone, no energy reading.

**For the owner, in plain words.** Last night's phone sitting repeated the cost test on the two other ultrasound clips. They give
the same answer almost to the tenth of a millisecond: decoding in software and drawing with our own code costs the phone about 5 ms
of processor a frame, while asking the video chip and drawing its frames costs 12 to 18 ms. So "the chip through our own code is the
most expensive way" is now true on all three clips, not one. The browser's own player was measured on only one clip, so whether it or
today's software path should be the ultrasound view is still the open question the third protocol answers. I also corrected the
memory wording the review flagged: the player adds a third as much memory while playing, but Chrome's total is only about 16 % lower.
Nothing for you to decide from this update.
