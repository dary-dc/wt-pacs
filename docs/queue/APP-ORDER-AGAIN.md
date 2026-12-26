state: done
started: 2026-12-25 23:52 UTC
heartbeat: 2026-12-26 00:05 UTC
by: DPxuiAUi
outputs: claude/app-order-again fecec160c, PR 944

## Plan

Decided by the brief: one page, `docs/app/README.md` rewritten in place, form A (our page kept whole over a native transport) first, then the ways with no link, then B and C; no verdict on building.
1. `claude/app-order-again` from `claude/app-docs-gather` (aa62b4f8d); merge `--no-ff` the needs' branches at their latest tips (arm-decode-simd-review, plan-parity-rust-review, valdi-our-view, iphone-by-the-minute, swift-screens-trial, channels-desktop, rust-only-how-far, features-native-routes, under-page-whole, native-gain-android, link-share-or-pass, page-kept-whole, ring-fewer-notices); a conflict is resolved by keeping both texts, then the page is rewritten.
2. Read each 12-25 row's result (status files, evidence pages on their branches); the rows not done, or done with a review owed, are named, not taken in.
3. Rewrite `README.md`: A first (the link question by its total), the no-link ways, B, C; Android, iPhone, computers apart; what closes, what each owed measurement decides, at most five owner choices; the plain-prose explanation last (≤30 lines).
4. Correct in place `decision.md` (the PR 873 re-dial weighed again), `routes-without-a-link.md` §6, `routes-by-channel.md` §3, and any other sentence these results made wrong.
5. Check: `scripts/gate.sh --quick --no-browser` on the branch, the line-doc size step on a scratch merge, every link resolves; draft PR into `claude/app-docs-gather`.

## Resume

2026-12-26 00:00 UTC: 2026-12-26 00:00 UTC: README.md rewritten (bd03b5c23). Next: decision.md (PR 873 weighed again; borrowed iPhone), routes-without-a-link §6, routes-by-channel §3, features-native-routes stale lines, lines/app.md; gate --quick --no-browser; draft PR into claude/app-docs-gather.
2026-12-25 23:56 UTC: 2026-12-25 23:56 UTC: branch pushed (5e5f819ac + design.md dedupe, local); reading the 12-25 evidence (three readers) and decision.md. Next: rewrite docs/app/README.md, then decision.md, routes-without-a-link §6, routes-by-channel §3.
2026-12-25 23:54 UTC: 2026-12-25 23:54 UTC: claude/app-order-again 5e5f819ac = app-docs-gather + 11 needs' branches merged (docs conflicts unioned); under-page-whole and ring-fewer-notices not merged (lab code conflicts), cited by branch. Next: read docs/app and the 12-25 results, rewrite README.md.
2026-12-25 23:52 UTC: claimed. Next: the brief.

## Result

Done: draft PR 944 into `claude/app-docs-gather`, `claude/app-order-again` `fecec160c`; nothing merged, nothing run (a docs row).
`docs/app/README.md` is rewritten for the owner. It opens with the 12-25 rules: our own transport is the point of an app, and the page that dials for itself is the baseline. Then come A (the page kept whole over our transport, its link by its total), C and B, Android, the iPhone and computers apart, what closes, the measurement for each open choice (S23 evening A, B3, the iPhone cell, a third interleaved port run), five owner choices and plain words (25 lines).
The link on Android: the loopback socket is 0.96–1.02 × the page's own WebTransport over a session. The port is on the bar, not settled. Shared memory is over the bar, though it saves copies. Measured on one emulator, ratios only.
iPhone: no way tried skips the page's main thread (simulators).
Android, weighed again after PR 873: the page's added wait at a Wi-Fi loss fell from 1121–1134 ms to 208–290 ms. Our transport gains 0.05–0.12 s over it, except when a session is kept dead, which PR 921 (review owed) addresses. Emulator, behaviour only.
Corrected in place: `decision.md` (the Android gain, the order, the borrowed iPhone), `routes-without-a-link.md` §6, `routes-by-channel.md` §3, `features-native-routes.md`, `iphone-by-the-minute.md`, and `page-kept-whole.md`'s carrier path. The line docs `app.md` and `native.md` are back under 12 288 bytes after the merges.
Merged in: 11 needs' branches. Not merged, because their lab code conflicts: `claude/under-page-whole` and `claude/ring-fewer-notices`, linked on their branches.
Not taken in (named on the page): the in-flight rows, and the reviews and fixes still owed.
Gate: `--quick --no-browser` stops at prerequisites here (no WASM build), so CI has not run. The size step and the comment budget pass. `check_links.py` leaves 2 failures from the base and 2 owned by the proxy page's queued gate fix; the personal-path failure is that fix's too.
Owner: the five choices in README §The owner's choices: whether to build at all; how an iPhone is reached; an alpha API; the dial at Wi-Fi's return; Arm's SIMD port for C.
