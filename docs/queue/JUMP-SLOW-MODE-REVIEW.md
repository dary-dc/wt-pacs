state: done
started: 2026-12-22 19:51 UTC
heartbeat: 2026-12-22 19:57 UTC
by: BXnpdJWn
outputs: claude/jump-slow-mode, 9e9b5ee4e, PR 661 (ready to merge, not merged); findings docs/queue/JUMP-SLOW-MODE-REVIEW/findings.md

## Resume

2026-12-22 19:53 UTC: 19:58 review in progress on claude/jump-slow-mode 9e9b5ee4e: page pushed before rows verified, summaries recomputed; next: budget/links checks, findings, result
2026-12-22 19:51 UTC: claimed. Next: the brief.

## Result

Done. Ready to merge: claude/jump-slow-mode, 9e9b5ee4e (PR 661, draft, into claude/release-v0; not merged; release tip 524e57ed0 is its base, no conflict).
Blind review: the page was pushed at 18:48:52 before the first counted visit (18:54:22) and the rig did not change after it; the rows match the page; every median, slow share, overflow count, drop time and fill range was recomputed by a separate script and agrees.
Diagnosis holds (M, 24 visits): every slow jump's session started dropping 0.79–0.85 s into the fill, no fast one dropped at all; frame 49 arrived ~0.5 s late, decode and paint added ~90 ms.
Arms hold (M, 160 visits): cubic-restart 0/8 slow jumps against bbr's 8/15 (Fisher one-sided p 0.013, derived here), no cell worse.
No blocker. Minor m1–m5 (a miscount 6 → 7 of 11, "within 40 ms" → 110 ms, drops pause while idle, one design.md clause measured on 24 not 80 visits, one derived floor labelled M), with replacement text: docs/queue/JUMP-SLOW-MODE-REVIEW/findings.md.
No test to mutate: no product code changed. Checks: comment budget, links (base's 3), personal paths, lab absence ok; client and server gate steps not run (untouched).
Fixtures: one series dbts_b1-q8-g8, one lossless relay link (20 Mbit/s, 40 ms, 170-packet queue), one 4-vCPU container, headless Chromium.
In plain words: the finding stands — the far jump's occasional double wait comes from the server's BBR sending flooding this test link, not from the viewer; the old setting avoided it here.
Owner: T1, whether to switch the server's default back to cubic-restart; this test has no random loss, where BBR wins.
