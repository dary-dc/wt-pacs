state: done
started: 2026-12-31 02:41 UTC
heartbeat: 2026-12-31 02:52 UTC
by: sRiefq1n
outputs: claude/work-ledger c7d1bd8a3f (held.py, outputs), efd95fdcc3 (page, correction line), 5cc48e150c (client line); no PR

## Resume

2026-12-31 02:50 UTC: page fixes pushed (efd95fdcc3). Next: check held.py outputs equal a rerun, line doc, ledger.py done
2026-12-31 02:45 UTC: held.py m1 + rerun pushed (c7d1bd8a3f). Next: page.md B1, m1-m4 in place with dated notes; the 9/8 correction line under LIST-MESSAGES-UNDER-OVERLOAD/page.md §3
2026-12-31 02:43 UTC: claimed; brief carries its plan. Next: held.py busy recovery from quiche's ACK decimation (m1), rerun 50000 gestures+opening / 2000 small over b2dc42c546 rows, then page.md B1, m2-m4 in place with dated notes, and the 9/8 line under LIST-MESSAGES-UNDER-OVERLOAD/page.md §3
2026-12-31 02:41 UTC: claimed. Next: the brief.

## Result

Done, theory and derived, no run: B1 and m1–m4 of `LIST-ON-A-LOSSY-UPLINK-REVIEW/findings.md` closed in place in `docs/queue/LIST-ON-A-LOSSY-UPLINK/page.md`, with a dated note (ledger `efd95fdcc3`).
m1: Chromium's ACK decimation read in quiche `55ace91a9` (every 10th packet after 100, or min(25 ms, 0.25 min_rtt)); `held.py`'s busy recovery is srtt + 2.5 ACK intervals at quinn's 1452-byte packets (14.5 ms on r40/r150, 2.8 on c725); rerun at 50 000 / 2 000 replays, seed 20261231, outputs pushed (`c7d1bd8a3f`) and equal to a second rerun. Moved: FLICK r150 12.1 → 12.7 %, NORMAL r40 1.3 → 2.0 %, RUN/TURN-CLOCK r150 1.0 → 2.0 %, holds about +11 ms on r40/r150; c725 within 1 ms.
B1: a per-gesture table, list against today against the stream per list, mean and tail at 1 and 3 %, c725 included; the Answer says "the same wait, more often on flicks and bursts"; the verdict is weighed against spec §9: inside by the mean at 1 % on every link (flicks +5 / +13 / +86 ms), outside by the tail (a whole frame about 4–7× as often on r40/r150; c725 18 % of flicks 0.55 s late vs 4 % 0.32 s) and by the mean at 3 % on c725 (+226 ms).
m2: Chromium's `web_transport_send_stream_options.idl` at `d2c5c62b4e` has no `waitUntilAvailable` (quoted TODO); the stream per list's page side handles the rejection, about 60 lines in all; wtransport 0.7.2's per-stream header task quoted. m3: dated correction line under `LIST-MESSAGES-UNDER-OVERLOAD/page.md` §3. m4: the ± is the replay's alone over 3–6 visits; opening PTOs are upper ends; 0.19 MB at r40 with w = 75 ms.
Fixtures and limits: kept rows `lab/want-message/rows/fixed-tip-*.jsonl` at `b2dc42c546` (dbts_b1, 2.1 MB frames, and SMALL; r40, r150, c725 emulated under `cubic-restart`); no loss on the uplink measured; quinn's packet size on the lab links not checked; the trial puts no loss on the uplink.
For the owner, in plain words: a lost list makes the newest wait as long as a lost ask does today, but a flick sends many more lists near its end, so on a lossy uplink a flick ends late several times as often as today; on average it is a few milliseconds, but on the fast cellular link with short frames about one flick in five ends half a second late at 1 % loss, against one in twenty-five today.
Owner decision: accept that slower tail on flicks and bursts over a lossy uplink and keep the list as built (the spec's §3 line proposed on the page), or have each list sent on its own stream ordered by its ID, which by the same model brings flicks and bursts back to about today's level.
