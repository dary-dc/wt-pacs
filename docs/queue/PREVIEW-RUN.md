state: done
started: 2026-12-03 08:46 UTC
heartbeat: 2026-12-03 11:50 UTC
by: HuiCjsAP
outputs: claude/preview-vs-preview f5d9e74c6 (docs/client/evidence/preview-vs-preview.md §10 amendments, §12 result; preview-run/ rows, calibration, predictions, summary, quality, guard, mutants; lab/resolution-preview/); no PR (none asked)
## Resume
Done. Review row PREVIEW-RUN-REVIEW appended. Nothing merged; the gate not run (lab code and docs only, no PR):
comment budget ok, the lab's two test files pass.
## Result
1. 512 counted loads (16 cells x 4 arms x 8 rounds, Williams order), predictions frozen from a calibration first; no
   load saturated the relay (peak 58 % of a core), 6 capped (LOSS dbts_c1 desktop exact fills), none errored.
2. dbts_b1 (phone and desktop): R ÷ V first 0.56 / 0.52 on CLEAN and 0.88 / 0.86 on LTE, decided; viewable 0.46 / 0.45
   on CLEAN, decided; ties on LTE and LOSS where V was predicted x2.5 and x1.6-1.9 faster.
3. dbts_c1 desktop: ties on CLEAN; V fills the pinned set x1.87 (LTE) and x3.23 (LOSS) faster. R ÷ E exact ties everywhere.
4. Quality: V 8-10 dB closer to the whole frame under the painter (55.6 vs 46.1 dB on dbts_b1), more under an area
   filter; Q1, Q2, T1, T5, T6 hold; Q3, Q4, Q5, T3 refuted; T4 fails on dbts_b1 below G_V (R's prefixes got ~27 Mbit/s,
   the model used the exact fill's 11).
5. Verdict (§7): rule 1 holds on 2 of 3 R cells, ties on the third: not met as written, refuted nowhere. Candidate for
   later: geometry and the two shares (theory). The release's default stays view.
6. Amendments before any counted row (§10): viewable read as held in any form via the worker's metrics; dbts_c1's set 48
   (the view holds 48, not 69); the guard once a run. The guard failed 3 checks on forms this run does not use.
7. Fixtures and limits: three DBT volumes of one dataset, one lossy-sourced 512x512 clip; one volume about 2x a phone;
   one 4-core container, SwiftShader, headless Chromium 158, a userspace relay, no phone, no radio; screens assumed.

For the owner: the resolution preview sends first a half-size but exact copy of each slice (about a quarter of its
bytes), the AV1 view a full-size lossy copy. On the largest volume the half-size copy reached the screen about twice as
fast on a fast link and somewhat faster on a mobile-like one, and was never slower; on a lossy link they tied. On a
smaller volume whose view is unusually small (9 % of the exact bytes against the level's 27 %), the view filled two to
three times faster on slow links. The view also looks closer to the final frame: about 9 dB, because half-size drops
detail the screen can still show, and a better painter would not close that gap. So which preview wins depends on how
the two sizes compare, not on screen geometry alone; that is the rule worth testing on a phone later. The view
stays the default. Owner decisions: none.

Corrected 2026-12-03 (PREVIEW-RUN-FIX, `preview-vs-preview.md` §12 Fix): the run's own rule, written before it, says that
when the half-size preview does not win its first picture on all three cells where it applies, the advice is the AV1 view
there until a phone says otherwise; it won on two and tied on the third, so the advice is **the view**. "Which preview wins
depends on how the two sizes compare" is an idea found after seeing these rows (from two volumes), to be tested on a phone
next week, not this run's verdict. Also: on a lossy link the first pictures tied without either side decided (not refuted);
where the half-size preview does not apply the page costs one round trip more than asking for the exact series directly
(×1.06–1.07 on the clip, measured); R's prefixes got ~35 Mbit/s, not ~27; and "no stretching costs nothing" is withdrawn:
a stretched level 2 is 5.4 dB lower in quality, its speed was never timed.
