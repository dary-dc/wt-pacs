state: done
started: 2026-12-24 04:11 UTC
heartbeat: 2026-12-24 04:19 UTC
by: 9tPgozwp
outputs: claude/work-ledger e37c0fc05 (findings, fix rows); not ready to merge

## Plan

Decided: whether BBR-START-UNDER-BOUND's run and verdict stand (§Reviews, measurement form). Checks, simplest first:
(1) §7 and its amendment pushed before the counted run: commit times of d756b0554, 4530b8889 against run 51492946401's start; nothing in §7 changed after it.
(2) The rows are what §7 says: arms REL/FIX/REL-B/FIX-B, cells, seeded interleave, visit counts, banners congestion=bbr-bound on the -B arms, misses.
(3) Recompute from the raw rows: bytes per byte needed per arm and cell, first-image and fill differences with intervals, the six tests, test A's +0.026x.
(4) Claims inside the fixtures (runners, shaper, two cells, first 2 s); the 1 % loss claim and "theory refuted" read against the rows.
(5) Any arm below its best: the -B arms' flag reaches the server; FIX built from the patch; read.py tests and a mutant redone.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews. Findings in docs/queue/BBR-START-UNDER-BOUND-REVIEW/findings.md.

## Resume

2026-12-24 04:11 UTC: claimed. Next: the brief.

## Result

Done, not ready to merge: fix rows appended (BBR-START-UNDER-BOUND-FIX and its review). Findings: docs/queue/BBR-START-UNDER-BOUND-REVIEW/findings.md.
Measurement checks pass: §7 at 4530b8889 pushed before counted run 51492946401 (02:36:24); the artifacts byte-identical to the committed rows and 320 traces; 160 visits, banners right, order interleaved; read.py reproduces read-run-2.md and an independent recompute (recompute.py) gives every median, count and difference of §8.
M1 (measured from the traces, bursts.py): 300-40-l1's losses come as bursts of median 11 packets (4–5 % single), not independent 1 % loss, so §8's mechanism, "§7's theory refuted" and the design line's "17 % slower fill at 1 % loss" are misread or unscoped. "46 packets lost" is 46 bytes: one small packet in a 1 301-byte first round capped a FIX-B visit at the 4-packet floor, because loss_bound.rs judges a tiny round and reads in_flight one ack batch late (derived from the code and trace): a defect of the opt-in bound.
M2 (measured): A's bytes difference is +0.026 (−0.17 to +0.29) and −0.059 (−0.18 to +0.14); the pre-registered rule's "fail" stands, but "the extra is not gone" is not shown.
Minors: two read.py mutants survive (B's baseline, test 3's margin); m2 a ProbeRtt-confounded count.
The clock patch's verdict (waits for T1) is unchanged: it rests on the cell without random loss. Line doc left to the fix row (the branch is the measuring row's).
Fixtures: GitHub ubuntu-24.04 runners, headless Chrome, kernel shaper on veth, two cells at 40 ms, ten visits a kind and arm.
For the owner: the run was done honestly and its numbers check out. But its explanation of why the loss bound slows loading on the lossy link is wrong: the test link loses packets in clumps of about ten, not one at a time, so the slowdown it reports is for clumped loss only. It also found a small bug in the bound (one tiny lost packet at the very start can shrink the sending window to almost nothing). Neither changes the advice that the faster-start patch waits for the controller decision; a fix row corrects the page and the bug.
