state: done
started: 2026-12-03 20:46 UTC
heartbeat: 2026-12-03 20:49 UTC
by: KMyuh4LV
outputs: claude/window-v1 61b1f7638 (docs/design/window.md §Re-review (WINDOW-ONE-PAGE-FIX-REVIEW), docs/lines/client.md); no PR (none asked), nothing merged
## Resume
Done. Nothing left. M1 and M2 are minors for the page's next edit; no fix row appended (no blocker).
## Result
* **No blocker: B1, B2, N1, N2 closed by the fix's commits alone** (f792ae706 on the page, 3c0b857a7 on numbers.py: only the FIX line added).
* B1 (derived, reproduced): first pass at 20 Mbit/s ~3.9 s from the first picture, 1.2 s with the opening window held (2.8 s),
  the proposal's no-wait start ~4.2 s after the open; today has none.
* B2 (derived, reproduced): today's jump at G 8 0.36 / 1.01 / 1.66 s at 20 Mbit/s (first / mean / last of a group), the proposal
  0.36 s wire, ~0.14 s device needing §13.4 step 4. Measured J1 (584, 1521 ms), J2 (quoted verbatim), KEPT-READ (376 / 254 / 170 ms)
  checked against their status files; links (LTE 50 Mbit/s RTT 38 ms, LOSS 20 Mbit/s) and host named.
* N1: Amendment 10 quoted verbatim twice; the added Amendment 11 note is beyond the four, declared, and accurate. N2: W 16 at G 8.
* M1: "~30 frames short" misreads KEPT-READ (frames 0-39 held, jump to 49: ~10 short; 30 is the distance past the decode part);
  in the page before the fix too (§Why it is built and off today) and copied by the fix. M2: LOSS's x1.41 cause is derived in
  KEPT-READ but set under "measured"; dbts_c1's 376/254 ms is LTE only, unsaid.
* Fixtures and limits: none run. The page's inputs are dbts_b1's AV1 view (50 slices, G 8 today) on one phone's decode rate
  (measured) and assumed link rates; the measured jumps are dbts_b1-q8-g8 and dbts_c1-q8-g8-cut on one 4-vCPU cloud container,
  software decode, a userspace relay; no phone, real link or ultrasound. Gate: not run whole (docs only; it stops at the WASM
  client's build prerequisite); its links and personal-path checks pass.
* Owner decision: none.

*For the owner:* the page's two wrong numbers are now right, and I redid the arithmetic to check. On a slow link a reader who starts
at the first picture still waits about four seconds over a first read-through; the proposal helps only a reader who starts a few seconds
later. The jump row now compares today's release and the proposal by the same calculation for the same phone, with the cloud
measurement kept apart beneath it. Two small slips remain: the earlier test's download-ahead stopped about ten slices short of the
jump, not thirty, and one quoted cause is a calculation, not a measurement. Neither changes a decision.
