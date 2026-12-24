state: started
started: 2026-12-24 03:34 UTC
heartbeat: 2026-12-24 03:38 UTC
by: GEg4sqKQ
outputs: (none yet)

## Plan

Decided: whether `docs/design/protocol.md` at `claude/ideal-protocol` `e15fb2378` (PR 763) does what MESSAGES-COMPLETE's
brief asks, and says only what the code at `claude/release-v0` `8d8f81d40` and the cited evidence support.
Checked, simplest first: (1) the brief's five items each present; (2) §0's message tables against the code (server
`fod`/planner/`server.rs`, client `frame-session.ts`/`downloader.js`): every message, sender, bytes, answer, close codes;
(3) §7's "no memory today" claim read in `planner.rs`; the two measured ratios (1.24-1.29x, 1.050x; fixes 1.00x, 1.002x)
traced to their evidence files; the five ways to lose a frame judged; (4) §8's derived 1.05x/1.00x recomputed;
(5) §10's one-downloader claim against PR 771; (6) labels theory/derived/measured, fixtures named, no private names;
(7) gate's docs steps on the branch. Output: `docs/queue/MESSAGES-COMPLETE-REVIEW/findings.md` here; not merged.

## Resume

2026-12-24 03:38 UTC: findings pushed (B1: PR 774 already in 8d8f81d40, page calls it today's; M1; m1-m3); next: append MESSAGES-COMPLETE-FIX and its review, then done
2026-12-24 03:34 UTC: claimed. Next: the brief.

## Result
