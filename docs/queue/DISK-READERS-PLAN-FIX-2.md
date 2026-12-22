state: done
started: 2026-12-22 21:51 UTC
heartbeat: 2026-12-22 21:54 UTC
by: nHi36U1e
outputs: claude/disk-readers, 461b927e0, PR 648

## Resume

2026-12-22 21:52 UTC: M6 (option a) and m5 pushed at 2c79149f2 on claude/disk-readers; next m4 synthetic cases in docs/queue/DISK-READERS-PLAN-FIX-2/ on the ledger, then line doc, gate, done
2026-12-22 21:51 UTC: claimed. Next: the brief.

## Result

M6, m4, m5 closed on `claude/disk-readers` `2c79149f2` and `461b927e0` (PR 648 updated); nothing timed.
M6, option (a): a 16-frame fill session opens with 1 to 2 misses before any advice (6.3–12.5 %, derived), so it cannot
test the ADR's 1.1 % steady state; prediction 4 is dropped, the page's §The fill says why, `summary.py` prints the
fill's miss share without a verdict. (b) was not taken: subtracting a fixed 2 from an opening of 1 to 2 biases low,
and at 1 session one miss is 7 % of 14 reads.
m5: the forced `--plan` no longer prints "a fill's 32"; `--plan` run in both regimes (forced, and past RAM on this
container's 16 GiB: "a fill's 16").
m4: synthetic `b1warm` and `aawide` (ledger `docs/queue/DISK-READERS-PLAN-FIX-2/`): the `A2` gate reverted keeps
`s1 A2 r1`; the smaller resolution taken turns `aawide`'s ring-against-pool p50 from tie (30.8 %) to RESOLVED (1.8 %).
Both killed. The old summary on `b1` printed `fill1 miss share 6.25% REFUTED`; now no verdict.
Fixtures: synthetic rows only, not measurements. Gate `--quick` stops at prerequisites (no WASM client here); its
runnable steps by hand: comment budget ok, line docs within 12 288 bytes (codecs 12 286), links 3 unresolved (the
same 3 as before), no personal path, `run.sh` parses.
For the owner: the plan no longer asks the short fill sessions a question they cannot answer; whether a smaller fill
window helps at scale needs longer fills, which this plan does not propose. Next: DISK-READERS-PLAN-FIX-2-REVIEW.
