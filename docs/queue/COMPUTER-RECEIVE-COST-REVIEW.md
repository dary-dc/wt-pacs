state: done
started: 2026-12-26 03:27 UTC
heartbeat: 2026-12-26 03:33 UTC
by: LYxcgZ1Z
outputs: claude/work-ledger, docs/queue/COMPUTER-RECEIVE-COST-REVIEW/findings.md; PR 922 at d6013f775 reviewed, not merged

## Plan

Decides: whether `claude/computer-receive-cost` (PR 922, `d6013f775`) is ready to merge or needs fix rows. Blind (by: oqXiSG5w wrote the work; this session none).
1. Pre-registration: the page's protocol commit `19cc754d8` precedes the counted runs' commits (`1ea78a882`, `9072a2d51`); diff the protocol section from 19cc754d8 to the tip for changes after the runs.
2. Rows: `lab/recv-cost/rows/` against the page's §5 — recompute every quoted ceiling, CPU per 10^6 B, ratio and the 2.0x sends with a script of my own.
3. Arms at their best: the quinn client's stream/connection window vs BDP, URO/GRO/fast-apple-datapath printed in rows, the ACK-rate arm; Chrome's launch flags (no feature flags, defaults) in `lab/recv-cost` and the workflow.
4. Claims inside fixtures (runners, loopback, no cross-runner times); saturation named.
5. Code: the `--peer-ack-every` lever and its tests, a mutant redone; the workflow follows §Rules (push-only trigger, contents: read, pinned actions); nothing outside the brief changed.
End: "ready to merge: branch, commit", or fix rows + reviews appended to the queue file.

## Resume

2026-12-26 03:33 UTC: findings pushed (docs/queue/COMPUTER-RECEIVE-COST-REVIEW/findings.md), fix row + review appended. Next: ledger.py done.
2026-12-26 03:28 UTC: 03:41 UTC: plan pushed; rows recomputed (all page numbers match). Finding: every stalled quinn fill is an arm at --peer-ack-every 10 (Linux, macOS); ack2 none. Next: lever test + a mutant in /tmp/claude-0/rev (cargo test -p series-server --features lab-levers peer_ack_every), run.py Chrome flags, workflow, result.
2026-12-26 03:28 UTC: 03:40 UTC: plan pushed; rows recomputed (all page numbers match). Finding: every stalled quinn fill is an arm at --peer-ack-every 10 (Linux and macOS); ack2 has none. Next: rerun lever test + a mutant in /tmp/claude-0/rev (cargo test -p series-server --features lab-levers peer_ack_every), read run.py Chrome flags, workflow, then result.
2026-12-26 03:27 UTC: claimed. Next: the brief.

## Result

Reviewed blind: `claude/computer-receive-cost` at `d6013f775` (draft PR 922). Not ready to merge. Findings: `docs/queue/COMPUTER-RECEIVE-COST-REVIEW/findings.md`.
Holds: the protocol was pushed at `19cc754d8`, before the counted runs. Every number in §5 and §6 recomputes from the rows (scripts beside the findings): 154 fills, all frames exact. The lever's test passes, and a mutant redone fails it (1623 ACKs at the default against 1668 with the call removed). The workflow follows the rules, and CI's gate is green. Chrome ran with no flags beyond a fresh profile.
B1 (blocker): on macOS, the quinn arm that decides the verdict was below its best on ACK rate. On Linux, one ACK in 10 is slower than quinn's default (395 against 443 × 10⁶ B/s at 250 KB). All seven slow quinn fills in the rows are at one in 10, and the default has none in 14 fills. macOS ran only the one-in-10 arms. The rows tie the "cause not found" stalls to that ACK rate, by association only.
M1: Chrome's arm also ran against the server with the lab flag on. Nothing sources the page's claim that this leaves Chrome untouched.
Appended: COMPUTER-RECEIVE-COST-FIX reruns macOS and Linux with every arm at the server's default, under a pre-registered addendum, with stalls counted by ACK rate. Its review follows it.
For the owner: the earlier Mac result ("native is a little faster, weakly") may be an artifact of our test setting. One setting made our native program stall now and then, and on the Mac we only tested with that setting on. The follow-up reruns it without the setting, before anything is built for Macs.
