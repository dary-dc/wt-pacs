state: done
started: 2026-12-04 00:27 UTC
heartbeat: 2026-12-04 00:29 UTC
by: bpmQzkEc
outputs: claude/preview-vs-preview 7fc24f5ae (docs/client/evidence/preview-vs-preview.md §12 Re-review; docs/lines/client.md); no PR (none asked), nothing merged
## Resume
Done. Read at e86c5f5bc. Picked as the first due row: RELEASE-NEXT-FIX running (heartbeat 00:19), RELEASE-NEXT-FIX-REVIEW waiting on it, CLIP-RATE not before 02:00, PAIR-CHECK-PLACE and OPEN-FROM-LIST "after every row of the release" (two still open).
## Result
1. No blocker. B1 closed: verdict 3 applies §7.3's last branch, the only one reachable (rule 1 not met on dbts_c1 desktop, refuted nowhere; T4's branches need (1), rule 4 needs ties on all three R cells): the view where R would apply, until a phone. The two-shares rule is marked post hoc. §7, predictions.json and the rows untouched (the diff stays in §12, §12 Fix, the client line).
2. M1-M3 and N1, N3, N4 closed; every figure re-derived by this session's own script from rows.jsonl, quality.jsonl, predictions.json (derived): usb_cine first R/E 1.063 [1.044-1.077] LTE, 1.071 [1.018-1.123] LOSS, decided; 8-round LOSS dbts_c1 desktop viewable 3.52 [2.07-4.86]; prefixes ~35-36 Mbit/s; S 5.4 dB under R; G 86.65 > G_R 81.5.
3. Notes, text only: R1 the T1 line and the client line still say x0.88 on LTE (0.875); R2 "2.00 s" is 1.94 s, and the client line keeps the withdrawn "the view's goodput"; R3 the capped R loads' viewable is 22.2-23.1 s, not 17.9-23.9; R4 docs/client/design.md §Open does not yet carry the run (for the next row on the client's design).
4. Fixtures and limits: §12's (three DBT volumes of one dataset, one lossy-sourced 512x512 clip; one 4-core container, SwiftShader, a userspace relay, no phone, no radio, screens assumed). Nothing re-run or re-measured.

For the owner: the comparison of the two previews had written down in advance what it would advise for each outcome. The first write-up skipped that and proposed a new rule it spotted in the data; the fix put the pre-written advice back. This review checked that the fix did so correctly and recomputed every number from the raw rows. It holds: the half-size exact preview won the first picture on two of the three cases where it applies and tied on the third, which by the pre-written rule means keep the AV1 view there until a phone test says otherwise. The new rule (compare the sizes of the two previews) stays an idea to test next week. Three small number slips remain in the text, none changing a conclusion, and the client's design page has not yet absorbed this result. Nothing changes in the release: the view stays the default. Owner decisions: none.
