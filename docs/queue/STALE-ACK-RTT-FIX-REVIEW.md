state: done
started: 2026-12-26 16:49 UTC
heartbeat: 2026-12-26 16:57 UTC
by: bpv1boGH
outputs: docs/queue/STALE-ACK-RTT-FIX-REVIEW/findings.md; ready to merge claude/stale-ack-rtt 453d084cb (PR 998)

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

Done, blind, no blocker. **Ready to merge: `claude/stale-ack-rtt`, `453d084cb`** (PR 998). Findings: `docs/queue/STALE-ACK-RTT-FIX-REVIEW/findings.md`.
RFC 9002 quoted at its lines: §5.1 (326–331) says when a sample is generated, with no MUST to take one; §5.3 (426–432) calls a delay above max_ack_delay "effectively part of path delay": guidance, not a MUST. Its MUSTs (444–449) hold unchanged. The patch's test is the reported delay > `pto(Data)` (§6.2.1's PTO, no backoff), read in quinn-proto 0.11.19 with the four patches applied.
Dropped samples (measured, recounted from the events files): 10, each the outage's length (4.99–5.03 s, 11.95 and 12.89 s); none was the path's.
Protocol pushed 15:45:18 at 6e45426a6, before run 51970457378 (15:47:20, the only one). Seeded server order and every number of `both` and `silent` recomputed from the rows. rounds.py's median of 6 is the lower one; the conclusions don't change.
Server tests rerun (196 pass) and the three mutants redone: each fails a test. A fourth mutant survives: threshold peer_max_ack_delay. CI gate green at 453d084cb. Nothing changed outside the brief.
D1 (derived): a peer stall that repeats above a whole PTO on every ACK would cost a spurious probe per hold, not a crawl. No peer in the repo shows one, so nothing to do now; a phone sitting with the quinn trace can count held lines outside outages.
Minors for the gathering row: m1 (the surviving mutant: a test gap), m2 (say "lower median"), m3 (patch_crate.sh header order), m4 (late test weak under `<`). No line doc edited: a review has no output branch.
For the owner, in plain words: the fix ignores only an acknowledgement the phone says it held longer than the server's retry timer. Every one it ignored in the test was an outage, not the network. The run was registered before it ran, and its numbers check out. It is ready to merge. The one case it could get wrong (a phone that stalls that long on every acknowledgement) has not been seen. If it happens, it costs a few extra packets, not a slow connection.
