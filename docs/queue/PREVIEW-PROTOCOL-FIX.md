state: done
started: 2026-12-02 17:06 UTC
heartbeat: 2026-12-02 17:10 UTC
by: Kt4tGB6b
outputs: claude/preview-vs-preview 2d9c2df5b (4cc935cff: docs/client/evidence/preview-vs-preview.md §5 timing model, §3, §11 Fix; docs/lines/client.md)
## Resume
Done. Nothing left. Next in the loop: PREVIEW-PROTOCOL-FIX-REVIEW (a session that wrote neither the protocol nor
this fix). PREVIEW-RUN stays held on FIT-SWITCH's PR and on that review.
## Result
1. B1 closed: §5 opens with one timing model per arm, time = C + RTT_meta + max(8 bytes / G, frames d), RTT_meta for
   level and exact; G_V 36 and G_R 45 Mbit/s (link-profiles.md §5, derived); each cell placed by its calibrated
   goodput, not its form. T3 keeps the decodes and the round trip; T4 re-derived in place: dbts_b1 viewable R / V
   0.50-0.63 on CLEAN (R faster), 1.17-1.19 on LTE and LOSS (V faster), no side between 36 and 45 (derived).
   Verdict rule 3 reads "T4 holds" cell by cell on that model.
2. Beyond the ask, each to make the model the right size: a lone first frame decodes on one decoder (D = 2d, 207 ms
   for V, theory); first bytes slow-start-bound at 38-40 ms RTT (quinn's 12 000 B window); V's groups fetch 16 frames
   for a 15-frame set (1.18, not 1.25); the view's goodput calibrated apart (FIT-SWITCH's LTE rows: view >= ~21
   against 12-17 Mbit/s for exact fills, derived). The model with one fitted unknown (k_V ~0.54 MB) lands within
   20-40 ms of FIT-SWITCH's measured LTE first-picture gap (111 ms).
3. B2 closed: viewable and exact over frames 0..w-1, w = memoryWindow of the exact series (56, 15, 54, 64, derived),
   the same on every arm, printed per load; a V load ends at viewable. On dbts_c1 the arms' own windows differ by
   28 % (the depth-cut view holds all 69 against 54), more than the 6-7 % the review priced on dbts_b1.
4. N1: LOSS on the three R cells and usb_cine only, whole pinned sets; 16 cells, about 2 h 30 min to 3 h (derived,
   rough). N2, N3, N4 applied.
5. Fixtures and limits (the protocol's): three DBT volumes of one dataset and one lossy-sourced 512 x 512 clip; only
   dbts_b1 about two times a phone screen; one 4-core container, SwiftShader, headless Chromium, a userspace relay, no
   phone, no radio. This fix ran nothing; every number is sourced, measured by the row named, derived or theory.

For the owner: the plan races two quick first pictures for a big slice on a small screen, a quarter-size exact
picture against a lossy full-size video frame. Its timing predictions had a slightly wrong line; now each delivery's
time is one simple formula: the larger of "bytes over the link's speed" and "frames times decode time", plus fixed
start costs. On this test machine the video frame stops being limited by decoding below about 36 Mbit/s, and the
quarter-size picture wins on the whole visible stack only above about 45; on fast links it should take half to
two-thirds the time, on slow ones about 18 % longer. Every arm is now timed on exactly the same frames. Owner
decision: none.
