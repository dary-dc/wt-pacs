state: done
started: 2026-12-26 07:13 UTC
heartbeat: 2026-12-26 08:30 UTC
by: dBesaj5s
outputs: claude/page-whole-android, 80a7ca331, PR 966

## Resume

2026-12-26 08:21 UTC: counted [return] run 51915619804 at 2f5a990f4 in progress since ~08:20. Next: wait, download artifact page-whole-android, commit out/return-*/rows.jsonl under lab/page-whole/rows/return-51915619804/, results into §The return's fix, line doc, PR 966 body.
2026-12-26 07:52 UTC: counted [return] run 51915619804 at 2f5a990f4 pending behind the other session's iOS run 51915220881 (concurrency group). Gate cannot run here (no WASM build); cargo test -p loopback-relay green, comment budget ok. Next: wait for 51915619804, download artifact page-whole-android, commit out/return-*/rows.jsonl under lab/page-whole/rows/return-51915619804/, results into §The return's fix, line doc, PR 966 body.
2026-12-26 07:29 UTC: 07:50 pre-registered at 42014eb85 (page-whole-android.md §The return's fix); host check lost-ends-the-session passes with the fix (closed 45.0 s, no ask), fails on its mutant, rows at 2f5a990f4; counted [return] run on 2f5a990f4 started. Next: wait (gh api repos/dary-dc/wt-pacs/actions/runs/<id>), download artifact page-whole-android, commit out/return-*/rows.jsonl under lab/page-whole/rows/return-<id>/, results into §The return's fix, line doc, draft PR.
2026-12-26 07:17 UTC: 07:25 fix at 02d9cb4c3 on claude/page-whole-android (over_quic selects connection.closed(); workflow [return] mode, parent = the rule taken out by sed); its full run 51914393919 cancelled (not counted). Another session shares the branch ([ios] job, d77f849d8). Next: pre-register the return check in page-whole-android.md, push, then a [return] commit for the counted run.
2026-12-26 07:13 UTC: claimed. Next: the brief.

## Result

Done: `claude/page-whole-android` 80a7ca331 (fix 02d9cb4c3, pre-registered 42014eb85, counted 2f5a990f4), commits on draft PR 966; `docs/app/evidence/page-whole-android.md` §The return's fix.
Fix (option 1, the simplest): `over_quic` waits on `connection.closed()` beside the page's messages, so a lost QUIC connection ends the page's session at once (8 lines, nothing added to the page).
Host check (this container): `lost-ends-the-session`, a fill, UDP dropped, the page's socket closed unasked at 45.0 s; its mutant (the arm taken out by sed) fails it alone; 10 of 10 on the runner too.
Measured (run 51915619804, one API 36 emulator, WebView 133, one ubuntu-24.04 runner; `return` visit, parent and fix interleaved, 3 rounds; behaviour only, no phone time): F1 holds: the loss came 45.1 s after the last ask while the app sat at home (the process ran, its pings unanswered), and the return's ask went on a new session, no failed ask, 3 of 3.
F2 refuted: fix 1555/1469/1534 ms against parent 1470/1512/2022 (medians 1534, 1512): the reader's wait is the new connection (0.24 s to QUIC, 0.87 s to its first frame), not the failed ask.
Action (same day): PAGE-WHOLE-RETURN-READY and its review appended: a connection ready before the ask (the page re-dialling at `visible` first), after reading why the backgrounded app's pings went unanswered.
Limits: one emulator; why its network stopped answering a backgrounded app not read; gate not run here (no WASM build, nothing installed), cargo test -p loopback-relay and comment budget green; CI's gate did not run; triggered full runs 51914393919, 51915002343, 51921986566 cancelled (not counted).
Plain words: the app now notices at once that its connection to the server died while it sat in the background, so it never sends a request into a dead line. But coming back still takes about 1.5 s for the first picture, the same as before, because that time is spent making the new connection. Making it fast needs the connection ready before you look, which is the next queued fix.
