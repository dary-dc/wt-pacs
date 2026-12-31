state: done
started: 2026-12-31 20:11 UTC
heartbeat: 2026-12-31 20:27 UTC
by: ojPwFnaR
outputs: docs/queue/ORDERED-LIST-ONLY-BUILD-REVIEW/findings.md on claude/work-ledger; reviewed claude/ordered-list-only 443468ed25, PR 1110

## Plan
Decided: a blind code review of `claude/ordered-list-only` (PR 1110) against ORDERED-LIST-ONLY-BUILD's brief and plan, by §Reviews of `queue-measure-2026-12-22.md` (claims rerun, mutants redone, nothing outside the brief, simpler form looked for).
1. Diff the branch against `claude/ordered-list` and the build's page; list every brief item (gone: request_frame/stream_frames/end_stream, channel of eight, asks.rs, fill, page's asks; kept: one newest-list place, §4 loop, forget = LIST-NEVER-TWICE §5 A, W 4 MiB; exact press an entry; WebSocket speaks the list).
2. Rerun the server tests and the page tests the build names; redo a sample of its mutants (newest_list.rs, forget rules) and try mutants of my own.
3. Read the new loop against LIST-DESIGN/page.md §4 and LIST-NEVER-TWICE §5 A for a fault the tests miss.
4. Gate on the branch (what this container runs; say what it cannot); read CI on PR 1110.
5. Ends "ready for a trial: branch, commit", or fix rows plus their reviews appended to the queue file (the file's rule on needs).
## Resume

2026-12-31 20:24 UTC: B1 confirmed by a server test (opening ask of the exact entry dropped); page tests and contract rerun green; mutants redone, one survivor (opening onError not marking had); next: gate --quick, CI on PR 1110, findings + fix rows
2026-12-31 20:15 UTC: B1 found: an opening ask naming the exact entry is dropped (parse_opening_ask takes the view's count); server tests 204 green; next: page tests, mutants, findings
2026-12-31 20:11 UTC: claimed. Next: the brief.

## Result

Reviewed blind `claude/ordered-list-only` at `443468ed25` (PR 1110): fix rows. Findings: `docs/queue/ORDERED-LIST-ONLY-BUILD-REVIEW/findings.md`.
The design holds as built (read): the server's loop and place are LIST-DESIGN §4 and LIST-NEVER-TWICE §5 A, and the page's `hadHere` is §5 A's `let_go`.
B1 (checked by a server test, `b1-test.patch`): an opening ask that names the exact entry is dropped, because `parse_opening_ask` checks only the view's frames. The page records the list as sent anyway, so the press waits for re-dials until the reader moves.
B2 (checked, CI run 53030605020): the WASM client is a product client and no longer compiles, so CI's product gate, the image and the browser contract cannot run. The build's page said only native and lab fail.
m1–m4: one mutant survives (the opening's onError); a frame that fails while not in the newest list is never marked had; `forget` is taken out of `hadHere` before the unchanged-list return; the build's page needs correcting.
Rerun here: 204 server tests and the node page, telemetry and contract tests (121/121) pass. Mutants redone: all caught but m1. Gate --quick stops at the WASM prerequisite, so the browser steps were not run. Nothing timed.
Appended ORDERED-LIST-ONLY-BUILD-FIX and its review. No line doc was edited: this review owns no branch, and the fix row updates `docs/lines/transport.md`.
For the owner: the lists-only design works and is smaller, but two things must be fixed before a trial. The lossless frame can be lost when it is asked for at the moment of a reconnect. And the branch's second browser client (WASM) no longer builds, so the product checks and the image cannot run. Both are small, and the fix row does them.
