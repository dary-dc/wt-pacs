state: done
started: 2026-12-27 22:10 UTC
heartbeat: 2026-12-27 22:53 UTC
by: xfuvCeCs
outputs: claude/route-a-app-shared-memory-fix-review, 4bef0216c, no PR; ready to merge claude/route-a-app-shared-memory a11f87362

## Resume

2026-12-27 22:33 UTC: 2026-12-27 22:33 UTC: run 52179395187 at round 1 without the check; then round 2 (4 x 2 visits). Next as before.
2026-12-27 22:24 UTC: 2026-12-27 22:24 UTC: merge onto claude/app-docs-gather clean (scratch), line docs and comment budget within; gate --quick stops at prerequisites (no WASM pkg), as the fix found. Still waiting on run 52179395187.
2026-12-27 22:14 UTC: 2026-12-27 22:14 UTC: read so far: Carrier's check right (callback kept after close, so the probe reaches it); m1 rechecked by mutation (carried.py); M1's 3-6-12 s re-dial spacing and 1.756 recomputed from the hold row; verdict line 199 says a session's port 'noted' (silent drop: minor). Waiting on run 52179395187; then rows to docs/app/evidence/app-links-in-the-whole-app/fix-review-52179395187/ on claude/route-a-app-shared-memory-fix-review, findings, done
2026-12-27 22:13 UTC: 2026-12-27 22:13 UTC: registration pushed (ledger 71180f9fd); run 52179395187 on claude/route-a-app-shared-memory-fix-review b6c16bba0 in progress. Meanwhile: M1's cause in client/transport/downloader.js watch, the corrected sentences against run-52176005281 rows. Then: download artifact (gh api .../runs/52179395187/artifacts), commit rows to docs/app/evidence/app-links-in-the-whole-app/fix-review-52179395187/ on the review branch, findings.md, verdict
2026-12-27 22:10 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: claude/route-a-app-shared-memory, a11f87362 (PR 1076, not merged).
Rerun 52179395187 (API 36 emulator, WebView 162, `dbts_a1`; behaviour only): probe-session without Carrier's text check, the app died 6 of 6 (`IllegalStateException: Wrong data accessor type detected` at `Carrier.onMessage`); with it, alive 6 of 6. 2 of those 6 carried a fill (56 of 56 exact). The other 4 carried nothing because of a mistake in this review's own test setup (the server certificate is fixed into the APK when it is built), not because of the fix.
Rubbish: 12 `port:` notes in each arm, read from the rows of both runs; the app alive.
B3's corrected sentences match the rows. M1's cause matches the held visit's rows: 4 handshakes, three bursts each about one 15 MiB window, 1.756 recomputed; PAGE-REDIALS-ON-A-FULL-MEMORY is the action.
m1 (carried.py's journal check) checked again by mutation. Merges cleanly onto claude/app-docs-gather; line docs and comment budget pass there. gate --quick stops at prerequisites here (no WASM package installed), and CI's gate does not run on this base.
Minors: the verdict's "noted" for a session's port (the drop there is silent, and only one buffer was tried); links.sh's certificate fixed into the APK at build (a trap when an APK is reused).
Rows: claude/route-a-app-shared-memory-fix-review 4bef0216c; docs/queue/ROUTE-A-APP-SHARED-MEMORY-FIX-REVIEW/findings.md.
In plain words: the fix works. One piece of binary data from the page killed the app every time without it, and never with it.
