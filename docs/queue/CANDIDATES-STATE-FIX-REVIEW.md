state: done
started: 2026-12-07 08:41 UTC
heartbeat: 2026-12-07 08:42 UTC
by: gn3BEdZP
outputs: findings in this file. Nothing built, run or merged; no PR.
## Resume
Done 2026-12-07 08:42 UTC. Nothing to resume. Next: DISCARDED-RECORD (its needs now met: CANDIDATES-STATE-FIX-REVIEW done, no blocker open).
## Result
Read: `git show 9c8927aa6` (the fix's one content commit; `git log 9c8927aa6^..origin/claude/work-ledger` touches neither file again) whole, each changed line against its source at origin today. This session wrote neither the row (cXKuPcod), its review (Uj6mon8T) nor the fix (6yVrzeQm).
**No blocker.** Closed at source:
**B1** closed: the discard rests on "no API takes them" (*source*); the second reason now matches `claude/revisit-cost:docs/client/evidence/revisit-cost.md` §4.3.1's table and sweep (2 to 84 across a visit, 8 at W 15 G 8 "(rocking)", 0 in the "while the reader waited" column), the old wording kept as corrected.
**B2** closed: +87 % copy, +38 % upload, memory x 2, decode "between about 0 and +20 %" (*likely*) are `claude/us-element:.../element-colour-match.md` §6.2 lines 517-519 and §6.4 lines 578-581 verbatim in substance; the old "+13 %, +88 %" marked as the source's *Was*.
**B3** closed: the coded line now stands on §7.4's "127 MB/s ... under the ~358 MB/s its decoders make" and says no coded cold read is measured; the 26 ms (§7.3 D, 25.8) against 97.1 ms (§7.4, "another run, not interleaved") moved to the decoded store's line with that caveat.
**m1** closed: `us-element-exact.md` §5.3 line 372 (G 16, 13.4 Chromium, measured) and lines 382-383 ("Both borrow a 256² decode time ... between about 1 and 6 decodes' time") match the two labels.
**m2** closed: EXACT-PATH-OPTIONS/page.md lines 18-19 give x0.15-0.49 during a download and x0.49-0.91 / x0.33 at rest; the line's x0.33-0.91 at rest is the brief's wording.
**Nothing else changed**: the diff is those five lines plus each section's "Reviewed ..." sentence, now pointing at the fix. Link check (scripts/check_links.py): the two files' unresolved paths are the same four before and after the commit.
Nits, not blocking (a later row that touches the lines may take them): **n1** (codecs.md, *Decoded frames handed back*) "wherever its budget is not a whole number of groups" is then illustrated by W 15 G 8, whose budget (16) is whole; §4.3.1 says whole budgets of 8 and 12 at G 4 and 16 at G 8 also give some, "there only in the rocking", and "none while the reader waited" holds in the cells run but a budget cut to 12 at G 8 reads 10, "so it can". **n2** (client.md, decoded store) "a phone cannot write them as fast as it decodes them" carries no label there; it is *derived* (§7.4), as the coded line says.
Fixtures and limits: a reading review; nothing run. Every number is its source row's, with that row's fixtures (headless Chromium 158 and Firefox 155 on one cloud container, software decode; one Galaxy S23 for the phone figures; one cloud host's disk for the cold read; `dbts_b1` of three DBT volumes of one dataset; synthetic and 256² ultrasound fixtures).

For the owner, in plain words: the short fix to the two tables of options we keep and options we set aside did what it was asked. Each corrected line now quotes the current, corrected number from the page it cites, the old wording is kept beside it marked as corrected, and nothing else in the tables moved. Two small wordings could be sharper (one example of when the window holds frames a decoder could reuse is a case the sentence's own condition excludes; one derived claim lacks its label), but neither changes a verdict. The record of discarded candidates (DISCARDED-RECORD) can now be written from these tables.
Owner decision: none.
