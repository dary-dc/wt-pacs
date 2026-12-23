state: done
started: 2026-12-23 00:25 UTC
heartbeat: 2026-12-23 00:29 UTC
by: quCfQHSH
outputs: docs/queue/APP-FRAMEWORKS-REVIEW/findings.md at 4c763433d; reviewed claude/app-frameworks 1cf44dde3 (PR 671), not merged

## Plan

Decided: whether `docs/native/evidence/app-frameworks.md` (claude/app-frameworks, PR 671) holds as the brief asks, read blind.
1. Coverage against the brief: per framework (1) host, (2) interface, (3) web target, (4) parts; WebKit apart; one table; one trial.
2. Every verbatim quote re-fetched and matched at its source; each claim labelled source, theory, derived or measured, and the derived ones recomputed (the F16 12-bit limit).
3. An advocate per option (thin native/WKWebView, React Native, Compose Multiplatform, Flutter): each argued at its best from official sources; is any below its best, eliminated or slighted without a sourced hard constraint.
4. Hygiene: CLAUDE.md §Docs (one home, labels, no queue names in docs/), public repo (no private names), the table and trial follow from the page.
Ends: blockers appended as fix rows with their review in the queue file, or "ready to merge: branch, commit"; not merged here. Findings at docs/queue/APP-FRAMEWORKS-REVIEW/findings.md.

## Resume

2026-12-23 00:28 UTC: 00:55: 39 quotes re-fetched, all match (3 differ only by markup); advocates read; B1 (host parity unshown for RN/Flutter scheme), M1-M2, m1-m3, n1-n2 found; next: findings.md and the fix rows
2026-12-23 00:27 UTC: 00:35: plan pushed; page read (claude/app-frameworks 1cf44dde3); next: re-fetch A1-A24 into scratch, match quotes, then advocates
2026-12-23 00:25 UTC: claimed. Next: the brief.

## Result

Blind review of docs/native/evidence/app-frameworks.md, claude/app-frameworks at 1cf44dde3 (draft PR 671), not merged. Findings: docs/queue/APP-FRAMEWORKS-REVIEW/findings.md (work-ledger 4c763433d).
Checked: all 39 verbatim quotes of A1-A24 re-fetched 12-23 and matched (three only once markup is removed); the "not found" claims hold for the sources named; F16 exact to 2048 and rFloat32's 24 bits recomputed; brief items (1)-(4), WebKit apart, table and trial all present; no private or queue names in docs/.
B1 (blocker): "as a host the four are one route" is not shown. The iOS route needs the page on the app's own scheme (ios-shell.md i3; from https the relay is blocked, i4). react-native-webview names no scheme handler (not found); Flutter reaches it only through a community package (flutter_inappwebview resourceCustomSchemes, source); Compose holds the WKWebView and is a thin app. §6's "all four at once" follows only for those that reach the scheme.
M1: Expo DOM components ("run web code in a webview on native and as-is on web", source) missing from React Native's host and browser items. M2: react-native-webgpu, a JavaScript 12-bit paint path, unnamed. m1: Flutter texture's "+1 copy" is theory; its pixel buffers are 8-bit (source). m2: Kotlin/Native C interop (Beta) beside UniFFI. n1: viewer line count (1 453 product, 4 460 all; page says 3 000).
Advocates: no option below its best but React Native (M1, M2, over-credited by B1); nothing eliminated, none should be.
Actions: APP-FRAMEWORKS-FIX and APP-FRAMEWORKS-FIX-REVIEW appended to queue-measure-2026-12-22.md; the fix updates docs/lines/native.md on its branch (this review pushes no branch).
Fixtures and limits: read only, official and community pages fetched 2026-12-23; nothing built, run or measured.
In plain words: the survey's quotes are right and its conclusions mostly hold, but it says all four frameworks host our page equally well, and on iPhone that only holds if the framework lets the app serve the page itself; React Native's usual web view does not, so it needs extra native code there. React Native also has two helpers the survey missed, one that runs the same web code in the app and in a browser. A text fix is queued.
