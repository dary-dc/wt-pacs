# WASTE-TRANSPORT-UNITS-REVIEW: findings

Blind (this session wrote none of PR 631). Read: `ef6590a62..65855e8c4` on `claude/waste-transport` (three files, docs
only), against `docs/queue/WASTE-TRANSPORT-FIX-REVIEW/findings.md` n1–n4 and the row's brief. Every changed number
recomputed from `lab/transport-waste/rows` (`hwm_rise_kb` ÷ 1024 for MiB, × 1.024 ÷ 1000 for MB, medians and ranges per
series and arm; frame sizes from `lab/transport-waste/sizes.json`). *Derived* throughout; no run.

## Held

* **n1.** Relay medians in MB: view WT 11.81, L-on 11.73, L-cwnd 3.88; exact WT 16.92, L-cwnd 12.54 (page 11.8, 11.7,
  3.9, 16.9, 12.5). Loopback fresh-server rows (round 0 of `counted`, `split`): exact 15.29–16.33 MiB = 16.04–17.12 MB,
  view 8.80–10.88 MiB = 9.22–11.40 MB (page 16.0–17.1, 9.2–11.4). Idle 2.57 MiB (2.6). Products at 5 000: 84.6, 62.7,
  59.1, 19.4 GB (85/63/59/19). The MiB labels sit on every `hwm_rise_kb` figure quoted alone; none left as bare MB.
  Amendment 4's verdicts do not move.
* **n2.** Floors: exact frames 2.080–2.198 MB, view 0.449–0.485 MB. Relay 16.92 ÷ 2.30 = 7.4, 11.81 ÷ 0.585 = 20.2
  (7×, 20×). Loopback 16.04 ÷ 2.30 = 7.0 to 17.12 ÷ 2.20 = 7.8; 9.22 ÷ 0.585 = 15.8 to 11.40 ÷ 0.485 = 23.5 (7–8×, 16–24×).
* **n3.** The plain words (§7, `design.md`) say "a fresh server's session holds 9 to 17 MB of memory"; the frames as
  cause left to §6's theory. **n4.** 699.3–708.7 ÷ 2 = 349.7–354.4: 350–354 in both tables.
* Nothing outside n1–n4 changed (word diff read whole); each correction a dated note where the text was.
  `scripts/comment_budget.sh` green; no code touched, gate not run (docs only).

## Minor (no verdict, ratio or decision moves; one fix row appended)

* **m1 · A double rounding (the fix's).** `transport-waste.md` 222 and 260 give L-on's exact median as 17.0 MB; the
  rows' median is 16 552 KiB = 16.949 MB, so 16.9 (16.2 MiB × 1.048576 rounded twice). Amendment 4's "missed" stands.
* **m2 · A range's floor (pre-existing, now labelled MiB by this fix).** 221: "WT 16.1 MiB (16.0–16.4)" on exact; the
  smallest row is 16 328 KiB = 15.95 MiB, so 15.9–16.4.
* Noted, nothing to do: `design.md` 117's "8.8–16.3 MiB" is the loopback fresh range; the relay's WT rows reach 16.36
  MiB (17.15 MB), still inside the "9–17 MB" it brackets.

## Verdict

n1–n4 closed and recomputed; m1, m2 are one-digit roundings in the same page, appended as WASTE-TRANSPORT-ROUNDING and
its review.

ready to merge: claude/waste-transport, 65855e8c4 (m1–m2 may land before or after, through their own row).
