state: done
started: 2026-12-02 09:26 UTC
heartbeat: 2026-12-02 09:32 UTC
by: PfxWFRjJ
outputs: claude/preview-vs-preview 485ca5e80 (on claude/fit-switch 8a95e52c1), docs/client/evidence/preview-vs-preview.md
## Resume
Done. Nothing left. PREVIEW-PROTOCOL-REVIEW (already a row) reviews it; PREVIEW-RUN needs FIT-SWITCH's PR merged, and
that PR is still unopened (FIT-SWITCH is blocked on an owner action).
## Result
1. Protocol only, nothing run: `docs/client/evidence/preview-vs-preview.md` on claude/preview-vs-preview 485ca5e80
   (based on claude/fit-switch 8a95e52c1, which PREVIEW-RUN needs); line doc `docs/lines/client.md` updated.
2. Arms V, V' (A/A), E, R by `?delivery=`; S (a lower level stretched, desktop) theory and lab quality only.
   Fixtures dbts_a1, b1, c1, usb_cine; phone 1080 x 2100, desktop 1920 x 1080. R applies on three cells only
   (b1 both screens, c1 desktop; derived from shrink >= 2).
3. Timed: CLEAN, LTE, LOSS through link_impair.py; Williams square of 4, 8 rounds, 18 cells (~2 h, derived); clocks
   first, viewable (new: every window frame painted once), exact, bytes; calibration before any counted row.
4. Quality offline: PSNR (all-sample and in-window), SSIM, MS-SSIM, e_N/sigma, each arm under two placements: P the
   painter as built (bilinear, no mipmaps) and M area-averaged, to separate the painter's aliasing.
5. Predictions: Q1 retrodicts FIT-SWITCH (46.1 dB, 2.67); Q2 V beats R under P by >= 4 dB (theory); Q4 most of
   R's gap is the painter's; T1 R first <= 0.85 x V on CLEAN; T4 V shows the whole window ~1.25x sooner on LTE and
   LOSS (derived: bytes shares 0.216 vs 0.271), the rule's weak point.
6. The rule weighed against six alternatives; recommended for next week if T4 holds: R by geometry and link
   (G >= l*b/d_V: 45 Mbit/s on the cloud host, 97 on the round's phone, derived). Verdict rule written before the run.
7. Fixtures and limits: three DBT volumes of one dataset, one lossy-sourced 512 x 512 clip; one level built; one
   4-core container, SwiftShader, headless Chromium; relay forms, no radio, no phone; screens assumed; no reader.

For the owner: the resolution preview sends a slice at the screen's size, exact at that size; the AV1 view sends a
lossy full-size slice in fewer bytes. The run times which shows first and which shows the whole window first, and
scores each against the exact slice as our painter shrinks it and as an ideal shrink would, because our painter
skips samples when shrinking and that alone can make the exact-at-size preview look worse. Theory says the preview
wins on fast links and the view on slow ones, so the "two times the screen" rule, which looks only at size, likely
wants the link too. Owner decision: none; owner action carried from FIT-SWITCH: open its PR, which PREVIEW-RUN needs.
