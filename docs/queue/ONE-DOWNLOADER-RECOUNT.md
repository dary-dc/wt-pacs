state: done
started: 2026-12-23 23:56 UTC
heartbeat: 2026-12-24 01:59 UTC
by: WuyLBA2y
outputs: claude/one-downloader-trial 84c71627d, PR 771

## Resume

2026-12-24 01:59 UTC: 2026-12-24 01:59 UTC: count done, result pushed 84c71627d (E passes DEEP18, LTE, CLEAN; LOSS not decided); next: gate --quick, append the LOSS J1 tail trace row + review, PR 771 body, done
2026-12-24 01:38 UTC: 2026-12-24 01:38 UTC: rounds to 35 pushed edd539271; LOSS, CLEAN wide at 36; 36-47 running; then CLEAN FIRST=48 RUNS=12 FORMS=CLEAN while wide to 108
2026-12-24 01:21 UTC: 2026-12-24 01:20 UTC: rounds 0-23 pushed a083a2bb1; DEEP18, LTE decided (E passes); rounds 24-35 FORMS=LOSS,CLEAN running; then LOSS to 48, CLEAN while wide to 108
2026-12-24 01:05 UTC: 2026-12-24 01:05 UTC: rounds 12-23 running, rows pushed 8c7b86ddd; next: rule.py, then 24-35 on the wide forms
2026-12-24 00:45 UTC: 2026-12-24 00:45 UTC: rounds 0-11 pushed bba3db18b, every form wide; rounds 12-23 all forms running (FIRST=12 RUNS=12, same command); next: rule.py, then 24-35 on the wide forms
2026-12-24 00:18 UTC: 2026-12-24 00:18 UTC: rounds 0-11 running (rows pushed b2d73232d); next: rule.py on recount-1224.jsonl, then FIRST=12 RUNS=12 FORMS=<wide forms> with the same command (caps DEEP18/LTE/LOSS 48, CLEAN 108)
2026-12-24 00:07 UTC: 2026-12-24 00:07 UTC: pre-registered 12ff58838 on claude/one-downloader-trial; count started: rounds 0-11 all forms, OUT lab/one-bundle/rows/recount-1224.jsonl; cmd: cd /tmp/claude-0/tree (3c720971d + log.patch, built, demo-series + dbts_b1-one made) && TREE=/tmp/claude-0/tree DIR=demo-series ARMS=REL,PR,PRS,E CELLS=nearby:X,nearby:XJ FIRST=0 RUNS=12 OUT=... NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/exact-pauses/run.mjs; then 12 more per wide form (caps DEEP18/LTE/LOSS 48, CLEAN 108)
2026-12-23 23:57 UTC: 2026-12-23 23:57 UTC: claimed; tree /tmp/claude-0/tree at claude/pr-stop-on-leave 3c720971d (E fixed + PRS key); next: fixtures (lab/av1/fetch_data.sh dbts_b1, ingest/tools.sh, scripts/demo-series.sh demo-series dbts_b1, one-bundle), servers built lab-levers with log.patch, then the rounds for LOSS/CLEAN pre-registered on claude/one-downloader-trial before the count
2026-12-23 23:56 UTC: claimed. Next: the brief.

## Result

Done. `claude/one-downloader-trial` `84c71627d` (draft PR 771 updated); the page is `docs/client/evidence/exact-frames-as-further-indexes.md` §The recount on the fixed build. It was pre-registered at `12ff58838` (00:07:08 UTC), before the first counted visit (00:07:23).
Tree: `claude/pr-stop-on-leave` `3c720971d` with E's fix and PRS, plus `log.patch`. REL, PR, PRS and E were interleaved. 1 152 visits, 6 void, no error.
LOSS and CLEAN rounds came from the rows' spread (`rounds.py`, derived). CLEAN's cap was 108. LOSS's press could not be decided in a day of runner time (bimodal), so LOSS was named not decided before the count.
Measured, E against PR by the page's rule: E passes on DEEP18 and LTE at 24 rounds and on CLEAN at 48. Its press is faster than PR's on every decided form, by 46 to 157 ms. J1 ties PR or is faster. The first picture ties REL. Bytes as sent per byte needed on X: E 1.00/1.05/1.02/1.00 against PR 1.08/1.05/1.08/1.00. CPU is the same or less. LOSS is not decided: J1's interval is 458 ms wide at 48 rounds.
E against PRS (reported): E's press is faster on every form. J1 ties on DEEP18, LTE and CLEAN and is slower on LOSS (+94 [+36, +320]). About a third of E's LOSS jumps take 1.4 to 1.8 s. Not traced: E-LOSS-J1-TAIL-TRACE and its review are appended.
Code (read): E removes 53 client lines and adds about 39 client and 75 server lines. PR adds 54 client lines, and PRS adds 33 more on top of that.
Fixtures: one 4-vCPU container, headless Chromium, software decode, the link relay, `dbts_b1`. These are this container's times between interleaved arms, never a reader's wait. No phone.
Gate: `gate.sh --quick` stops at its prerequisites (no WASM client). The comment budget and the line-doc size pass. No product code changed.
For the owner: on the fixed build, one downloader is as fast as the best pause or faster on three links. It sends nothing twice and needs less code. On the lossy link it is undecided because of a slow tail in a third of its jumps. Your choice is E or PRS, and the lossy tail is the one reading that favours PRS.
