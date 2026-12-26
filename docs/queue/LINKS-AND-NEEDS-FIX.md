state: done
started: 2026-12-26 02:26 UTC
heartbeat: 2026-12-26 02:33 UTC
by: p8ZX6WKa
outputs: claude/links-and-needs, 7aa2cd56f, PR 950

## Resume

2026-12-26 02:32 UTC: B1-B3, m1-m6 at d1e347841; next line doc, size check, gate, PR 950 body, result
2026-12-26 02:30 UTC: B1/B3 in §1 and the answer short at 6bd69cea6; next §3 tables, persistent congestion, B2 pointers, m1-m6, plain prose
2026-12-26 02:27 UTC: merged controllers-by-spec c83313226 into claude/links-and-needs (0c1940c2f); next B1..B3, m1..m6 on docs/transport/links-and-needs.md
2026-12-26 02:26 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: `docs/transport/links-and-needs.md` corrected in place on `claude/links-and-needs` 7aa2cd56f (PR 950, draft, into `claude/controllers-by-spec`, which was merged in first at c83313226). Theory and sources only; nothing timed; no product change.
B1: Hassan et al.'s 76/167/110 ms is the handover's duration, preparation included. The data halts only in its execution stage: "the data plane operations are completely halted" (S, §5.2), ~59 % in NSA, ~99 ms on average (D). So the review's bound is the gap itself, not only a bound on it. LTE comes out at ~34–56 ms by the source's 1.4× (D, two studies). Both are under persistent congestion's 156 ms floor; only a long tail may reach it (2.48 s at a 0.8 s RTT, m1).
B2: every figure `controllers.md` corrected (463/652 ms, 15.9 s, the 6 MiB credit, the 4 ms exit, "2 % a round", Copa's < 2 ms) is now a pointer to its place there.
B3: the wake is split by who sends first. The reader's ask is a wake's or a keep-alive's to fix (M, `transport-conclusions.md` §3). A send the server starts pages an idle radio (1.28 s cycle, S, Huang Table 2.1; theory); the release starts none, since the keep-alive is off by default. Property 5's wake clause is dropped, and `design.md` T1's line and `link-conditions.md`'s row are corrected with it.
m2–m6 as written. Sources fetched again and matching their pins: Hassan, Huang, Flach, WireGuard, draft-07.
Checks: check_links shows the same 3 unresolved as the base; the transport line doc is trimmed to 12 288 B. The gate stops at its WASM prerequisite in this container; CI did not run.
For the owner: moving between towers stops data for about a tenth of a second, too short to make the sender drop its speed except in rare long cases. The radio's wake-up wait happens on the phone before a request leaves, so a wake or keep-alive fixes it, not the controller choice. The two real threats to the controller stay the deep queue and the silent slowdown. The five-property short list stands, with one clause removed.
