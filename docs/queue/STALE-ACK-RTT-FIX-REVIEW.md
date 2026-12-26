state: started
started: 2026-12-26 16:49 UTC
heartbeat: 2026-12-26 16:53 UTC
by: bpv1boGH
outputs: (none yet)

## Plan

Decided: a blind review of `claude/stale-ack-rtt` at 453d084cb (PR 998), nothing merged. In order:
1. RFC 9002 §5.1 and §5.3 quoted at their lines; the patch's condition (reported delay > `pto(Data)`) read in quinn-proto
   0.11.19's `on_ack_received` and `pto`, with the three earlier patches applied.
2. Which samples it drops: the held ACK (outage) and any ACK a peer reports held above a PTO (a scheduler stall on a
   low-RTT path). Derive when a path's own sample is dropped; a sample the patch drops that was the path's is a blocker.
3. The protocol (6e45426a6) against the run's start (51970457378, gh api); rows' interleave by seed; the headline numbers
   recomputed from the raw rows.
4. Server tests rerun; the three mutants redone; nothing outside the brief changed; the simpler form looked for.
Ends "ready to merge: branch, commit" or fix rows appended with their review.

## Resume

2026-12-26 16:53 UTC: RFC 9002 §5.1/§5.3 quoted; patch read in quinn-proto 0.11.19; protocol 6e45426a6 pushed 15:45:18 before run 51970457378 (15:47:20, the only one); seeded order and both's numbers recomputed (rounds.py's median is the lower one). Next: server tests and the three mutants in /tmp/wt-rev (cargo test held/late), then findings
2026-12-26 16:49 UTC: claimed. Next: the brief.

## Result
