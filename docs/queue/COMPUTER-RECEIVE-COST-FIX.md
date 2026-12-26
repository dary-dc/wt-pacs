state: done
started: 2026-12-26 06:18 UTC
heartbeat: 2026-12-26 07:52 UTC
by: j4AbD6ou
outputs: claude/computer-receive-cost, 6faa7cbba, PR 922

## Resume

2026-12-26 07:45 UTC: all pushed at 6faa7cbba; CI gate run 51916253626 finishing; next: ledger.py done
2026-12-26 07:34 UTC: rows 9d21f98d2 and f7c9ef3c1; results, §6, §7 pushed; next: docs/native/design.md Open 7 line, docs/lines/native.md, line-doc size on merged tree, ledger.py done
2026-12-26 07:23 UTC: CI gate green at 030393e1a; Linux job of run 51908358469 running (~70 min expected); next: its artifact, summary, §5.4, §6, §7, design line
2026-12-26 06:54 UTC: CI gate green at 030393e1a (run 51909839298); Linux job of run 51908358469 running; next: its artifact, summary, §5.4, §6, §7, design line
2026-12-26 06:34 UTC: macOS rows f7c9ef3c1; release-v0 merged in 030393e1a (PR 922 was dirty; server tests 206 pass on it); Linux job of run 51908358469 running; next: its artifact, summary, §5.4, §6, §7, design line
2026-12-26 06:31 UTC: macOS rows pushed f7c9ef3c1 (quinn 143 vs chrome 99, server 1.06 cores: lower bound; 0 stalls); Linux job of run 51908358469 still running; next: its artifact into lab/recv-cost/rows/, summary, §5.4, §6, §7, design line
2026-12-26 06:30 UTC: addendum 4911eb3c2; rerun 8e7988e95 running as run 51908358469 (Linux, macOS); next: artifacts into lab/recv-cost/rows/, run.py summary, §5.4, §6, §7, native design line; container gate cannot run (WASM pkg missing), read CI
2026-12-26 06:20 UTC: addendum 4911eb3c2 pushed before the counted run; rerun pushed 8e7988e95 (Linux, macOS; arms at server default, quinn-ack10 on Linux); next: wait for the computer-receive-cost run at 8e7988e95, download artifacts into lab/recv-cost/rows/, run.py summary, write §5.4, §6, §7, native design line
2026-12-26 06:18 UTC: claimed. Next: the brief.

## Result

COMPUTER-RECEIVE-COST-FIX done 12-26: B1, M1, m1 of COMPUTER-RECEIVE-COST-REVIEW closed on `claude/computer-receive-cost` (PR 922). §3 addendum pushed at `4911eb3c2` before the counted run (51908358469 at `8e7988e95`, Linux and macOS, 7 rounds, 126 fills, every frame exact). Every arm runs against the server at its default; `quinn-ack10` is Linux's named extra arm.
Measured, `loop-250k`: on macOS Chrome reaches 99 × 10⁶ B/s, `quinn-apple` 152 (1.54×, 7 of 7 rounds) and `quinn` 143 (1.44×, 6 of 7). The server binds there (1.05–1.06 of a core), so these figures are lower bounds on the client. On Linux Chrome reaches 189 and quinn 430.
Verdict: §6's macOS case stands and is no longer "weakly". The rule's "not server-bound" is read by §4's else-clause, which makes a bound ceiling a lower bound on the client; the review should check that reading. Windows is not rerun and its "none" holds.
Stalls: 0 of 56 loopback fills at the server's default, 7 of 56 at one ACK in 10, across both runs (Fisher p = 0.006, derived). The cause is not separated. By the brief's rule §5.1 holds 4 stalls, not the review's 7.
M1: Chrome's numbers move under 10 % except Linux `loop-250k` (+17 %, two runners, the cell where Chrome overflows). Chrome's 2.0× sends persist at the default (1.91×), which is RECEIVER-OVERRUN-SENDS's work. Nothing new to act on.
Also done: release-v0 merged in at `030393e1a` because PR 922 conflicted with it. CI's gate is green at `6faa7cbba`. The container's gate stops at the WASM prerequisite (log in the ledger).
For the owner: on a Mac, Chrome tops out just under a gigabit a second on a cloud machine, and a native receiver takes in about half as much again. That helps only on a link faster than Chrome's limit.
