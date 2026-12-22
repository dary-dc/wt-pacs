state: done
started: 2026-12-22 23:04 UTC
heartbeat: 2026-12-22 23:07 UTC
by: xMs8SZL5
outputs: claude/stall-from-oldest-ask, a34f6de0f, PR #668

## Resume

2026-12-22 23:05 UTC: dd36ea89c on claude/stall-from-oldest-ask: page and line doc corrected; next: gate --quick --no-browser, then done
2026-12-22 23:04 UTC: claimed. Next: the brief.

## Result

Done. `docs/transport/evidence/stall-at-a-reading-pace.md` on `claude/stall-from-oldest-ask` at `a34f6de0f` (PR #668): the Verdict's line, the Misses paragraph and the plain-words paragraph corrected in place ("Corrected 2026-12-22, twice"), citing #681's page by branch and commit.
Recomputed (measured, from the rows): `dark-rows.jsonl` has `done: false` in 3 of 7 `release` rows and 0 of 7 `built` rows, each ended at 600 s; `dark-first.txt` (no rows file) prints 2 `release` pages at 0/80 with no error and 1 `built` page with "Opening handshake failed.". In total 5 of 13 `release` pages were unfinished, not hung; `built` 0 of 13 unfinished, 1 of 13 failed to start (#681's fix).
The rows' "0/80, 0 resumes" for those pages is `run.mjs` (`lab/session-survival/run.mjs` lines 80–98 here) reading a missing result as empty: their real frame counts were not recorded. #681's rerun found 56 and 72 of 80 at 300 s.
Changed: the page, plus its entry in `docs/lines/transport.md` (the procedure's step 7; made shorter). Nothing else.
Fixtures: the rows of the original run (loopback, userspace relay, headless Chromium, one container); behaviour only.
Gate: this container cannot run it (no built WASM client, `client/transport/wasm/build.sh`), and CI's gate does not run for this branch. `scripts/check_links.py`: 3 unresolved, the same 3 as the base `cbf18c58d`. `docs/lines/transport.md` is 13 011 bytes, over the 12 288 limit before this change too (13 070).
For the owner: the page said the old viewer "hung" in 5 of 13 tries under blackouts. It did not hang. It was still loading slowly when the test stopped it, and the test tool printed that as "nothing delivered". The page now says so. That slowness is what the change fixes.
