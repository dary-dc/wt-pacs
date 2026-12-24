state: done
started: 2026-12-24 16:08 UTC
heartbeat: 2026-12-24 16:10 UTC
by: yM1G8Uqk
outputs: claude/memory-budget-from-device 83db7ad05, PR 820; findings 43463e1be

## Resume

2026-12-24 16:08 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/memory-budget-from-device` `acc6f2a7b` (PR 820), docs only: B1 closed, no blocker.
Recomputed from the code at the tip (*derived*; `window.rs`, `view.rs` `decoders`, `decode.rs` `payload`, `transport.rs`; `dbts_b_max`
3328 × 4096, 10 of 16 bits): AV1 copy N × 4P = 156 MiB; floor 15 + 52 + 26 + 73 + 208 = 374 MiB, 426 on AV1, three coded frames;
coded frames K + N = 7; totals 412 ("some 410", 64/412 a sixth) and 568 ("some 570", a ninth); rule 5's two and four frames' worth. All agree.
m1-m4 each taken in a line. Nothing outside the brief; no queue names in docs. Fast-forward onto `claude/release-v0` (`c5089e005`):
line doc 11 678 bytes, check_links 3 unresolved as base. Gate not run (docs only).
New minor n1: §7's recommendation still says "re-decoding frames it let go"; at the default (no cache) it is a fetch.
Line doc updated at `83db7ad05` (one clause). Findings: `docs/queue/MEMORY-BUDGET-FROM-DEVICE-FIX-REVIEW/findings.md`.
Ready to merge: `claude/memory-budget-from-device`, `83db7ad05`. Not merged (the row's output).
In plain words, for the owner: the fix counts the memory the earlier review found missing, and every number on the page now
follows from the code; the design is ready for you to merge when you choose, with one sentence in its summary to tidy later.
