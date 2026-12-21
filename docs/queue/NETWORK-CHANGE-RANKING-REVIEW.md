state: done
started: 2026-12-21 20:22 UTC
heartbeat: 2026-12-21 20:28 UTC
by: AGz5MH9p
outputs: findings docs/queue/NETWORK-CHANGE-RANKING-REVIEW/findings.md on claude/work-ledger; fix rows appended; PR 594 not merged

## Plan

Decided by the row: a blind review of `docs/transport/evidence/network-change-ranking.md` (`claude/network-change-ranking`
e25edf82a, PR 594) against NETWORK-CHANGE-RANKING's brief and plan; findings in `docs/queue/NETWORK-CHANGE-RANKING-REVIEW/findings.md`; nothing merged.
1. Re-fetch S1-S8 (arXiv, RFC, Android, Apple, 3GPP; S3 and S8 by any open copy) and compare every quote verbatim.
2. Trace each number to its source; redo every derivation (rates per day/hour, 243 days, the cost-an-hour table).
3. Check each wait against `network-change.md` §4 on `claude/network-change-theory` and the files it names.
4. Re-derive the ranking from the checked numbers; check labels (source/derived/measured/theory/no source) and the brief's deliverables.
5. Classify blocker / major / minor / nit; a blocker appends -FIX and -FIX-REVIEW rows to the queue file.
Checked by: each finding cites the source text or file:line.

## Resume

2026-12-21 20:25 UTC: S1, S2 re-fetched, quotes verbatim; S1 Table 2: to 2G <0.001%, smartphones 94.12% of HOs; S2: 70.8% of failures <30 s (omitted); S3 PDF 403 here too. Next: S4-S8, derivations, waits vs network-change.md §4, findings.md
2026-12-21 20:22 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21 20:57 UTC: blind review of `docs/transport/evidence/network-change-ranking.md` at `e25edf82a` (draft PR 594); findings in `docs/queue/NETWORK-CHANGE-RANKING-REVIEW/findings.md`; fix rows appended; not merged.
Held: S1, S2, S4, S5, S6, S7 re-fetched and every quote verbatim; all arithmetic redone; every wait matches network-change.md §4; the brief's deliverables present.
**B1**: rank 3 (a cellular outage) is given as S2's mean, 188 s; the same paragraph of S2 says the distribution is "highly skewed—while 70.8% cellular failures last for less than 30 seconds", the long ones "in remote regions". "Minutes long" (answer, plain words) and the 1.6 s-an-hour cost describe the tail.
**B2**: ranks 1 and 2 rest on S3's 2.53 switches an hour, a search excerpt; the PDF refused this session too (403), so it is still unread and not quoted verbatim.
**M1**: rank 5's >3.8 s tail is 2G's, which is under 0.001% of handovers (S1 Table 2); 3G's 95th is 1087 ms, so the "3 s stall" case there has no source. **M2**: "past 30 s of silence the session ends" is contradicted by `docs/adr/transport-idle-sessions.md` (Chromium pings every 15 s; a session survived 180 s of silence, measured).
Minor m1–m3 (the smartphone share read off the wrong 94%; address kept only while suspended; two carrier rows merged), nits n1–n3.
Re-derived ranking: the order holds (Wi-Fi lost, Wi-Fi joined, outage, cell to cell); rank 3's numbers and reason, and ranks 1, 2 and 5's numbers, do not.
In plain words: the ranking's order is right, but the outage row describes the rare multi-hour failures as if typical. Most of them end within 30 seconds, which is exactly when the client should hold on rather than reconnect. The once-an-hour Wi-Fi figure is still from a paper no session could open.
Owner: S3 (CNSM 2016, doi 10.1109/CNSM.2016.7818434) can be opened from a browser; a copy in the repo would close B2.
