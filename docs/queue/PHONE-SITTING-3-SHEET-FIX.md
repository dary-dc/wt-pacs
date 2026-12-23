state: done
started: 2026-12-23 13:43 UTC
heartbeat: 2026-12-23 13:46 UTC
by: E9vAogAi
outputs: claude/work-ledger docs/queue/PHONE-SITTING-3-SHEET/page.md at b31a30905; rows appended ca46a260d; coordination line 911ecd46d

## Resume

2026-12-23 13:45 UTC: page corrected (B1,B2,M1,m1-m4) and PHONE-ROWS-READER + review appended, pushed at ca46a260d; next: line doc, then ledger.py done
2026-12-23 13:43 UTC: claimed. Next: the brief.

## Result

`docs/queue/PHONE-SITTING-3-SHEET/page.md` corrected in place (ledger b31a30905), with a dated note listing each change. Nothing run.
B1: the 1.6–2.7 s is now labelled the lab page's (`network-change.md` l. 144) and is no longer given as a reader's wait. In its place, what the viewer showed on 12-22 (read.md §1): *nearby* 16–21 ms, none unpainted; *on demand* frame 16 unpainted, a second wait of 514–920 ms. Scope: one phone, reading pace, and a series most likely all held before the loss (§2 a). H's 0.1–0.5 s gain applies only to a fill in flight (*theory*). Re-weighed: D moves to third and H to fourth. The owner's paragraph now matches.
B2: D step 3 runs §23.2 "on battery": the cable out, adb over Wi-Fi as §24.4 does it, `dumpsys battery` status 3 before and after. If `adb reverse` is not served over Wi-Fi, the step is not run, not even on the charger.
M1: N's *Owed* line now says the reader is missing (*read*: `phone.py` writes `rounds.jsonl` and `rows/…tsv`). It names PHONE-ROWS-READER and PHONE-ROWS-READER-REVIEW, appended to the queue file (ca46a260d).
m1: R 0.5 GB; six sittings 6.54, all 13.6, with reruns 18.8, 5.7 under 24.5 (*derived*, recomputed). m2: H 75–100 min (total still 7–8 h). m3: `&preset=` per preset (`presets.js` read). m4: one line on where Q31, N45, C12, C49, R1, R2 and R13 wait.
For the owner: the sheet no longer says readers wait 1.6–2.7 s when Wi-Fi drops. On your phone, the viewer's default did not wait, likely because the series was already loaded. So the decode evening now comes before the HTTP/3 one. The decode test runs off the cable, as its protocol asks. The native-app evening needs a small reader tool first, and that is now its own row.
