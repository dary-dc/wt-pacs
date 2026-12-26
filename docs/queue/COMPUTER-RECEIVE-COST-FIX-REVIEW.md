state: done
started: 2026-12-26 11:04 UTC
heartbeat: 2026-12-26 11:07 UTC
by: Nv1niLQr
outputs: claude/computer-receive-cost, 6faa7cbba, PR 922 (reviewed, ready to merge); findings 576eb6bb0

## Resume

2026-12-26 11:06 UTC: 11:30 UTC: rows recomputed independently (all figures, stalls 0/56 vs 7/56, Fisher p 0.0064 match); addendum 4911eb3c2 is ancestor of counted 8e7988e95, §1-§4 unchanged after; next: CI jobs at 6faa7cbba, design.md line, merged-tree line-doc size, findings
2026-12-26 11:04 UTC: claimed 11:08 UTC; next: read PR 922 at its tip against the fix brief
2026-12-26 11:04 UTC: claimed. Next: the brief.

## Result

COMPUTER-RECEIVE-COST-FIX-REVIEW done 12-26: no blocker. Ready to merge: `claude/computer-receive-cost`, `6faa7cbba` (draft PR 922, mergeable clean, CI gate green in run 51916253626). Findings: `docs/queue/COMPUTER-RECEIVE-COST-FIX-REVIEW/findings.md`.
The §3 addendum `4911eb3c2` is an ancestor of the counted commit `8e7988e95`, and §1–§4 did not change after it. Every rerun row's server is at its default except the named `quinn-ack10` arm.
The rows were recomputed by this session's own script, without `run.py`. Every §5.4 figure matches, with 126 fills and 100 800 of 100 800 frames exact. Stalls at one ACK in 10: 7 of 56. At the server's default: 0 of 56. Chrome: 0. The derived Fisher p of 0.0064 matches.
The verdict reads §4's server-bound clause as a lower bound on the client. That reading is sound and conservative: macOS quinn-apple has a floor of 152 and quinn 143, against 1.05 × Chrome's 99.
Minors for the gathering row: m1 §7 says "came from a test setting" where the evidence shows only an association; m2 Linux 32 KB Chrome sends are "1.00×" by median only, and 3 of 7 fills lost thousands of packets; m3 the Fisher test pools fills that are not independent.
For the owner: the second run fixed the Mac test. With the server at its normal settings, a native receiver took in about 1.5 times what Chrome did on a cloud Mac, in every round or every round but one. The earlier stalls went away with the lab setting off. The server was the limit, so the native figure is a floor. This is loopback on one cloud machine, not a Mac on a real network.
