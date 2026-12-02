state: done
started: 2026-12-02 10:26 UTC
heartbeat: 2026-12-02 10:30 UTC
by: n22EoBtj
outputs: claude/preview-vs-preview c80fac7d5, docs/client/evidence/preview-vs-preview.md §11 Review; docs/lines/client.md; PREVIEW-PROTOCOL-FIX and -FIX-REVIEW appended
## Resume
Done. Nothing left. The fix loop is PREVIEW-PROTOCOL-FIX, then -FIX-REVIEW (rows above CACHE-INV-DIGEST); PREVIEW-RUN
stays held on FIT-SWITCH's PR and now also waits for the fix's review.
## Result
1. Blind review of claude/preview-vs-preview 485ca5e80 against its brief; findings in the protocol's §11. Every brief
   ask is present; every (fixture, screen) shrink checked against FIXTURES.md and levelOn; T1, T2 match FIT-SWITCH's rows.
2. B1: T3 and T4 freeze an incomplete timing model. V turns wire-bound below G_V = 36 Mbit/s on this host, not 45
   (link-profiles.md §5, derived); LTE's 50 Mbit/s form sits above both lines and falls below only by FIT-SWITCH's
   measured ~12 Mbit/s goodput; T3 drops the decodes (d_V 103.6 ms, d_L ~6 ms theory) and level's extra round trip.
3. B2: viewable counts each delivery's own memory window; one frame more is a 6-7 % ratio shift. Pin frames 0..w-1
   from the exact series' metadata (w = 15 on dbts_b1, derived).
4. N1: LOSS whole-window fills on dbts_a1/c1 likely hit the 90 s cap; the cited plan.mjs trims LOSS to 8 frames; run
   nearer 3-4 h than 2 h (derived, rough). N2 branches of lab sources; N3 Q2's +3.5 dB an upper bound; N4 cite by name.
5. Fixtures and limits (the protocol's): three DBT volumes of one dataset and one lossy-sourced 512 x 512 clip; only
   dbts_b1 about two times a phone screen; one 4-core container, SwiftShader, headless Chromium, a userspace relay, no
   phone, no radio. This review ran nothing; every number is the protocol's or derived from its sources.

For the owner: the plan compares two ways to show a big slice quickly on a small screen: a quarter-size exact
picture (resolution preview) or a lossy full-size video frame (AV1 view). Its quality half is sound, and its trick of
scoring each picture twice, once as our painter shrinks it and once as an ideal shrink would, keeps the run from
blaming the preview for the painter. Its timing half predicted which wins on slower links with a slightly wrong
line: the view stops being limited by decoding below about 36 Mbit/s here, not 45, and the predictions ignored
decode times. Those predictions are frozen before the run, so a fix session corrects them first; the run is held on
FIT-SWITCH's PR anyway, so nothing is delayed. Owner decision: none.
