state: done
started: 2026-12-27 04:33 UTC
heartbeat: 2026-12-27 04:52 UTC
by: XpAQLX79
outputs: ledger 10fe9fc9f4 findings; PR 1052 reviewed at 6be30b17cd

## Resume

2026-12-27 04:52 UTC: findings pushed at ledger 10fe9fc9f4: no blocker, m1-m4; next: done
2026-12-27 04:40 UTC: rows recomputed (parent 0/5 frame1, 6 refused each; fix 5/5, 9 refused in 10 s, <=254 B back, afterCloseMs 1155-2941); scratch merge onto release-next 1936392227 clean, comment budget ok, line docs in size; gate stops at prerequisites (no wasm pkg); next: node steps on merged tree, findings, result
2026-12-27 04:39 UTC: test rerun at 6be30b17cd: passes; fails 6 on parent downloader; mutants first-dial-bounded 4 fail, no-unopened 2 fail, all-unbounded hangs (timeout only), elapsed-subtraction survives; next: recompute refused cell rows
2026-12-27 04:33 UTC: claimed; reading PR 1052 (claude/full-server-first-dial-waits 6be30b17cd); next: rerun downloader tests + mutants in /tmp/rv, recompute refused cell rows
2026-12-27 04:33 UTC: claimed. Next: the brief.

## Result

Done: blind review of PR 1052 (`claude/full-server-first-dial-waits` `6be30b17cd` into `claude/release-next`); no blocker; merged nothing. Findings: `docs/queue/FULL-SERVER-FIRST-DIAL-WAITS-REVIEW/findings.md`.
Test rerun (*measured*, node, this container): `downloader.test.mjs` passes at the tip and fails 6 checks with the parent's downloader; mutants: first dial bounded by `tries` 4 fail, no `unopened` 2 fail, a refused series dialled for ever caught only by the run hanging (m2), the wait not less the dial's time survives (m3).
Rows recomputed (`rows/cellular.jsonl`, 10 rows, protocol `1e94f86fb5` pushed 7 s before the first): parent frame 1 after the place freed 0 of 5, page error 5 of 5, 6 refused dials each; fix 5 of 5, 64 of 64 exact, no page error, 9 refused in the 10 s wait, 166–254 B back each, `afterCloseMs` 1 155–2 941 ms. Refusals while a reader waits: 54 a minute for one reader (*derived*); one reader, one container, headless Chromium, loopback relay; many readers not measured.
Scope: only the first dial, its `unopened` plumbing to the status line, its tests, `lab/page-open/stale-port.mjs` and doc rows changed; plan (1), no flag.
Merged tree (scratch `1936392227`, not pushed): clean; comment budget, line-doc sizes ok; gate stops at prerequisites (no WASM build), as on the parent; 45 of 48 node steps pass, `crafted.mjs` fails the parent's same 5, one absent on both, `perf_counts.mjs` unfinished. CI does not run on PRs into `claude/release-next`.
Minors (for the gathering row): m1 the status line says "server full…" beside the first picture until the next progress event (≤ 100 ms; seen in 5 of 5 rows); m2, m3 test gaps; m4 (*theory*) a page whose server is gone, or a hidden phone page, dials every second without end.
Line doc not touched: a review has no output branch of its own.
ready to merge: claude/full-server-first-dial-waits, 6be30b17cd
For the owner: the fix does what it says. A reader turned away by a full server now gets the picture a second or three after a place frees, without reloading, at about one tiny refused exchange a second while waiting. The one thing for you to weigh (m4): the page never stops trying, even hidden on a phone.
