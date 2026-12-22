state: done
started: 2026-12-22 16:31 UTC
heartbeat: 2026-12-22 16:37 UTC
by: rosWrnyQ
outputs: claude/work-ledger f26609e3f db7008d33; claude/findings-docs-fix f9844830f, draft PR 635

## Resume

2026-12-22 16:36 UTC: 16:58 briefs B1 B2 M1 M2 pushed (f26609e3f). Next: page m1 m3 m4 (m4: finding 2 of PR 368's review holds, a MENDED-FRAME-TEST row appended), then three doc lines on claude/findings-docs-fix (client.md Waits, release.md One re-ask, hidden-page-decode evidence header)
2026-12-22 16:31 UTC: claimed. Next: the brief.

## Result

Every finding of `docs/queue/FINDINGS-WITHOUT-ACTION-REVIEW/findings.md` closed in place, first wording kept. Docs and briefs only; read at `claude/release-v0` `55da266aa`, `claude/exact-behind-fill` `050087d5b`.
* B1: EXACT-PAUSES-FILL runs `exact-behind-fill.md` §5 as written: the release, P, B, P with B, P with R (R built on the client: each fill stream's reader cancelled at the pause), P′ in the read-ahead cells; §5's rule unchanged; the host cell left out as this file's limit, said.
* B2: DECODER-REPIN runs P-EMSDK's rule as written (`decode/README.md:3055-3056` today); the A/A arm only names resolvable cells; the owner's pending call on the EMSDKNET cells named.
* M1: STALL-FROM-OLDEST-ASK cites `ARCHITECTURE.md:1665-1666`, `:1683`, `:1753`, `:1757-1760`; adds the `radio` and `slow` cells, rule: false re-dials and completions not worse, else (a) alone.
* M2: REPLACED-DECODER-GROUP also covers a group flushed mid-way (`av1/README.md:1722-1730`, `av1-webcodecs.js:47,100`), one test each.
* m1 to m3 on the page (`f26609e3f`, `db7008d33`). m2: four stale doc lines (the three, plus `transport-conclusions.md:1940`'s "draft #41") corrected on `claude/findings-docs-fix` `f9844830f`, draft PR 635 into `claude/release-v0`.
* m4: the integrity check's six findings and F1 read at today's code: five and F1 excluded (fixed in the product, or PR 368's code only); finding 2 holds, measured: the mutant labelling the first route's wrong samples exact passes all 28 client test files (a control mutant fails). Rowed: MENDED-FRAME-TEST and its review.
* Checked: `scripts/check_links.py` on the branch, 3 unresolved before and after, none new; the gate not run (docs only), CI read after the push.
Fixtures: none; one mutant and one control run with node on this container, nothing timed.
For the owner, in plain words: the four repair plans now test what you already chose and the rules already written, instead of weaker stand-ins. One older problem still holds: no test would notice if the viewer labelled a wrongly decoded picture "Lossless" after its second try; a row now writes that test. Four out-of-date lines in the documents are corrected in PR 635. Taking the 100 ms initial RTT needs a new pull request, since the old one was closed.
