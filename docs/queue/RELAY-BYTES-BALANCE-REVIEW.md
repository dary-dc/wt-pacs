state: done
started: 2026-12-27 04:42 UTC
heartbeat: 2026-12-27 04:59 UTC
by: XCzZ2w7w
outputs: ledger docs/queue/RELAY-BYTES-BALANCE-REVIEW/findings.md a5b365da8; reviewed claude/relay-bytes-balance b934dbec1, PR 1057

## Resume

2026-12-27 04:53 UTC: Recompute matches (own script, all 8 row files); check passes, mutant (Pipe.offer overflow bytes not counted) fails it. Building edf816bd5 in /tmp/rnw (script /tmp/claude-0/sp/build.sh) for one visit with the server's session-path line captured; next: that visit, findings.
2026-12-27 04:43 UTC: Read the fix diff (b934dbec1) and link_impair.py's counts; next: one visit reproduced, the check's mutant, recompute.py rerun against rows on file.
2026-12-27 04:42 UTC: claimed. Next: the brief.

## Result

The parent's cause stands: both counts were bytes delivered past the relay's queue; sent = delivered + drops.
- Measured, one visit (one container, userspace relay, cellular link, edf816bd5, 64-frame synthetic series, one round): the server's own `session path` line (quinn) under bbr open: sent 87 026 packets, lost 42 789; the relay: 44 237 delivered + 42 789 overflowed = 87 026. Three of four servers wrote no line (killed before their session closed), so cubic-restart's sent is not checked against the server. Sent ÷ needed: cubic-restart 1.06 open, 1.13 jump (as the parent); bbr 2.02, 1.32.
- The new check passes; its mutant (overflow bytes not counted in Pipe.offer) fails it.
- Derived: an independent script over all eight row files gives every corrected figure but v0 scroll 1.76 (the page 1.74, a void row counted); no quoted range moves.
- Minors (m1-m5, findings.md): server counters not read by the parent; kernelDrops is namespace-wide; the check pins the client->server half only; bbr's measured range wider (1.32-2.02); the void row.
- Merge: b934dbec1 now conflicts with the base's new tip 3068beca8 in lab/release-whole/README.md's table only; keep both sides. Merged tree: comment budget, line docs, the new check ok; gate --quick stops at check_links on three links outside this change that the base fails too (gate.log); CI did not run. No line doc touched: a review has no output branch.
ready to merge: claude/relay-bytes-balance, b934dbec1 (into claude/first-flight-pause-short-queue, README conflict resolved by keeping both sides).
For the owner: the server's own record matches what the test network received plus what it threw away, packet for packet, so the corrected figures (about 6 % extra on a fresh visit, 13 % on a jump; older controllers up to twice) hold. Nothing to decide.
