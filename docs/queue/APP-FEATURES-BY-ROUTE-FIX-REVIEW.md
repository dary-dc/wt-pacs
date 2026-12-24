state: started
started: 2026-12-24 23:15 UTC
heartbeat: 2026-12-24 23:21 UTC
by: 1s2vcMYA
outputs: (none yet)

## Plan

Decides: whether PR 838's fix (`claude/app-features-by-route` b24ed4d32, a1f558f34) closes B1, B2, M1, m1-m4 and changes nothing else.
(1) The floor: list every built-in the product's files (`client/`, not lab) call from their source at the fix's base, look each up in
MDN BCD 8.1.14 (Android WebView and Safari iOS first versions), and check the page's floor is the max and n35 lists them all.
(2) B2: n2's I-net and I-app cells and §6 item 11 name what a device must answer (the observable, the pass/fail).
(3) M1, m1-m4, C4: each against the finding; `bcd.txt` regenerated from `bcd.py` and diffed.
(4) `git diff` of the fix against its parent: nothing outside the brief. Line-doc size on the merge onto `claude/app-options`.
Ends "ready to merge: branch, commit" or fix rows. Reading only; no merge (brief: not merged).

## Resume

2026-12-24 23:21 UTC: 23:22: findings pushed (B1 URL.canParse floor 120, m1-m6), FLOOR-FIX and its review appended. Next: line doc on claude/app-features-by-route, size check on merge onto claude/app-options, done.
2026-12-24 23:18 UTC: 23:35: bcd.txt recomputed from MDN 8.1.14 (same); product files grepped for built-ins: floor 119 holds; new: top-level await in viewer.js (iOS partial to 26.6, not listed). Next: B2's cell against where-safari-holds-the-asks.md §9 §12 §13, safari-draws-the-release §5; then the rest of the diff; findings.
2026-12-24 23:15 UTC: claimed. Next: the brief.

## Result
