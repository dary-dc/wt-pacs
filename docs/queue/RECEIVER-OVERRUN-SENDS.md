state: done
started: 2026-12-26 03:37 UTC
heartbeat: 2026-12-26 03:49 UTC
by: 9iMZ9F9k
outputs: claude/receiver-overrun-sends, 2cb4e2ca1, PR 958

## Resume

2026-12-26 03:49 UTC: run 51892192452 rows and results pushed; next: draft PR into claude/release-v0, line doc, line-doc size check on merged scratch tree, done
2026-12-26 03:45 UTC: counted run 51892192452 at 864f53d43 started (protocol 73b0dc1b1); next: download artifact receiver-overrun-sends, commit rows to lab/overrun-sends/rows/, write §4, verdict, design line, line doc, PR into claude/release-v0
2026-12-26 03:42 UTC: protocol pushed 73b0dc1b1 (docs/transport/evidence/sends-to-a-receiver-behind.md); driver lab/overrun-sends/run.py + workflow written locally, smoke-testing before pushing the workflow (which starts the counted run)
2026-12-26 03:37 UTC: claimed. Next: the brief.

## Result

Done: does the loss bound stop the server sending every byte twice to Chrome on a Linux loopback, and why does it?
Protocol pushed at 73b0dc1b1 before the counted run; run 51892192452 at 864f53d43 (ubuntu-24.04, Chrome 158, 800 x 250 KB, bbr / bbr-bound / cubic interleaved, 7 rounds, 21 of 21 fills exact).
Measured: every packet the server declared lost was dropped by the reader's 2 MiB socket (lost = socket drops = RcvbufErrors in all 21 fills; rmem_max 1 MiB, doubled).
Sent per packet needed, median [min-max]: bbr 1.951 [0.994-2.058]; bbr-bound 1.037 [0.994-1.091] at 0.999 of bbr's fill time; cubic 1.003 at 0.934.
Verdict: the decision's first row holds (bbr-bound <= 1.05x, fill within 5 %). Scope: one runner, loopback, a reader slower than the server by >1 Gbit/s; nothing about Wi-Fi or phones.
No fix row appended: making bbr-bound the default is the owner's open item (docs/transport/design.md §Open, "keep it, or bbr-bound"), and its cells on file cost elsewhere (CoDel 2.3-3.2 % vs a 2 % bar; +375 ms on an ask at 4 % loss); this cell joins that item's evidence.
Outputs: docs/transport/evidence/sends-to-a-receiver-behind.md, one line of docs/transport/design.md, lab/overrun-sends/ (driver, rows, workflow), lab/recv-cost/run.py copied unchanged from PR 922. Draft PR 958 into claude/release-v0.
Gate: --quick in the container stops at its prerequisites (no built WASM client); CI's gate did not run on the PR at the time of writing. Line docs within 12 288 B on the merged tree.
Plain words: on a fast Linux machine, Chrome's 2 MB network inbox overflows because bbr keeps pushing, and the server resends what the system threw away; bbr-bound or cubic stop it at no cost in time here. Phones and Wi-Fi are not affected.
Owner decision: whether bbr stays the default (design.md §Open), now with this cell.
