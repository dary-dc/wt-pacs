state: done
started: 2026-12-26 01:28 UTC
heartbeat: 2026-12-26 01:36 UTC
by: U6jRDMMZ
outputs: claude/work-ledger, docs/queue/SERVER-QUIC-STACK-REVIEW/findings.md, dc09d7398; PR 935 not merged

## Plan

Decides: whether `docs/transport/server-quic-stack.md` (72f87eb50, PR 935) holds as written: ready, or fix rows.
Blind (§Reviews): this session wrote none of the work. Read it against SERVER-QUIC-STACK's brief and plan.
Steps: (1) every quote re-read at its source (crates at the pinned versions, RustSec, repos), every count recomputed
(stack-bound lines, our patch); (2) the quinn-vs-controller split checked in quinn-proto's source (pacer, `Controller` trait);
(3) an advocate for staying and one for leaving, each a subagent that wrote none of it, each told to make its side's best case
and name what the page gets wrong against it; (4) findings, blockers with fix rows and their reviews appended to the queue file.
Output `docs/queue/SERVER-QUIC-STACK-REVIEW/findings.md` on the ledger; not merged. Theory only, nothing run.

## Resume

2026-12-26 01:31 UTC: 01:50 plan pushed; sources re-read (crates at pins, RustSec, crates.io), counts recomputed: websocket.rs names wtransport::Identity and server.rs/link.rs (page §2 says none), quinn is 0.11.11 not 0.11.12; two advocates running; next: findings.md on the ledger, queue fix rows if a blocker
2026-12-26 01:28 UTC: claimed. Next: the brief.

## Result

Blind review of `docs/transport/server-quic-stack.md` at `72f87eb50` (PR 935), theory only; sources re-read 2026-12-26 at the pins (crates.io tarballs, RustSec, crates.io API); an advocate for staying and one for leaving, each a subagent that wrote none of it. Findings, advocates: `docs/queue/SERVER-QUIC-STACK-REVIEW/` on the ledger. Not merged (the row's rule). Not ready: one blocker.
* Holds at source: BBR's "Experimental!" label, Cubic the default, quinn's pacer fed the window (1.25×) not the rate, noq's rate-first pacer, noq's same re-rank gap, every 2026 advisory patched at our pin, the stack-bound line counts.
* B1: quinn-proto has no spurious-loss signal; noq's trait has one and its (non-experimental) Cubic undoes the cut. Our own measurement on quinn's Cubic (lab relay, no radio) puts one wrongly declared loss at 4.2× the fill under ±2 ms reordering. So the page's split "what quinn denies binds a BBR, not Cubic" is wrong on this point.
* Majors: D ports four quinn patches, not three; C's pacer is about 70 lines and a signature change, not one branch; the trait lacks lost packet numbers rather than per-packet sends; `websocket.rs` uses wtransport's Identity and server.rs helpers; no resets column; wtransport advertises only pre-draft-06 ids. Minors m1–m7 (quinn is 0.11.11; 0 of 40, not 80).
* Appended: SERVER-QUIC-STACK-FIX (due now) and SERVER-QUIC-STACK-FIX-REVIEW. CONTROLLER-DECISION should read the fixed page. The line doc lives on the work branch (not this row's to push); the fix row updates it.
For the owner: most of the page holds, but quinn itself, whatever controller it runs, cannot undo a slowdown caused by out-of-order packets, which noq can; that must be weighed before "stay" stands.
