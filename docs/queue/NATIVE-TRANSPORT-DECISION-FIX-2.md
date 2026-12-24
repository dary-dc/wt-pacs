state: done
started: 2026-12-24 22:00 UTC
heartbeat: 2026-12-24 22:02 UTC
by: rtMp6yqN
outputs: claude/native-transport-decision, 1210eabca, PR 823

## Resume

2026-12-24 22:00 UTC: claimed. Next: the brief.

## Result

NATIVE-TRANSPORT-DECISION-FIX-REVIEW's B1 corrected in place in `docs/app/decision.md` on `claude/native-transport-decision` 1210eabca (PR 823); docs only, nothing built or run.
* §1 gains "Android's gain past noticing": with the page's dial on `change` fast, `S` ≤ about 0.2 s (its condition, network-change §8, quoted: m1) plus `T + 2.1R` 0.20–0.57 s (*WA* §5.0, one phone's `R` 49–111 ms), under about 0.8 s (*derived*); the choice of network unpriced; slow, add the dial's delay over `D_os`; iOS's gain is the browser's wait less a ready native connection's `D_os + R + X(F)`.
* Each outcome of timing the dial tied to building: slow, Android built for its own gain; fast, built as where the shared Rust part is built and tried with a phone in hand, the gain being the iPhone's (*our reading*). In the plain words, the recommendation, §1's Android-first, the table's row 1 and its cheapest thing, owed item 4.
* Corrected: "by seconds" (Android only if the dial is slow), "that dial's delay at most" (now noticing's gain only), "the whole wait" on iOS (less the app's own reconnect). m2: "much was run on it" now names what was measured on the phone. m3 (not this file) and n1 left to the gathering row.
* Checked: `claude/app-options` is an ancestor, so the merged tree is the branch's: line docs within 12 288 bytes (`docs/lines/app.md` 3 427), check_links 3 unresolved, the base's own. Gate not run (docs only).
Fixtures: none run; numbers are the cited pages' (one S23, two evenings).
For the owner: the page now says plainly that if our page already reacts fast to Android's network-change signal, an Android app gains under a second over the browser, and that starting on Android is then about having a phone to build and try the shared network part on, the real gain being the iPhone's; if the page reacts slowly, Android is worth building for itself. Timing that reaction on the phone, no build needed, decides which.
