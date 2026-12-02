state: done
started: 2026-12-02 17:47 UTC
heartbeat: 2026-12-02 17:51 UTC
by: qXiKMRTB
outputs: claude/preview-vs-preview 2aa3c9f3a (docs/client/evidence/preview-vs-preview.md §11 Re-review; docs/lines/client.md)
## Resume
Done. Nothing left. No blocker, so no fix rows appended. PREVIEW-RUN's protocol need is met; it stays held on
FIT-SWITCH's PR (still unopened at 17:55 UTC: no PR with head claude/fit-switch).
## Result
1. Re-review of claude/preview-vs-preview 2d9c2df5b against the fix's brief and its sources (link-profiles.md §5,
   client/README.md §Deliveries and controller.js memoryWindow on claude/fit-switch, delivery-comparison.md §A3,
   session-cost.md §3 T1). No blocker.
2. B1 closed: G_V 35.8 and G_R 45.0 Mbit/s, T4 (CLEAN 0.50-0.63; LTE, LOSS 1.17-1.19), T3's 97/195 KB margins and
   the slow start's rounds all re-derived as written; against FIT-SWITCH's measured rows the view's CLEAN fill is the
   decode bound plus C 0.3-0.4 s, the goodputs 12.5-17 (exact) and >= 21 (view) Mbit/s, k_V 0.544 MB reproduces.
3. B2 closed: memoryWindow gives 15, 54, 56, 64 on the exact series, the same set on every arm. N1-N4 applied.
4. Notes for predict.mjs (derived): R1 each R cell on its own lines; dbts_c1 desktop's are G_V ~25, G_R ~77 Mbit/s
   (K2's c1 decodes, its 6.24 MB depth-cut view), so CLEAN is a near call (R/V viewable 0.83-0.91) and LTE/LOSS
   read 2.5-3.7, not b1's 1.18. R2 V's viewable decode is 16 d_V (two groups of 8), not 15 (G_R 42 or G_V 38; no
   planned cell moves). R3 T3 is printed with one G; with the view's own G' as on LTE, LOSS's first-picture side can
   flip to V; calibration decides.
5. Fixtures and limits (the protocol's): three DBT volumes of one dataset, one lossy-sourced 512 x 512 clip; only
   dbts_b1 about two times a phone screen; one 4-core container, SwiftShader, headless Chromium, a userspace relay,
   no phone, no radio. This review ran nothing; docs only, the gate not run.

For the owner: the fix rewrote the plan's timing forecasts as one simple formula per delivery, and they check out:
redoing the arithmetic from the sources gives the same numbers, and the formula reproduces the quick test already
run on this machine. Three remarks for whoever runs it. The second big volume (dbts_c1 on a desktop) has its own
break-even speeds: its lossy view is very small (9 % of the bytes), so on slower links the view should win there by
about three times, and on the fast test link the two should be close. The view finishes a visible stack after its
two groups of 8 frames are decoded, which shifts one break-even slightly without changing any forecast. And on the
lossy link, which first picture wins depends on whether the view gets more throughput than the exact frames, as it
did on the LTE test; the run's calibration measures that before the forecasts are frozen. Owner decision: none.
