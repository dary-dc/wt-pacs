state: done
started: 2026-12-23 07:00 UTC
heartbeat: 2026-12-23 07:06 UTC
by: fJnGnCDF
outputs: claude/work-ledger docs/queue/DISK-FILLS-FIRST-FIX-REVIEW/ (findings, smoke rows, gate.log); PR 678 not merged; DISK-FILLS-FIRST-FIX-2 appended

## Resume

2026-12-23 07:05 UTC: 07:12 smoke rerun reproduces the fix's rows byte for byte (de6b88d19); injected re-read moves the measure to 1.26, mutant without overhang 1.94. Next: gate --brief in /home/user/wt-fix, findings (B1: M1's fill cost misquoted), fix rows.
2026-12-23 07:02 UTC: 07:10 diff read; figures recomputed (all hold but M1's fill cost: +0.7–0.9 % quoted, source's 8 cells +0.7 to +11.2 %). Smoke rerun running in /home/user/wt-fix -> /home/user/smoke-out. Next: smoke rows, mutants, ADR/line doc, findings.
2026-12-23 07:00 UTC: Claimed 07:01; read findings and fix status. Next: diff 1062edaf6..e121c3e24 on claude/disk-fills-first, recompute, smoke rerun, findings.
2026-12-23 07:00 UTC: claimed. Next: the brief.

## Result

Done 12-23: PR 678's fix (`claude/disk-fills-first` at `e121c3e24`) read against the review's findings; not merged, not ready.
B1–B4 and m1–m4 closed: every changed figure recomputed (card 500 / 97 / 33; NVMe t_lat 52 µs, f* 43 kB; §2's NVMe rows; crossing ~283 kB at a 10 % bar, 164 kB gains 16 %; §3's 39 ms, 1.8 / 5.2 MB), no stale figure outside the struck text, nothing outside the brief changed.
B4's smoke rerun (4-vCPU cloud container, 16 GiB, virtio disk, 20 GiB series, untimed, one round, no pressure) matches the fix's byte counters exactly; read twice 1.00 in six cells. Mutants on the rows: half the fills re-read reads 1.26 (hand 1.257), the overhang term removed 1.94: the measure moves.
One blocker, B1: §3 cites row 171's fill cost of a smaller send window as "+0.7 to +0.9 %"; the source says "+0.7–1.4 % at 18 Mbit/s … and +5–11 % at 103 Mbit/s", "a fill 30–210 ms longer". m1: read twice is 1.0 by construction at the fewest sessions and can sit under 1 when the kernel shortens the advice.
DISK-FILLS-FIRST-FIX-2 and its review appended. Gate stops at its prerequisites here (no wasm build in this container); line-doc size passes. The line doc is left to the fix row.
Findings and rows: docs/queue/DISK-FILLS-FIRST-FIX-REVIEW/ on claude/work-ledger.
Plain words: the corrected page holds up: its numbers recompute, and the new "read twice" counter reads 1 when nothing is re-read and rises when something is. One quoted number is wrong: shrinking the send window to save memory slowed the fill by 5–11 % at the page's own 103 Mbit/s, not under 1 %. That is a one-paragraph fix before it is ready to merge.
