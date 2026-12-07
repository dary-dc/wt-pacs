state: done
started: 2026-12-07 08:21 UTC
heartbeat: 2026-12-07 08:23 UTC
by: 6yVrzeQm
outputs: claude/work-ledger 9c8927aa6 (docs/lines/codecs.md and docs/lines/client.md, §Candidates and discarded, corrected in place). Docs only; nothing built, run or merged; no PR.
## Resume
Done 2026-12-07 08:23 UTC. Nothing to resume. Next: CANDIDATES-STATE-FIX-REVIEW (a session that wrote neither the row, its review nor this fix), then DISCARDED-RECORD.
## Result
Each line corrected against the corrected text of its source, each old wording kept as "corrected 2026-12-07: it read ...":
**B1** (codecs.md, *Decoded frames handed back*): the discard now rests on "no API takes them" (*source*); the window does hold frames a miss needs where the budget is not whole groups, 2 to 84 decoded on the way to a miss, none while the reader waited, 8 across a visit at W 15 G 8 (*measured*, headless), per claude/revisit-cost revisit-cost.md §4.2-§4.3.1.
**B2** (codecs.md, grey form (d)): +87 % copy, +38 % upload (*measured*, Chromium software), memory x 2, decode not shown, about 0 to +20 % (*likely*), per claude/us-element element-colour-match.md §6.2, §6.4.
**B3** (client.md, coded cache): coded stays because a phone writes 127 MB/s (*measured*, one phone) against ~358 MB/s of decoded frames (*derived*), cache-options.md §7.4; no coded cold read is measured. The 26 ms against 97 ms (a decoded frame's cold read, the decode another run, not interleaved) moved to the decoded store's line, its evidence now §7, §8.
**m1** (codecs.md, US D): 1 to 6 decodes' time on the S23 *derived* (a 256² decode time borrowed); 13.4 decodes a forward step at G 16 in Chromium *measured* (headless count), us-element-exact.md §5.3.
**m2** (client.md, exact path): x0.15-0.49 during the view's download, x0.33-0.91 at rest (*derived*), EXACT-PATH-OPTIONS/page.md.
Both sections' review notes now say corrected, with a link here. No other line touched (git diff 9c8927aa6^ 9c8927aa6). Link check: no new unresolved link in the two files (the four older ones untouched). Gate not run: docs only on the ledger branch.
Fixtures and limits: a reading fix; nothing run. Every number is its source row's, with that row's fixtures (headless Chromium 158 and Firefox 155 on one cloud container, software decode; one Galaxy S23 for the phone figures; three DBT volumes of one dataset; one synthetic and one real grey ultrasound clip).

For the owner, in plain words: the two tables listing the options we are still weighing and those we set aside now quote the corrected numbers. Reusing decoded frames inside the decoder is set aside only because no browser interface accepts them; the earlier claim that our window never holds the needed frames was wrong and is marked so. The 10-bit grey form's real costs are a slower copy and upload and twice the memory; a decode cost is not shown. The coded cache is kept because a phone cannot write decoded frames as fast as it decodes them; the fast cold read we measured belongs to the decoded store and is now listed there. No verdict changes.
Owner decision: none.
