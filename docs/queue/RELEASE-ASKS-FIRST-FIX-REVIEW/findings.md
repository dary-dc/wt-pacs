# RELEASE-ASKS-FIRST-FIX-REVIEW: findings on PR 473's fix

PR 473, `claude/release-asks-first` `370d55caa` (the `claude/eval-release` tip `8233112a7` merged in at `bd0aee356`),
read against RELEASE-ASKS-FIRST-FIX's brief and `docs/queue/RELEASE-ASKS-FIRST-REVIEW/findings.md` B1 and B2. The
reviewing session wrote none of PR 473, its fix or its reviews. It timed nothing.

## Verdict

**No blocker in the fix. The fix's verdict holds: by the pre-registered rule asks first fails, so PR 473 is not
merged into `claude/eval-release`** and stays a draft for a later queue. Nothing to fix, so no fix rows are appended.

## B1, read against the rows and the rule

* **Pre-registration before the rows** (commit order and row times). `6fb83e837`, 20:57:15 UTC, adds DEEP103 and
  DEEP18 to `run.mjs`, the A6 arm, and the ADR paragraph that fixes forms, arms, cells (J1, J3, F for A; "every cell
  of all five forms" for A6), predictions and the rule. The first deep row is stamped 21:02:09 UTC
  (`rows-1202-deep.jsonl`, field `t`), its last 21:17:33; the first A6 row 21:17:57, after the deep summary's commit
  `8a21dc322` (21:17:54) that triggered A6 by the rule.
* **No cell re-picked after the data.** The deep rows hold exactly DEEP103 and DEEP18 × P, AA, A × J1, J3, F (27 visits
  each, 162 in all); the A6 rows exactly the five forms × P, AA, A6 × J1, J3, F, X (36 visits each, 540). The forms
  are the review's (103 Mbit/s, 360 ms FIFO; 18 Mbit/s, 800 ms; 23 ms one way, 46 ms idle round trip; no random loss).
* **The summaries reproduce.** `node lab/asks-first/summary.mjs rows-1202-deep.jsonl` and `... rows-1202-a6.jsonl`
  give `summary-1202-deep.txt` and `summary-1202-a6.txt` byte for byte. Every ratio in the ADR's results table and in
  PR 473's §Fix matches them (A: DEEP103 J1 fill ×1.062, DEEP18 J1 ×1.071, J3 ×1.057; A6: ×1.120, ×1.064, ×1.100,
  ×1.080, ×1.097, ×1.067, ×1.066), as do the packet counts (DEEP18 J1 8 392 against 7 783; J3 10 509 against 9 908).
* **The rule was applied as written.** A measure is worse when its median ratio passes the noise tolerance (the
  larger of 30 ms, 5 % and |AA ÷ P − 1|), whatever the interval. Of the ten worse calls (three A, seven A6), four
  have intervals that include 1 (DEEP103 J1 fill A; CLEAN J1, J3 and DEEP103 J3 jump A6) and one touches it (DEEP103 F
  A6, [1.00–1.21]); the fix says so and counts them, as pre-registered. The verdict does not rest on them: **DEEP18's fill after a jump is worse in both arms with
  intervals clear of 1** (A ×1.071 [1.07–1.07], ×1.057 [1.05–1.06]; A6 ×1.120 [1.07–1.12], ×1.064 [1.06–1.07]), with
  AA within 0.3 % of P there. So the outcome, asks first out of this release, is firm on these rows.
* **The ADR names row 211's and row 180's numbers** in the pre-registration (+11 % at 103/360, +1.7 % at 18/800; ×1.05
  ask at 103/360), as the brief asked.
* **Predictions against outcome**, worth one line each in a later queue: the pre-registration predicted F a tie on
  both deep forms for A (held: ×0.97, ×1.00) and A6 failing CLEAN or LOSS's F (did not happen: CLEAN F and LOSS F tie;
  A6 failed DEEP103 F instead). The cost found is in the fill *after a jump*, which neither the theory of §9.7 nor
  the pre-registration predicted.

## B2

The five passages are dated in place at `aa3c2d68a`: `WIRE.md`'s banner line, §An ask during a fill (marked the
shared stream's to 2026-12-02, pointing to §Media streams), Candidate 2; `transport/transport-conclusions.md` *The
tree as it builds* and its flag list; `adr/telemetry-server-pipeline.md`'s summary fields. Closed. They describe
asks first as the product's shape, which is true on this branch only; since the branch does not merge, that is
consistent.

## Mutants

`git diff --stat 0db4c658f 370d55caa -- server/` is empty: `link.rs` and `server.rs` are unchanged since the first
review, whose mutants (asks at the fill's rank 3/3 fail, ranks swapped 3/3 fail) stand. Not re-run, as the brief
allows.

## Minor (not blocking)

* m1. PR 473's body still opens with the first timing's sections ("Nothing worse anywhere", and §For the owner's
  "Nothing else got slower"), which §Fix overturns lower down. A one-line banner at the top now says the PR is held
  out of this release (added by this review).
* m2. DEEP103 J3 kept 15 of 27 visits (12 voided by the relay's 1 ms guard), so its A ×0.89 "better" rests on about
  five visits an arm. The fix names the relay's edge at 103 Mbit/s; a later timing of DEEP103 wants a host whose
  relay holds that rate.
* m3. The extra packets after a jump at 18/800 (+7.8 %, both arms, the send window making no difference) are the
  open question that decides whether asks first can come back; the fix's reading (fill frames already handed to quinn
  go out on their own streams, then the re-ask asks for them again) is *untested*. A server-side count of frames sent
  twice per session would settle it without a link.

## Checks

* Gate: **full, green** on a fresh worktree of `370d55caa` (`GATE OK in 425 s`), `gate.txt` here. The decoders'
  rebuild read the base from `mirror.gcr.io` at the same digest after Docker Hub's 429 (local, reverted): "rebuilt to
  the committed bytes"; the three absence checks green. Skips are the gate's own: numpy, DICOM ingest, fetched
  stacks, lavapipe, nginx, Firefox.
* Fixtures and limits (the rows'): `dbts_b1-q8-g8` (23.2 MB) and `dbts_b1` (107.4 MB), one DBT volume, no
  ultrasound clip; F fills the view's window, about 7.5 MB, not the whole series; one 4-vCPU cloud container, headless
  Chromium, software decode; the userspace relay with its link models *assumed*, voiding 38 of 189 deep visits at
  103 Mbit/s; 9 Williams rounds a cell; no phone, Firefox, Safari or real link; the WebSocket path untouched.
