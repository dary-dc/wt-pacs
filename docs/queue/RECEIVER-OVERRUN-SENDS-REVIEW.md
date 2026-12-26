state: done
started: 2026-12-26 10:48 UTC
heartbeat: 2026-12-26 10:52 UTC
by: qFVcAZLV
outputs: claude/work-ledger b47063203: findings, RECEIVER-OVERRUN-SENDS-FIX and its review appended; PR 958 not merged

## Resume

2026-12-26 10:50 UTC: rows recomputed (artifact = committed rows, every median matches), protocol 73b0dc1b1 before run 51892192452; B1: CI gate (product) red on 2cb4e2ca1, check_links: missing docs/native/evidence/computer-receive-cost.md; next: local gate on a scratch tree with the link fixed, findings, fix rows
2026-12-26 10:49 UTC: claimed; reviewing claude/receiver-overrun-sends 2cb4e2ca1 (PR 958): protocol timing, rows recomputed, scope, arms at best
2026-12-26 10:48 UTC: claimed. Next: the brief.

## Result

Done: blind review of `claude/receiver-overrun-sends` at `2cb4e2ca1` (PR 958). Not ready to merge: one blocker, fix rows appended.
Held: protocol `73b0dc1b1` pushed before run 51892192452 (started by `864f53d43`'s push, the workflow's only run); §1-§3 unchanged after it.
Held: the artifact is byte-identical to the committed rows; every median and range of §4 recomputed from the 21 rows (derived).
Held: the claim stays inside one runner's loopback; Chrome at its defaults; the arms differ only by `--congestion`.
B1: CI's gate (product) is red on `2cb4e2ca1`: check_links finds the page's link to docs/native/evidence/computer-receive-cost.md,
which is only on PR 922's branch; the product steps after it never ran. A backticked path beside `6faa7cbba` clears it (checked here).
Minors: m1 `rmem_default` is 1 048 576 in the rows, not 212 992; m2 §6's "a phone or Wi-Fi reader is not affected" is theory;
m3 `lab/recv-cost/run.py` is PR 922's `9072a2d51`, not its tip, and conflicts with PR 922 at merge (take 922's; the Chrome arm is the same).
Appended: RECEIVER-OVERRUN-SENDS-FIX (B1, m1, m2; documents only, nothing that starts the workflow) and its review.
Findings: `docs/queue/RECEIVER-OVERRUN-SENDS-REVIEW/findings.md`. The line doc is not touched: the reviewed branch is not this session's.
In plain words: the measurement is sound and its numbers check out exactly (bbr sends 1.95 copies of each byte to a Chrome
reader on a fast loopback, all of it the reader's socket overflowing; the bound brings it to 1.04 at the same speed). The
branch cannot merge yet only because a link on its page points at a document that is not in the release, which fails the gate.
