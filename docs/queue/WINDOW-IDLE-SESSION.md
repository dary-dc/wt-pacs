state: done
started: 2026-12-24 07:36 UTC
heartbeat: 2026-12-24 07:57 UTC
by: uitGAH2w
outputs: claude/window-idle-session, 8ee5938d6, PR 815

## Resume

2026-12-24 07:56 UTC: Fix 6fa29e7f2 green (run 51539102795, gate native, nothing skipped); docs 223e038e8. Next: local gate product part --quick --no-browser, draft PR into claude/release-v0, done.
2026-12-24 07:47 UTC: Confirmed: run 51538063968 on f37ce6283 fails the new test (Ok(Err(connection lost: timed out)) while idle). 6fa29e7f2 pushed: the redial loop in redialling(). Next: its CI run green, then line doc, PR, done.
2026-12-24 07:40 UTC: f37ce6283 pushed: redialling() = today's window path (one session) + test view::tests::the_windows_downloader_answers_after_an_idle_timeout + workflow window-idle-session.yml (gate --parts native). Next: read its CI run (expect the new test to fail = confirmation), then the redial loop in redialling(), push, CI green; draft PR into claude/release-v0.
2026-12-24 07:36 UTC: claimed. Next: the brief.

## Result

Done. Confirmed, then fixed. The desktop window's downloader (`view` and `core` paint threads) used one session and ended the process on its error.
Measured (behaviour, a CI runner, loopback, server idle 300 ms, a 4-frame grey AV1 series): the new test
`view::tests::the_windows_downloader_answers_after_an_idle_timeout` fails on that path with `Ok(Err(connection lost: timed out))` (`f37ce6283`, run 51538063968).
Fix: `native_client::view::redialling` dials again once the want is not empty, and `window.rs` calls it. `download` now borrows its done channel.
`sessions` was not reused (option a): it would need three more parameters at four callers, and it retries a failed dial where the window ends.
On the fix (`6fa29e7f2`, run 51539102795) the test passes and the gate's native part is green with nothing skipped, the window under Xvfb included. The one-session mutant is the first commit, which fails.
Not run here: the gate's product part (no wasm-pack in this container). Comment budget, line-doc sizes, links (3 unresolved, the same on release-v0's tip) and gate-parts were run.
Docs: idle-session-redial.md §The desktop window, design.md's rule, lines/native.md.
Outputs: `claude/window-idle-session` 8ee5938d6, draft PR 815 into `claude/release-v0` (built on PR 814). Next: WINDOW-IDLE-SESSION-REVIEW.
For the owner: the desktop viewer used to close itself if the reader paused for about 30 seconds, because the server drops quiet connections. Now it reconnects when the reader next asks for an image. Nothing is sent while idle.
