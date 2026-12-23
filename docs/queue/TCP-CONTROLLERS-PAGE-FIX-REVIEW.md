state: done
started: 2026-12-23 08:39 UTC
heartbeat: 2026-12-23 08:41 UTC
by: 37oiPwxQ
outputs: claude/work-ledger d356517d6 (docs/queue/TCP-CONTROLLERS-PAGE-FIX-REVIEW/findings.md); reviewed claude/tcp-controllers b7055df54, PR 723, not merged

## Resume

2026-12-23 08:40 UTC: claimed; plan is the brief's (B1, m1-m3 against summary.md, diff scope). Next: read findings and b7055df54.
2026-12-23 08:39 UTC: claimed. Next: the brief.

## Result

Done: ready to merge: claude/tcp-controllers, b7055df54 (PR 723, draft, not merged). No blocker, no minor.
B1 closed: every WS÷WT F ratio the page, §11, design.md T6 and the line doc now print matches summary.md (measured, run 1 / run 2): under BBR 1.011–1.065 (WT-delivered to 1.073), all `worse`; under CUBIC 0.843/0.807 `tie` at b1-40, 0.929/0.929 `better` at c40-police, 1.002–1.063 elsewhere.
m1–m3 closed, recomputed from the 1 440 rows with my own script (docs/queue/TCP-CONTROLLERS-PAGE-FIX-REVIEW/recheck.py): a plain visit owes 34 277 479 B (a jump visit 36 400 919, so the first review's "every row" was wrong and the fix's wording right); quinn's bbr resent 41.04 MB, 120 % (1.197); the kernel's 0.807 MB, 2.4 %; WT CPU 165–1 100 ms; c40-police ×1.021–1.025.
Scope: git diff 21063ded1..b7055df54 touches only those lines in three docs; §1's verdict unchanged.
Scratch merge onto claude/fast-link-run 2d42a6871: no conflict, transport.md 12 272 B (limit 12 288), check_links 3 unresolved, the base's same 3. Code gate not run: docs only.
Fixtures: GitHub ubuntu-24.04 runners, 4 cores, TUN relay, 20–50 Mbit/s, 40–60 ms, one reader, 2 MB HTJ2K frames.
For the owner, in plain words: the corrected page now says what the measurements say. With BBR on both sides, QUIC filled a series 1–7 % faster than the WebSocket. With CUBIC, the WebSocket was 7 % faster on the policed link and level on bursty loss. Choosing the congestion controller still matters far more than choosing the transport. The fix can be merged into claude/fast-link-run.
