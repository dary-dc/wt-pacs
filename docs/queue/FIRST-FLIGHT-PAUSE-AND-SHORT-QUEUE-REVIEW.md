state: blocked
started: 2026-12-27 04:11 UTC
heartbeat: 2026-12-27 04:15 UTC
by: HLBbthSp
outputs: claude/work-ledger 02cf1c622 docs/queue/FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-REVIEW/findings.md; fix rows appended

## Resume

2026-12-27 04:13 UTC: 04:40 UTC: medians and pairs recomputed (match the page); blocker found: run.mjs passes --queue-ms 100 with --queue-pkts, and link_impair.py zeroes queue_pkts when queue_ms is set (lines 809-810), so q10/q32 ran behind the same 1.29 MB queue; confirmed with a 200-packet burst. Next: findings.md, fix rows, done blocked
2026-12-27 04:11 UTC: claimed. Next: the brief.

## Result

Blocked on one blocker; fix row appended. Findings: `docs/queue/FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-REVIEW/findings.md` (ledger `02cf1c622`).
Holds: protocol commit 03:09:14 before the first row 03:09:33; arms read off all 160 banners; 2 void as stated; every median and pair count of the page's table recomputed by this review's own script and matching; P1 and P2 hold, and `restart.rs` `on_sent` confirms no restart after an idle spell.
B1 (read from the source, then measured): `run.mjs` passes `--queue-ms 100` with `--queue-pkts N`, and `link_impair.py` lines 809-810 zero the packet limit whenever `--queue-ms` is given. So the q10 and q32 cells ran behind the same 1.29 MB queue as q50; a 200-packet burst delivers 89 with the pair, 10 with `--queue-pkts 10` alone. The rows agree: ~1 855 packets overflowed at every "depth". P3, P4 and the short-queue clause of the verdict are unsupported. The in-place "correction" of the parent page (50 packets, not 1.29 MB) is wrong and is to be retracted.
m1: `bbr` also fails the protocol's bars on overflow (q10 open and jump, q32 open, restart) and on bytes (restart, +0.06); the page names only the ask after a pause.
m2: both byte counts are taken as packets leave the link, after drops, so they are delivered bytes. Sent is likely delivered + overflowed (derived, ~1.06 per byte needed for cubic-restart), not unbalanced. Added to RELAY-BYTES-BALANCE's brief.
Appended: FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-FIX (the relay refuses the two flags together, rerun q10/q32 by the protocol as written, the pages corrected in place) and its review.
Scope: one 4-core cloud container, headless Chromium, a userspace relay; the burst check is the relay alone. No product code read beyond `restart.rs`; no line doc changed (no output branch of this row's own).
For the owner, in plain words: the pause and restart results stand, and a 240 000-byte start lost in neither. The "small link buffer" test never happened, because the tool silently ignored the setting. So whether a bigger start hurts on a link with a small buffer is still unanswered, and a fix row will rerun it.
Owner decision: none yet. Wait for the fixed rerun before choosing 240 000 B.
