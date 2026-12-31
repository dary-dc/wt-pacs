state: done
started: 2026-12-31 02:21 UTC
heartbeat: 2026-12-31 02:29 UTC
by: 52Xv9ELh
outputs: claude/work-ledger, docs/queue/LIST-IN-THEORY-REVIEW/findings.md at 6a5aebf4a0, fix rows appended, no PR

## Plan

Decided: whether docs/queue/LIST-IN-THEORY/page.md (at de1a392b7d) holds, by the brief of LIST-IN-THEORY and §Reviews (blind).
Checks, in order: (1) rule of evidence: every claim from specifications, library docs/source, our code or shown arithmetic, no figure from models, rows or the trial; the trial's rows not opened (by me either);
(2) the quotes checked against their sources (RFC 9000/9002, quinn-proto 0.11.19, link.rs and the downloader at release-v0 8f4e57e668);
(3) each formula of the plan's (2) re-derived; regions.py rerun and regions.txt reproduced; the regions read against the formulas;
(4) W (§4) and the refutations (§5) checked for sign and size; (5) the comparison with LIST-TWO-GAINS / LIST-UNDER-WAY-LIMIT read last;
(6) the owner's explanation and its worked example recomputed. Labels theory/derived present; no private names.
Ends "holds" or fix rows (a fix row and its review appended to docs/queue-list-2026-12-30.md, with needs of waiting rows updated).
Findings in docs/queue/LIST-IN-THEORY-REVIEW/findings.md on the ledger.

## Resume

2026-12-31 02:27 UTC: sources checked (RFC 9000/9002 quotes verbatim, quinn-proto 0.11.19 send_buffer/config, downloader.js serveWant, link.rs, tuning.rs); every §2-§5 figure recomputed. Two blockers (verdict vs spec §9; W's size not derived), minors. Next: findings.md, fix rows, done.
2026-12-31 02:22 UTC: plan pushed (527e310229); page, regions.py read; regions.txt reproduced byte for byte. Next: sources (quinn-proto 0.11.19, RFCs, downloader.js/link.rs at 8f4e57e668, tuning.rs at 2b7c5af0da), then formulas re-derived, findings.md.
2026-12-31 02:21 UTC: claimed. Next: the brief.

## Result

Does not hold as written: two blockers, five minors; LIST-IN-THEORY-FIX and LIST-IN-THEORY-FIX-REVIEW appended (docs/queue/LIST-IN-THEORY-REVIEW/findings.md).
Checked, holds: every quote verbatim (RFC 9000 §4, §13.2.2, §18.2; RFC 9002 §7.7; quinn-proto 0.11.19, quinn 0.11.11); our code as read at 8f4e57e668 and 2b7c5af0da; regions.py rerun, regions.txt identical; P1, P2, P4, P5, P7, §4's tables, A1/A3/A4/A9 and the worked example recomputed.
B1: §7's "stands by theory" weighs the stop's gain against the jump-from-rest loss, two gestures, with no frequencies; spec §9 adopts only if no gesture is slower, and §2.2 predicts one slower on every link by (F/2 + L) ÷ R. The finish rule was also costed against the baseline A9 corrects.
B2: W = 4 MiB is "as large as memory allows" with no bound stated; under a short-queue controller W is never reached, and today's 10 MB costs no more memory and keeps today's ceilings.
m1 today's whole-frame chunks lower its ceiling (W − F to W); m2 today's fill and the list at rest are bounded by D·F (serveWant), which changes §3's Cubic jump-from-rest region for small frames and may explain A6; m3 3.3 s of queue is W's bound, not c725's; m4 two loose labels and two patches unnamed; m5 four §1–§5 edits made after reading the models, two disclosed.
Fixtures: theory only, the page's own (5 to 1 000 Mbit/s, 10 to 200 ms, 50 KB to 5 MB, a ≤ 25 ms, t_r 1 ms); model pages and trial rows not opened.
For the owner: the page's numbers are right, and it shows the list helps a lot when the reader scrolls faster than the link (2 MB at 20 Mbit/s: 3.6 s down to 1.3 s) and costs half a picture when the reader jumps while the screen fills (0.84 s up to 1.27 s). Your spec says no gesture may get slower, so by the page's own theory it fails that test, and whether to accept that loss is yours to decide. Its 4 MiB W has no stated reason; by its own formulas today's 10 MB costs no more memory and keeps fast long links as fast as today.
