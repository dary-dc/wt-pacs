state: done
started: 2026-12-23 17:17 UTC
heartbeat: 2026-12-23 19:21 UTC
by: NkoXK3sF
outputs: claude/one-downloader-trial 2f051f131, draft PR 771; rows appended eb22178d0

## Resume

2026-12-23 19:18 UTC: draft PR 771 into claude/one-connection-trial; rows appended eb22178d0. Full gate stops at prerequisites (no WASM client build here); running the steps it can (subgate.log). Next: subgate result, ledger done.
2026-12-23 19:17 UTC: count complete and results pushed (68948d24b + line doc): E fails J1 on DEEP18, LTE; LOSS, CLEAN not decided. Running gate --quick; next: draft PR into claude/one-connection-trial, rows appended (PR-STOP-ON-LEAVE-TRIAL, OPENING-RUN-SENT-TWICE-FIX + reviews), ledger done.
2026-12-23 19:02 UTC: 36 rounds: DEEP18 and LTE decided (E fails J1); LOSS and CLEAN wide → rounds 36-47 running (FIRST=36, the cap). Next: results, rows appended, gate, PR.
2026-12-23 18:54 UTC: rounds 24-35 on LOSS, LTE, CLEAN running (695 rows, pushed). Next: rule.py; rounds 36-47 if wide; results; rows to append: PR-with-a-stop trial (§5, E fails J1) and the opening run's frame sent twice (REL LTE X 17 of 24), each with its review.
2026-12-23 18:44 UTC: 24 rounds: DEEP18 decided (E fails J1 +772 ms vs PR); LOSS, LTE, CLEAN wide → rounds 24-35 running on those (FIRST=24). Next: rule.py, rounds 36-47 if still wide, then results.
2026-12-23 18:28 UTC: rounds 12-23 running (410 of 576 rows, pushed); after: rule.py on count-1223.jsonl, more rounds FIRST=24 for forms still wide (≤48), then results, gate, draft PR into claude/one-connection-trial, PR-with-a-stop row (§5) appended.
2026-12-23 18:16 UTC: 12 rounds counted (288 visits, 2 void/miss), pushed. rule.py: every form wide → rounds 12-23 running (FIRST=12, appended to count-1223.jsonl); J1 already over its margin on all four forms (E +79 to +757 ms vs PR). Next: re-read rule, more rounds to 48 while wide; results; PR-with-a-stop row owed (§5).
2026-12-23 18:00 UTC: count running (rows pushed as they land, lab/one-bundle/rows/count-1223.jsonl, 127 of 288). Next: rule.py, rounds added FIRST=12 per wide form ≤48; then results, gate, PR.
2026-12-23 17:48 UTC: pilot done, findings pushed b7e59c657 before the count. Counting now: in /home/user/tree (cd7d1c2ac + log.patch) ARMS=REL,PR,E CELLS=nearby:X,nearby:XJ FORMS=LOSS,DEEP18,LTE,CLEAN RUNS=12 FIRST=0 OUT=lab/one-bundle/rows/count-1223.jsonl; then python3 lab/one-bundle/rule.py; add rounds FIRST=12.. per form while wide, ≤48.
2026-12-23 17:39 UTC: page pre-registered 9fa61714c/5362fd6c6 (docs/client/evidence/exact-frames-as-further-indexes.md); runner arm E at cd7d1c2ac. Running the pilot in /home/user/tree (cd7d1c2ac + lab/one-bundle/log.patch, built): premise ARMS=E RUNS=3 all forms, then LTE ARMS=REL,PR,E RUNS=12 → lab/one-bundle/rows/pilot-1223*.jsonl. Next: pilot findings into the page, LTE cap (90 %), then the count RUNS=12 FIRST=0.
2026-12-23 17:33 UTC: 230633ff2 on claude/one-downloader-trial: E built under lab keys (server --exact-from: cap, keep-fill, band, ask write off the loop; client oneDownloader side path; lab/one-bundle fixture), 7 mutants killed. Store: one bundle (design page's), not pairing — said in the page. Next: runner arm E in lab/exact-pauses/run.mjs, relay byte count off, quinn bytes; page from §5 (b3c5bd4cd); pilot; count. Setup: lab/av1/fetch_data.sh dbts_b1; pip meson; ingest/tools.sh; scripts/demo-series.sh demo-series dbts_b1; node lab/one-bundle/one-bundle.mjs demo-series dbts_b1-q8-g8 dbts_b1-one
2026-12-23 17:17 UTC: claimed; branch claude/one-downloader-trial from claude/one-connection-trial d9e6158a4 (local). Next: build E's parts under lab keys (server: pairing, cap, band, fill_resumes ≥N; client: index ranges, N+i), tests mutated. EXACT-ONE-DOWNLOADER-THEORY-FIX (protocol §5 corrections) was running at claim: apply its pushed corrections before the page and any counted visit.
2026-12-23 17:17 UTC: claimed. Next: the brief.

## Result

E built under lab keys and trialled (U:§5 at `b3c5bd4cd`, review m1/m2 applied): `docs/client/evidence/exact-frames-as-further-indexes.md` on `claude/one-downloader-trial` `2f051f131`, draft PR 771 into `claude/one-connection-trial`; page pushed before the count (`9fa61714c`, pilot `b7e59c657`); rows `lab/one-bundle/rows/count-1223.jsonl`.
* Built (each part with a test mutated, 7 mutants killed): `--exact-from N` (fill cap, an exact ask keeps the fill, its band, its write off the loop), the downloader's `oneDownloader` side path, `lab/one-bundle` (the design page's one bundle in place of pairing at open: same indexes above the store, said in the page). +128 −22 source lines, nothing removed yet.
* Pilot: no fill write held the loop, no DATA_BLOCKED (premise holds); LTE voids 0 of 72 with the relay's byte count off (the rig's cause).
* Count (measured, 936 visits, 0 errors, 22 void): E fails J1 against PR on the decided forms, DEEP18 +772 ms [+705, +790], LTE +255 [+200, +297]; LOSS and CLEAN not decided (wide at 48 rounds), J1 over the margin there too. The press ties or beats PR, first picture ties REL, nothing sent twice (E 1.00× DEEP18 vs PR 1.08×), CPU at or under REL's.
* Verdict: two downloaders stay, PR the owner's choice. Rows appended: PR-STOP-ON-LEAVE-TRIAL (U:§5's owed arm) and OPENING-RUN-SENT-TWICE-FIX (the release writes a view frame twice in most LTE visits), each with its review.
* Gate: the full gate stops at its prerequisites here (no WASM client build, no decoder vendor); the steps runnable here pass (server tests on both feature sets, the client unit tests, the budget, line docs), the built-client and browser steps did not run, and 3 unresolved links predate this branch: `docs/queue/EXACT-ONE-DOWNLOADER-TRIAL/subgate.log`.
* Fixtures and limits: `dbts_b1`, one 4-vCPU container, headless Chromium, software decode, the link relay; a mechanism's numbers, never a reader's wait. Why J1 waits on one connection is not traced.
For the owner: one downloader was built as it would ship and did well on the lossless press, the first picture, bytes and server work, but a jump made right after pressing Lossless came 0.26 s (LTE-like) to 0.77 s (slow deep link) later than with today's pause, so by the rule fixed in advance it fails and two downloaders with the pause stay your choice; next is the pause with the lossless transfer cancelled when the reader moves away.
