state: done
started: 2026-12-27 02:23 UTC
heartbeat: 2026-12-27 03:10 UTC
by: dxeTZSmP
outputs: claude/full-server-first-dial-waits 6be30b17cd, PR 1052

## Resume

2026-12-27 03:07 UTC: PR 1052; contract clauses updated (dispatch 287/287, downloader 46/46 over ts; mutant fails 2); stale-port check updated; gate's prerequisites need wasm-pack (absent): steps run by hand; next: scratch-merge line-doc size, line doc, CI read, result
2026-12-27 02:57 UTC: draft PR 1052 open; rows + evidence pushed; gate blocked at prerequisites (no wasm-pack in container); running the gate's client steps by hand; next: line doc, result
2026-12-27 02:52 UTC: rounds 0-2 rows on ledger (fix shows frame 1 every time, parent never); docs ARCHITECTURE + defaults pushed; run continues into /tmp/fs/rows/cellular.jsonl; next: admission.md §2026-12-27, gate, draft PR
2026-12-27 02:45 UTC: fix 7b03813c93 pushed (tests pass, 3 mutants fail); protocol at ledger 1e94f86fb5; running refused cell parent vs fix 5 rounds cellular into /tmp/fs/rows; next: docs rows, gate, draft PR
2026-12-27 02:27 UTC: fix + test pushed at f35e9ca752 on claude/full-server-first-dial-waits; next: unit tests + mutants, docs rows (defaults.md redialMs/tries, ARCHITECTURE first dial), lab refused cell parent vs fix 5 rounds cellular
2026-12-27 02:23 UTC: claimed. Next: the brief.

## Result

Done: draft PR 1052 (`claude/full-server-first-dial-waits` 6be30b17cd into `claude/release-next`), plan (1), not merged.
Change (client only): a first dial the server did not answer is dialled `redialMs` apart until it opens, the rule a drop already follows; each failure reaches the page as `unopened` and the status line reads "server full or out of reach, dialling again: …" until a frame arrives. A series refused behind `ready` (`session closed…`) keeps `tries`. Removed: the `tries` bound on an unanswered first dial, the start's failure, the page error, the reload. (2) was not needed: a refusal cannot be told from a server that is not there, but a re-dial after a drop already treats both alike and dials on.
Tests: new `aRefusedFirstDialWaitsForASeat`; `bothDownRemembersNothing` and two contract clauses rewritten to the new rule; mutants fail (4, 2, 2 checks; the third the run's timeout).
Measured (*behaviour*, protocol pushed first at ledger `1e94f86fb5`; `--cells refused`, cellular, 5 rounds, interleaved): frame 1 after the place freed parent 0 of 5, fix 5 of 5 (`afterCloseMs` 1 155–2 941 ms, 64 of 64 exact); page errors 5 vs 0; the parent's second reader dialled 6 times (A1's 7 counted the first tab's), the fix's 9 refused in the 10 s wait, each ≤ 254 B back: about 54 refusals a minute per waiting reader (*derived*). One container, headless Chromium, loopback relay; many waiting readers not measured.
Docs: `transport/evidence/admission.md` §2026-12-27; `defaults.md` `redialMs, tries` (6, findings m5); ARCHITECTURE, client/README, two evidence pointers corrected in place.
Gate: stops at prerequisites here (no `wasm-pack`); its other steps run by hand, `docs/queue/FULL-SERVER-FIRST-DIAL-WAITS/checks.md`. CI did not run.
For the owner: when the server was full, a second reader's page gave up after six tries and stayed blank until reloaded. Now it keeps trying once a second, says the server is full or out of reach, and shows the picture a second or three after a place frees, at the cost of one tiny refused exchange a second per waiting reader.
