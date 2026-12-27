state: done
started: 2026-12-27 06:02 UTC
heartbeat: 2026-12-27 06:16 UTC
by: Q18xnKfQ
outputs: claude/work-ledger docs/queue/SHORT-QUEUE-FILL-CAUSE-REVIEW/page.md; reviewed PR 1063 claude/short-queue-fill-cause 5c8d11a8a, ready to merge

## Resume

2026-12-27 06:10 UTC: Protocol b1b098cf7; repro visit pushed (cr q10: 30/64, 100 overflows, all in 98 bursts of >=11, P-R held). Next: step C base vs b5 (MIN_BURST_SIZE 5) q10 x3 then 100ms x2, rows to page dir rows/.
2026-12-27 06:06 UTC: 06:40 built series-server (751595282, docs-only past b6a80f592) in scratch; diag recomputed, matches. Next: fixture, cr q10 visit with arrival log, then MIN_BURST_SIZE=5 variant vs base q10 interleaved.
2026-12-27 06:06 UTC: 06:35 diag recomputed (matches: cr 95 drop bursts all >=11 big pkts, ~11 MTU bytes each). Building series-server b6a80f592-equivalent 751595282 in scratch; variant MIN_BURST_SIZE=5 tree prepared. Next: fixture, one cr q10 visit with arrival log, then base vs burst5 q10 interleaved.
2026-12-27 06:02 UTC: 06:10 read brief, page, PR 1063 diff. Next: read quinn pacing source (patched/), link_impair queue, recompute from rows+diag, then reproduce one q10 visit.
2026-12-27 06:02 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Page `docs/queue/SHORT-QUEUE-FILL-CAUSE-REVIEW/page.md` (protocol `b1b098cf7` pushed before the first counted visit; `repro/`, `rows/` beside it).
Read: the row's protocol precedes its rows; its burst table and step-2 table recompute from its `diag/` and `rows/`; the long bursts carry ~11 MTUs, past quinn's 10-MTU bucket (a mid-burst refill, as read).
Reproduced on one visit (`cubic-restart`, behind 10 packets): 30 of 64 frames in 60 s; all 100 overflows in the 98 bursts of 11–13 packets, none in 3 221 of ≤ 10.
Measured, interleaved, `cubic-restart`: quinn's `MIN_BURST_SIZE` 10 → 5 (scratch probe) fills behind 10 packets in 12.4/16.5/12.4 s against 28/29/31 frames for the parent; behind the 100 ms queue 5.34 s against 5.33 s (tie). The cause stands.
Sources re-read: two PDFs verbatim; Ericsson's page only through a fetch tool's extract. V0's default is BBR (`tuning.rs`).
PR 1063 `5c8d11a8a` merges cleanly onto `claude/release-v0`; line docs within size; links as the base (3); CI green (gate, gate (product), parts, deploy).
Minors for the gather (no fix row): m1 the floor is not out of reach, quinn-proto is already patched here (`scripts/patch_crate.sh`), so "no fix owed" rests on the sources and BBR; m2 a 5-MTU floor is a partial cure for an unsourced case, not proposed; m3 the page's "95 bursts, every one of them" means 95 of 97 long bursts.
Line doc not touched: a review pushes no branch it does not own.
Ready to merge: claude/short-queue-fill-cause, 5c8d11a8a.
Scope: one 4-core cloud container, headless Chromium, userspace relay, one flow, one synthetic series; no phone, no real path.
For the owner: the visit reproduced the row's cause, and halving the library's smallest packet clump alone made the short buffer fill, at no cost behind a normal one. That setting is reachable (we already patch that library), but mobile buffers are deep and BBR ships, so nothing changes now.
