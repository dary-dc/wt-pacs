state: done
started: 2026-12-23 17:12 UTC
heartbeat: 2026-12-23 17:20 UTC
by: RdRKnokS
outputs: claude/one-connection-trial, b3c5bd4cd, PR 747

## Resume

2026-12-23 17:19 UTC: page done at b3c5bd4cd (B1, M1, m1, m2, design.md, line doc); next: size step on merged tree onto claude/exact-pauses-fill, comment budget n/a (docs only), PR 747 note, done
2026-12-23 17:18 UTC: B1 written (afd272cc0): §1 the send, §2 the serial send's terms, §3, §4; next: §5 readings and M1 (LTE rounds), m2, design.md line, line doc, gate size step
2026-12-23 17:13 UTC: claimed; reading link.rs/planner.rs for B1 at claude/one-connection-trial d9e6158a4; next: §Under the new goal edited in place
2026-12-23 17:12 UTC: claimed. Next: the brief.

## Result

Theory only, nothing built or run: `docs/client/evidence/one-connection-for-both-series.md` §Under the new goal on `claude/one-connection-trial` at `b3c5bd4cd` (PR 747, body updated), corrected in place.
* **B1**: option (a). E takes an ask's write out of the session's loop (§1 *the send*, about 6 lines, its test named for the build row). §2 gives the serial send's two terms: a fill frame's blocked write, at most 41, 74, 184, 205 ms; the exact frame's write, +0.09 to +0.84 s without the change. All derived from 461 127 B and 2 113 277 B over the forms' rates.
* **The window premise, read from rows.** On C's one session, 7.38 to 9.70 MB of fill had begun before the exact ask (measured). After what is acknowledged by the press, the 10 MB send window still has room for the exact frame on every form (derived from quinn-proto 0.11.19's `write_limit`, quoted), with 0.17 MB to spare on the worst row. Both terms are predicted 0 on the trial's cells. Chromium's connection credit was not read; that is the pilot's first reading. §3's J1 row, §4's predictions and a "premise" fallback are corrected.
* **M1**: the pilot looks for the cause of the LTE voids. Its keep rates set LTE's cap so that 8 paired kept rounds are expected (96 rounds at the last run's rates, derived). A cap above 96 means LTE is not decided, and this is said before the count.
* **m1**: E's shared 256 MiB memory cache is named as a cost, with a one-line alternative. **m2**: §5 says the trial waits on this review.
* `docs/client/design.md`'s E line is updated. The transport line doc stays within 12 288 bytes on the tree merged onto `claude/exact-pauses-fill`; the links there have 3 unresolved, all in files this branch does not touch.
Fixtures: `dbts_b1`, one container, the link relay, headless Chromium; not a phone.
For the owner: the review was right that the server hands over one picture at a time, so a jump could queue behind the lossless picture. The design now lets the server start a later request while it is still handing over the lossless one, a few lines. The recorded runs also show the server's buffer had room for the lossless picture at once on all four test links, so the trial is expected to see no delay from this. Its first check reads that before anything is counted.
