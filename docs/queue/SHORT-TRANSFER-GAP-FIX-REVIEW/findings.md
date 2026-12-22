# SHORT-TRANSFER-GAP-FIX-REVIEW: findings (2026-12-22, blind; this session wrote none of the work)

Reviewed: `claude/short-transfer-gap` at `112f620d0` (draft PR 610 into `claude/release-v0`) against
`3f531a58c`, the brief (`docs/queue-measure-2026-12-22.md` §SHORT-TRANSFER-GAP-FIX), §Reviews and
`docs/queue/SHORT-TRANSFER-GAP-REVIEW/findings.md`.

## Checked and holding

* **Pre-registered before its rows.** Stage 4's section and the S0 harness (`run.mjs`, `page/index.html`) are commit
  `19b26a075`, pushed 02:20:02 UTC (GitHub's activity API); the first stage-4 row (round 0, dropped) ends 02:20:11.962.
  The section's text (page lines 91-123) is unchanged after `19b26a075`: every later hunk is at line 127 or below. The
  three-check pilot before the section is stated and the predictions are labelled not blind.
* **Rows are what the section says.** 105 rows = 21 rounds x 5 arms (W, S, S0, WP, WIP); one void (S0, round 19: no
  Resource Timing entry, as the page says). Every valid S0 row is a fresh connection: handshake 123.5-126.4 ms (one
  round trip through the relay), `h3`, 472 941 B.
* **Numbers recompute.** `read.py` over `rows/stage4-2026-12-22.jsonl` gives every stage-4 figure to the printed digit:
  S0/W-1 -5.4 % [-5.7, -5.2]; S0/WP-1 -0.5 % [-0.5, -0.3]; S/S0-1 -13.2 %; WIP/S0-1 -14.0 %; S/W-1 -17.9 % [-18.1, -17.8];
  WP/W-1 -5.0 %; medians W 789, S 647, S0 746, WP 749, WIP 641; frame 0 S 245, S0 244, W 512, WP 490. Unrounded, S0/WP-1's
  interval [-0.547, -0.321] reaches inside stage 1's m = 0.495 %, so "ties by the rule" holds (its median, -0.521 %,
  lies just outside m; the rule reads the interval). Every stage-4 prediction holds.
* **B1 closed.** The verdict, the plain words, the frame-0 sentence (the real path's tie now "says nothing" on warmth),
  `docs/transport/design.md`'s line and `docs/lines/transport.md` are restated on S0 and corrected in place with dated
  marks; the "16 kB start of nginx's" reading is retracted where it stood. Claims stay inside the namespace rig.
* **m1 closed** (WB 168 ms refutes the prediction; WP 490, 21 ms sooner). **m2 closed** ("size, not its shape").
* **Nothing else changed.** `3f531a58c..112f620d0` touches the page, stage 4's rows and traced files, the S0 arm in
  `run.mjs` and `page/index.html` (needed for the arm, committed with the section), and the two lines.
  Comment budget, `check_links.py` (3 unresolved, pre-existing, none here), personal paths, lab-absent and
  `node --check run.mjs` pass in this container. `gate.sh --quick --no-browser` stops at prerequisites (no WASM pkg),
  as it did for the fix (log beside this file); no CI check run is recorded on `112f620d0`.

## Minor (none blocks)

* **m1** `bursts-cold.txt` splits S0's last round in two (564:12, 609:93); the page's "six round-trip bursts ... and
  105 kB over the last" is that pair summed: say so, or "six round trips".
* **m2** The cold rig's extra nginx server block (TCP 4439, no `Alt-Svc`) is prose only; the rig was lost with its
  container. A committed config would let a rerun build the same S0.
* **m3** `design.md`'s "The 17.9 % first measured was nginx's connection warmed by its page" reads as all 17.9 % being
  warm-up; 13.2 of it is (S/S0), the rest pacing. The plain words' "a browser loading a page and then its images from
  the same server gets that for free" is theory, unlabelled.

Not redone: the S0 mutant (page from S's origin voids the check) needs the rig rebuilt; the rows show it would not have
mattered (every valid S0 handshake is one round trip).

Ready to merge: `claude/short-transfer-gap`, `112f620d0` (PR 610; this row does not merge).
