state: done
started: 2026-12-27 00:36 UTC
heartbeat: 2026-12-27 00:41 UTC
by: gYfZpZWM
outputs: claude/work-ledger 69350d0b8f (findings); PR 1019 not merged

## Plan
Decided: blind review of PR 1019 (`claude/cubic-on-a-deep-queue` 60fde01df), theory page only, by §Reviews.
1. Every source quoted verbatim checked against its origin (RFCs, quinn's trait at the pinned version, IMC 2012, files on record).
2. Every derived number recomputed from its stated inputs (jump 914/189, 215, 1710/1037, Wi-Fi, wired, the x10 step).
3. The candidate's rule read against quinn's `Controller` trait at the repo's pinned version: can it be built on the public trait only.
4. The brief's checklist: each place (window, receive window, asks, network) and each refuting case covered; no fixed cap; what a wrong reading does.
5. Nothing outside the brief changed (diff: page, design.md one line, line doc); line-doc size on the merged tree.
Ends "ready to merge: branch, commit" or blockers with fix rows; findings in docs/queue/CUBIC-ON-A-DEEP-QUEUE-REVIEW/findings.md.

## Resume

2026-12-27 00:36 UTC: claimed. Next: the brief.

## Result

Done, blocker found: PR 1019 (`claude/cubic-on-a-deep-queue` 60fde01df) is not ready to merge. Findings: `docs/queue/CUBIC-ON-A-DEEP-QUEUE-REVIEW/findings.md`.
Holding: every cell of §1's table recomputed; quinn 0.11.19 reads (paths.rs:326, cubic.rs:102, mod.rs:1007); RFC 9330 §1, §6.3 and RFC 9438 §5.8 quoted verbatim; the on-file numbers (K1, 17.6 %, 2.5 %); three files changed; line docs within the bound on the merged tree.
B1 (theory, plus a round model in the findings folder): while the cap binds, the smoothed RTT is g × least × r̂/r, which is at or above the let-go threshold g × least on the reader's own queue. So with any noise the cap lets go after 2–2.5 s, and the 914 → 215 ms holds only at a transfer's start, not at 23 s into a fill. No test on the smoothed RTT alone tells our queue from a neighbour's; only changing our own window does (ProbeRTT-like).
M1: quinn's Cubic keeps `t` running while app-limited, so after a let-go it refills faster than today. m1–m5 are minors (the ×10 case's 250 ms recomputes to ≈231; the IMC 2012 quotes not rechecked because the fetch was refused).
Appended: CUBIC-ON-A-DEEP-QUEUE-FIX and its review. CUBIC-QUEUE-CAP-PROTOCOL now waits on the fix's review.
Line doc not touched: this review owns no branch. The gate was not run: docs only, nothing changed.
For the owner: the aim and the arithmetic hold. The safety rule that tells our own queue from someone else's is fooled by the cap itself, so it steps aside within seconds and the server is back to today's behaviour. The fix tries a short "send less and watch" probe, or retires the idea.
