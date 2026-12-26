# REORDERING-ON-QUINN-FIX-REVIEW: findings

Reviewed 2026-12-26 by a session that wrote none of the work (cRHACosS; the page XDbRG1ir, its review A5FgSuYi, the fix
5egfwqXg). Under review: `claude/reordering-on-quinn` 7b68ddb2f, PR 960 (draft into `claude/release-v0`, which it contains);
the fix is 837b519c7, 691ffc2a8, 7b68ddb2f on top of the reviewed 140a087d9.

## Checked, and holds

* **Recomputed** (*measured*, rows.tsv, 168 rows, by an independent script, not the fix's `end_rtt.py`):
  B1: `bbr stock r2` 1.163 sent for each datagram a clean Cubic fill needs (1.15–1.19, 7/7; 253 losses a session),
  `bbr p12 r2` 1.005; `bbr stock r10` 2.66, `p12` 1.60, fill 3 374 → 1 735 ms (halved), 2.67× of BBR j0's 1 263 ms.
  B2: the end smoothed RTT, raised less stock paired by round: BBR p12 r2 +47 (+30/+52, 7/7), p12t5/4 r2 +40 (+33/+83, 7/7),
  p12 r10 +58 (+11/+102, 7/7), p12t5/4 r10 +25 (−7/+78, 6/7); j0 and loss1 none. Every cell of §7's new table matches.
  Cubic r2's two higher rounds are rounds 4 and 5 (+54 to +63, fills 1 410–1 421 ms), as the page says.
  `end_rtt.py rows.tsv` reproduces the committed `end_rtt.txt` byte for byte.
* **The fix's correction to the review stands:** BBR p12t5/4 r10 (81–148) overlaps stock (69–88); paired differences are
  the right figure. The review's "Cubic's end RTT does not move (76–83)" missed rounds 4–5 at r2 (142, 145); the page says so.
* **m1:** `cubic p12 loss1` −3.37 %, the largest; "within 3.5 %" holds. **m2:** design.md names Cubic (156 → 35 at r10).
* **"~40–60 ms" in §8 and design.md** is the fixed `packet_threshold` 12 arm (+47, +58); §7 and §9's "25 to 60" include
  p12t5/4 r10's +25. Consistent.
* **Nothing else changed:** 140a087d9..7b68ddb2f touches the page, its two new files, design.md's one line and the line
  doc's one row; no code, `lab/` or other doc. Corrections dated in place, the old wording quoted.
* Line docs within 12 288 bytes (transport.md 12 283) on the branch, which already contains `claude/release-v0`.
  Comment budget ok. CI on 7b68ddb2f green (gate product, lab, native, deploy, parts, gate-passed). The local
  `gate.sh --quick` stops at its prerequisites (no WASM package built in this container): `gate.log`.

## Minors (none blocks; for the end-of-file gathering row)

* n1. §7's end-RTT table's loss1 cells under p12 give no (min/max), unlike its header (`82 · +0, 0/7`).
* n2. "1.16 sent for each byte needed" is against a clean Cubic fill (line 167); against BBR's own clean fill it is 1.15.

## Verdict

No blocker. ready to merge: claude/reordering-on-quinn, 7b68ddb2f
