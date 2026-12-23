state: done
started: 2026-12-23 08:35 UTC
heartbeat: 2026-12-23 08:37 UTC
by: fFCUkr1C
outputs: claude/tcp-controllers b7055df54, PR 723 (draft, not merged)

## Resume

2026-12-23 08:37 UTC: 2026-12-23 08:50 UTC: B1 and m1-m3 corrected in b7055df54 on claude/tcp-controllers (page §10, §11, design.md T6, line doc). Next: scratch merge onto claude/fast-link-run, size and links check, then done.
2026-12-23 08:35 UTC: claimed. Next: the brief.

## Result

Done: B1 and m1–m3 corrected in place on claude/tcp-controllers b7055df54 (PR 723, draft, not merged); no rerun, no new number.
B1: §10's outcome and §11 now state both families (measured, paired median F ratios WS÷WT, run 1 / run 2, from lab/tcp-controllers/rows/counted/summary.md): under BBR 1.01–1.07, `worse` on every form; under CUBIC 0.93 / 0.93 `better` at c40-police, 0.84 / 0.81 `tie` at b1-40, 1.00–1.06 elsewhere. §11's closing line: the transport moved the fill ×0.81–1.07. §1's verdict unchanged. design.md T6: "×1.01–1.07 of WT under BBR and ×0.81–1.06 under CUBIC". The line doc's entry likewise.
m1 (measured, from the rows): a plain visit owes 34 277 479 B (34.3 MB; a jump visit 36.4 MB, which the old text took); quinn's bbr on the policer resent 41.0 MB, median per-visit share 119.7 % → 120 %; the kernel's bbr 0.81 MB, 2.4 %. m2: WT's CPU range printed 165–1 100 ms (WT-delivered at c40 is 165 ms, below the review's 175, which was WT-cubic's). m3: P1's ×1.02 printed ×1.021–1.025.
Checks: every changed figure read from summary.md or the rows; git diff touches only these lines in the page, T6 and one line-doc entry. Scratch merge onto claude/fast-link-run: no conflict, transport.md 12 272 B (limit 12 288; the entry was shortened to fit), check_links.py 3 unresolved, the same 3 as the base. The full gate was not run: docs only, no code changed.
Fixtures: GitHub ubuntu-24.04 runners, 4 cores, the relay's TUN plane, 20–50 Mbit/s, one reader, 2 MB HTJ2K frames.
For the owner, in plain words: the sentence "QUIC finished 1–7 % ahead" now says what the rows say. Under BBR QUIC was 1–7 % ahead everywhere; under CUBIC the WebSocket was as fast or faster on the two hardest links. The main answer stands: the congestion controller, not QUIC against TCP, decides how fast a series fills on a lossy link. The fix's review is next.
