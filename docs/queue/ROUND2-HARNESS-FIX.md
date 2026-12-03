state: done
started: 2026-12-03 09:07 UTC
heartbeat: 2026-12-03 09:25 UTC
by: DcqBAxqL
outputs: claude/phone-run-2 e0bbc275b (the fix, test first), 8cf368370 (the re-read, docs)
## Resume
Done. Nothing left.
## Result
1. Cause (*derived*, round.py and beacon.js): `firstPicture.ms` was `performance.now()`, whose origin is the navigation
   that began at `/next`; after a relaunch `round.py` holds `/next` for the gap before its 302, so the hold counted.
2. Fix (claude/phone-run-2 e0bbc275b, test first: the new test read 10 600 for 600 before the fix): `round_read.py`
   times the first picture as round 1 did, its record's `at` less the load's first record's (the wake lock at script
   start), the first label when no firstPicture exists; `beacon.js` drops `ms`; the headless plan check follows.
   Four mutants of the read (origin max, picture max, no label fallback, `ms` preferred) each fail the tests.
3. Round 2 re-read (8cf368370, `docs/phone-rows/raw/2026-12-01/read-first-picture.txt`; rows *measured*, read
   *derived*): phone cell 3 first picture 638.2 ms, worker - page +0.8 [-12.7, 18.9], SDM 41: **tie** (was not
   decided at 10 473 ms); cell W 709.6 ms, -18.5 [-39.1, 19.4] (recorded, not judged); desktop cell D 197.7 ms,
   +2.2 [-0.7, 5.2] (was 1838 ms, a tie). Every other line and every verdict unchanged: the view worker, for both.
4. round-2.md's `firstPicture` line and docs/lines/client.md corrected in place.
5. Fixtures and limits: round 2's committed rows only (one phone, one laptop, `dbts_b1-q8-g8`, 32/16/32 pairs); no
   new run; the headless plan check edited, not run (it needs a served round); quick gate GATE OK in 677 s on
   8cf368370, 28 skips by name, one 4-vCPU cloud container.
In plain words: the phone round's "time to first picture" had been started from the moment the phone asked the
laptop for the next page, and the laptop deliberately waits there between loads, so every load looked ten seconds
slow. Counting from the page's own start, as the first round did, the phone shows its first picture in about 0.64 s
in both views, a tie. Nothing about the decision changes; the open guard is now closed. Owner decisions: none.
