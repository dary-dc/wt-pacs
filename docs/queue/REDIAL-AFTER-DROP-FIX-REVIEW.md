state: done
started: 2026-12-23 08:21 UTC
heartbeat: 2026-12-23 08:40 UTC
by: wF5Wguxt
outputs: findings docs/queue/REDIAL-AFTER-DROP-FIX-REVIEW/findings.md at f75ab1627 on claude/work-ledger; reviewed claude/redial-after-drop-fix cae9bbf35, PR 725 (not merged)

## Resume

2026-12-23 08:22 UTC: 08:30: reading PR 725 at cae9bbf35 against claude/viewer-across-drops. Next: client node tests + mutants rerun, rows recomputed with lab/redial-after-drop/summary.py, findings in docs/queue/REDIAL-AFTER-DROP-FIX-REVIEW/findings.md
2026-12-23 08:21 UTC: claimed. Next: the brief.

## Result

done, no blocker. Read `claude/redial-after-drop-fix` at `cae9bbf35` (PR 725, draft, into `claude/viewer-across-drops`); findings `docs/queue/REDIAL-AFTER-DROP-FIX-REVIEW/findings.md`.
Holds: §4's protocol and predictions (`92a670547`, 08:06:17) are in the counted run's tree (51282772359 at `cb9df960c`, 08:06:29); `summary.py` and `netlog.py` rerun reproduce `summary.txt` and `dials.txt` byte for byte; fix R+1.04–1.14 s against current R+1.96–2.15 s after a 3 s loss, 3 of 3, control the same, nothing shown failed; the current arm is the parent's downloader exactly.
Code: one subtraction in `resume()` and `tries` 5 → 6; the four client node tests pass on the branch and the merged tree; mutants redone (full wait, no wait, `tries` 5, a 60 ms floor), each caught; new test 5 of 5; comment budget ok. Nothing simpler meets the bar.
Minors m1–m5 (for the gathering row): `firstDial()` keeps the full wait and inherits `tries` 6, unstated (m1); §4 does not say the server's 9 "aborted by peer" lines are the crossing dial's own timeout close, which settles the prior review's B1 (m2); a stand-in's limit trimmed from the line doc (m3); a wall-clock test margin (m4); REDIAL-CROSSING-DIAL has no review row (m5).
Not run: `scripts/gate.sh` (no WASM pkg here); on the merged tree 39 of 44 node steps pass, the 5 others fail the same on the parent; the line-doc size step passes. The line doc was not edited: the branch is not this row's.
Ready to merge: `claude/redial-after-drop-fix`, `cae9bbf35` (into `claude/viewer-across-drops`).
Owner: the fix is small and it does what it says. When the network drops, Chrome gives up on its own connection attempt after 4 s. The viewer used to wait one more second after that, and now it tries again straight away. Measured on the same machine, the two versions taking turns, the picture comes back about 1.1 s after a 3 s cut instead of 2.1 s. Nothing else changed in what the reader sees.
