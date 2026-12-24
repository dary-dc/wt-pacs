state: done
started: 2026-12-24 23:15 UTC
heartbeat: 2026-12-24 23:22 UTC
by: 1s2vcMYA
outputs: docs/queue/APP-FEATURES-BY-ROUTE-FIX-REVIEW/findings.md; claude/app-features-by-route 3b191fbd2 (line doc); PR 838 not merged; FLOOR-FIX rows appended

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

Done: one blocker, not ready to merge. Blind review of PR 838's fix (`claude/app-features-by-route` `b24ed4d32`, `a1f558f34`); findings, scan and rows in `docs/queue/APP-FEATURES-BY-ROUTE-FIX-REVIEW/`.
Closed: the first review's B1, B2 (a, b, c), M1, m1 to m4; nothing outside the brief changed; `bcd.txt` recomputed from MDN 8.1.14, byte for byte; every cited file and line says what the page says.
B1 (new): the floor is Android WebView 120, not 119. `URL.canParse` (WebView 120, iOS 17, *source* MDN) runs each time the series list loads (`client/viewer/list.js:90`, `:106`) and on a dialling link (`dial-link.js:62`); on 119 the list would show an error and no series (*theory*, not run). Found by `scan.py`: every name the product's files call against every MDN `api`/`javascript` key past WebView 119 or iOS 26, each hit read by hand; nothing else past them but WebTransport and `AbortSignal.timeout`, as the page says. iOS unchanged.
B2's cell names the device's open answer; what a device check passes on is not said (m4).
Minors m1 to m6: n34's "then lost again" is not in its source (§13: a second loss not read); top-level `await` (partial on iOS to 26.6; the bug's condition not met by the code, *theory*); a loss before the first paint left out; §6 item 11 without a pass; Lockdown Mode stated as fact outside the page's body; `new Function` needs a content policy that allows it.
Appended: APP-FEATURES-BY-ROUTE-FLOOR-FIX (B1 and m1 to m6) and its review. Line doc `docs/lines/app.md` at `3b191fbd2`; within size on the merge onto `claude/app-options`.
Fixtures: reading only; `client/` at `2b7610d05`; MDN 8.1.14; Apple's Lockdown page fetched again; WebKit's preferences file not fetched again (outside this session's repository access). No gate run: no code changed.
For the owner: the fix put right what the first review found, but the same check was not finished: one more function the series list calls needs Android's web view 120, one version newer than the page now says. It changes no route, only that line. The rest holds: on Apple's engine the drawing freezes on the test Macs, and a real iPhone has not been checked.
