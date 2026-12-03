state: done
started: 2026-12-03 14:10 UTC
heartbeat: 2026-12-03 14:12 UTC
by: S6hYdVhh
outputs: claude/preview-vs-preview e86c5f5bc (docs/client/evidence/preview-vs-preview.md §12 corrected in place, §12 Fix; docs/lines/client.md); docs/queue/PREVIEW-RUN.md's dated correction below its plain words; no PR (none asked), nothing merged
## Resume
Done. Claimed 14:10:26, about 30 s before the 20-minute rest on PREVIEW-RUN-REVIEW's last commit (13:50:55) had run; no other row was due then (VIEW-FEEL not before 14:15). Next: PREVIEW-RUN-FIX-REVIEW (a session that wrote neither §12 nor its Review nor this fix).
## Result
1. B1 closed: §12 verdict 3 applies §7.3's last branch, "fails" read as not met (§7.1 defines only holds and refuted):
   V where R would apply, until a phone says otherwise. The other reading would leave §7 without a branch; said so.
   The by-fixture reading and the geometry-and-two-shares rule are marked post hoc, a hypothesis for next week.
2. M1: T3 not decided (both LOSS dbts_b1 cells tie on the predicted side). M2: where R falls back, R ÷ E first decides
   above 1 on usb_cine LTE x1.06 [1.04-1.08] and LOSS x1.07 [1.02-1.12]; one metadata round trip (viewer.js), named.
   M3: S is 5.4 dB lower in quality, its speed untested; "costs nothing" withdrawn.
3. N1: capped rounds' choice stated; on 8 rounds viewable 3.52 [2.07-4.86], first 1.20 tie; same verdicts. N2: 0.87;
   +4.7 to +7.3 dB; 38-53 % on the R cells; in-window PSNR 0.4-4.6 dB under. N3: ~35 Mbit/s, derived. N4: dbts_c1
   desktop CLEAN fails T4 by §7.3 (G 86.7 > G_R 81.5).
4. Each figure the Review gives was re-derived from rows.jsonl by this session's own script before it was written in
   (derived); all reproduce. Each change is marked "corrected by §12 Fix" with the old wording quoted.
5. §7, predictions.json and the rows untouched; nothing re-run. check_links: one unresolved path, at §11 Review line 352
   (lab/delivery/plan.mjs), there before this fix.
6. Fixtures and limits: §12's own (three DBT volumes of one dataset, one lossy-sourced 512x512 clip; one 4-core
   container, SwiftShader, a userspace relay, no phone, no radio; screens assumed). Nothing measured here.

For the owner: the run comparing the two previews had written down, before it started, what it would recommend in each
outcome. Its outcome was "the half-size exact preview wins the first picture on two of its three cells and ties on the
third", and for that the pre-written answer is: keep the AV1 view where the half-size preview would apply, until a phone
says otherwise. The write-up had instead proposed a new rule it noticed in the data (decide by comparing the two
previews' sizes); that idea stays, but labelled as found after the fact, to be tested properly next week. A few smaller
readings were corrected (one prediction was a tie, not wrong; a fallback costs one extra round trip; a stretched preview
is lower in quality but its speed was never measured). Nothing about the release changes: the view is the default.
Owner decisions: none.
