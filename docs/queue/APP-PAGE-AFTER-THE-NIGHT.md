state: done
started: 2026-12-26 09:46 UTC
heartbeat: 2026-12-26 09:54 UTC
by: J3evbXik
outputs: claude/app-order-again 7716ec4d5 (aea8c6e05), PR 944

## Plan

Decided by the brief: one page, `docs/app/README.md` on `claude/app-order-again`, commits on PR 944; no verdict on building.
1. Branch from `origin/claude/app-order-again` (fecec160c). Close APP-ORDER-AGAIN-REVIEW m1–m7 and PAGE-KEPT-WHOLE-FIX-REVIEW n1–n4 where they sit (n1–n4 are on `page-kept-whole.md`, which this branch holds after its merge).
2. Read the Results of the rows reviewed done since fecec160c (the seven needs, and the app-route rows: PAGE-WHOLE-IN-BACKGROUND, PAGE-WHOLE-IPHONE-TRIAL, PAGE-WHOLE-RETURN-*, IPHONE-MEMORY-DOORS, RECONNECT-MOVE-BY-CASE, ASKED-FRAME-STEPS, RAW-QUIC-NAMES-SERIES, QUIET-WIFI-*, LINK-IPHONE-LEAN-FIX, WORKER-PORT-WAIT-IOS, VIEWER-SCROLL-FRAMES-IOS, ...); put each in with its label and fixture, linked to its branch at its commit (no merge: simplest, those branches' lab code conflicts).
3. Correct in place the README sentences they contradict.
4. Add the one table: what our transport brings over the page dialling for itself and what it costs, a line per thing, Android and iPhone apart, each cell a number with its label or `not known`.
5. The iPhone where A is refuted: B and C both named with their work, choice left open (the review's owner question).
Checked by: check_links.py, comment budget, line-doc size on a scratch merge onto `claude/app-docs-gather`; gate as far as the container runs it, CI said not run.

## Resume

2026-12-26 09:53 UTC: Pushed claude/app-order-again aea8c6e05 (page-kept-whole n1-n4) and 7716ec4d5 (README with the table, m1-m7, line doc). Next: scratch merge onto claude/app-docs-gather, line-doc size step, gate as far as it runs, then ledger done.
2026-12-26 09:48 UTC: Plan pushed; branch claude/app-order-again at fecec160c checked out; results of the night's rows read. Next: rewrite docs/app/README.md (m1-m7, the night's results by branch links, the table), n1-n4 on page-kept-whole.md, push to claude/app-order-again (PR 944).
2026-12-26 09:46 UTC: claimed. Next: the brief.

## Result

Done: commits on PR 944, `claude/app-order-again` `aea8c6e05` and `7716ec4d5` (into `claude/app-docs-gather`); a docs row, nothing run or merged.
`docs/app/README.md` now holds the night's reviewed results, each linked on its own branch at its label and fixture. It also holds one new table of what our transport brings over the page dialling for itself and what it costs. The table has a line each for five kinds of network change, a session kept dead, a lossy link, a fast sender, a lone frame, processor, memory, UDP dropped, away and back, app size, code and stores, with Android and iPhone apart. Each cell carries its number and label, or `not known`. There is no verdict.
Android, measured on one emulator: ours gains 0.08–0.09 s at a Wi-Fi loss (not decided) and 0.14–0.19 s when both networks drop. It ties at Wi-Fi's return, at a port change, on processor (0.96–1.02×) and on a lone frame under the server's loss bound (21.4 against 21.7 ms). Its relay falls back to the server's WebSocket in 1 s. It costs about 50 MiB more peak memory (286 against 234 MiB), and its Rust client needs the server's loss bound. Code: Rust 368, JNI 54, Kotlin 142, page 0.
iPhone: mostly `not known`. The simulators show one door that skips the main thread, a WebRTC data channel, but the app's own peer for it is not built.
Corrected in place: APP-ORDER-AGAIN-REVIEW m1–m7 and PAGE-KEPT-WHOLE-FIX-REVIEW n1–n4. Two README claims were also wrong: the native part's control arms still having blockers (both are now fixed), and "every iPhone link waits for the main thread" (the data channel does not).
Where the iPhone cell refutes A, B and C are both named with their work, and the choice is left open (owner's choice 6).
Checks: check_links shows 4 unresolved, none in the changed files. The personal-path failure was already there (the proxy page's raw log). The line docs stay within 12 288 bytes on a scratch merge onto `claude/app-docs-gather`. `gate.sh --quick --no-browser` stops at its prerequisites (no WASM build here). CI did not run.
In plain words: the page now shows line by line what our own connection would buy you over the page connecting by itself, and what it costs. On Android the gain is small but real: a tenth to a fifth of a second at some network drops, a faster fallback when UDP is blocked, and not losing pictures when Wi-Fi goes silent. The cost is about 560 lines of native code and roughly 50 MB more memory. On the iPhone almost nothing is known yet.
Owner: choice 6, whether B (keep our page's buttons over native drawing) or C (every screen native) comes first if the iPhone test fails our page.
