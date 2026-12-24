state: done
started: 2026-12-24 13:04 UTC
heartbeat: 2026-12-24 13:07 UTC
by: zfBm3FfT
outputs: claude/one-downloader-trial, a7a7cad43, PR 771

## Resume

2026-12-24 13:06 UTC: page corrected and pushed (a7a7cad43 on claude/one-downloader-trial); next: merge check onto claude/one-connection-trial (line-doc size), gate --quick, PR 771 body, done
2026-12-24 13:04 UTC: claimed; brief has its plan; next: correct docs/client/evidence/exact-frames-as-further-indexes.md in place on claude/one-downloader-trial (B1, M1, M2, m1, n1), recompute from lab/one-bundle/rows
2026-12-24 13:04 UTC: claimed. Next: the brief.

## Result

Done 12-24: `docs/client/evidence/exact-frames-as-further-indexes.md` corrected in place to its rows on `claude/one-downloader-trial` `a7a7cad43` (PR 771 body updated, not merged). Nothing run; every figure recomputed from the committed rows (derived).
B1: LOSS XJ split at 1.2 s (`recount-1224.jsonl`): E 29 of 48 at 0.62-0.98 s, 19 of 48 at 1.23-2.23 s; PRS 48 of 48 at 0.67-1.16 s; in §The recount's result, §E's LOSS J1 tail traced's *Why* and §For the owner; "no later on the lossy one" now "not decided" (the press −20 [−70, +116]); each marked *corrected 2026-12-24* with what it first read.
M1: the mechanism made what the rows show (`press.py` and `rows/press.txt` now beside the rows): in E's and ES's 16 tail visits the cwnd at the exact frame's write is already 0.44-0.98 MB (0.32-0.45 in the 17 others), 0.96-1.47× that at the jump, 19-277 lost between; PRS's view connection, without the exact frame, reaches 0.49-1.11 MB in its 14 visits losing over 400. The overshoot is the controller's on the visit's earlier transfers; under E the exact frame's 2 MB is then sent on the jump's connection (theory: its share of the jump's losses not read). Verdict and "nothing in E to fix" unchanged.
M2: PRS's loss counts named as its view connection's; its exact connection at most 40 over the jump at 0.25 MB. m1: both headings without row names. n1: one clause (ES 3 of 12 against E 6 not told apart at 12 visits; "keeps" rests on the registered refutation).
`design.md`'s line does not move. Line doc `transport.md` one line (19/48). Merged onto `claude/one-connection-trial` in a scratch tree: the known transport.md conflict (branch's line taken), 12 283 bytes, within 12 288; comment budget ok. The full gate not run (docs and one lab script only).
Fixtures and limits as the page's: one 4-vCPU cloud container, headless Chromium, software decode, the link relay's LOSS form, `dbts_b1`, uncounted 12-visit cells; container times between interleaved arms, never a reader's wait; no phone.
For the owner: the page now says what its rows say. On the lossy link 19 of 48 one-downloader jumps were slow (1.2 to 2.2 s), not "a third at 1.4 to 1.8 s", and its lossless frame there is not decided, not "no later". The slow jumps come from today's congestion controller overfilling the link in both designs; one downloader just puts the lossless frame on the same overfull connection. Nothing to decide here beyond PR 771's review (E-LOSS-J1-TAIL-TRACE-FIX-REVIEW is next).
