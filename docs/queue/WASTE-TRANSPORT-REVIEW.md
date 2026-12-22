state: done
started: 2026-12-22 16:14 UTC
heartbeat: 2026-12-22 16:17 UTC
by: GzGoGayJ
outputs: claude/work-ledger a8fdbf778: findings, fix rows WASTE-TRANSPORT-FIX(+REVIEW); reviewed claude/waste-transport 3c0a0e7a4, PR 631

## Resume

2026-12-22 16:16 UTC: 16:35 read page, rows recomputed (summary.py matches §6), sources checked. Findings so far: memory rise same on loopback first sessions (not slow-link), relay drops 47-64% at MTU 1200 unnamed, send_window quote not verbatim, loopback loss unreported. Next: gate --quick, findings file, fix rows, done
2026-12-22 16:14 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge; fix rows WASTE-TRANSPORT-FIX and its review appended. Findings: `docs/queue/WASTE-TRANSPORT-REVIEW/findings.md`.
Read blind: `claude/waste-transport` at `3c0a0e7a4` (PR 631). Held: the protocol and each amendment pushed before its rows (commit times against each row's `t`); `summary.py` recomputes every §6 median from 144 visits, 0 misses; Williams-square order in every run; quinn sources (MTU 1452, 10 MB send_window, 24 segments) checked against the crates.
Blockers: B1 the memory held is not shown to be the slow link's: a fresh server's first loopback session rose as much (15.3–16.3 MB exact, 8.8–10.9 view) as through the relay (16.1, 11.3), so "on a slow link" in the page, design.md and the line doc is mis-scoped and the lever's effect on a fast link is unmeasured. B2 the relay run's link unnamed: 46–77 % (view) and 58–64 % (exact) of datagrams sent declared lost, MTU 1200 in 33 of 36 visits. B3 the send_window quote is not verbatim (an older quinn's wording).
Minor: loopback loss unreported (all six split-exact WT visits); floor arithmetic (1430 B max, not 1422); tick resolution of the user/kernel split; a source path not in the repo; code reading unlabelled; a decided item under design.md's Open.
WINDOW-FOLLOWS-CWND-FIX's brief gets a fast, lossless form beside its three.
Gate: not runnable in this container (WASM prerequisite missing; nothing installed); no product code in the change; comment budget ok. Line doc left to the fix row (not this row's branch).
Plain words: the CPU answer holds — QUIC's per-packet work is the price of WebTransport. The memory waste is real but larger in scope than written: the server parks the 10 MB window even on the fastest link, so its fix must be tested on a fast link too.
