state: done
started: 2026-12-26 09:42 UTC
heartbeat: 2026-12-26 09:45 UTC
by: An3rzyVX
outputs: docs/queue/LINKS-PHONE-KIT-FIX-REVIEW/findings.md (757a37f9f); reviewed claude/links-phone-kit dcec09706, PR 971, not merged

## Resume

2026-12-26 09:43 UTC: 09:46 UTC: claimed; reviewing claude/links-phone-kit 696be90d0..dcec09706 against B1 (findings in docs/queue/LINKS-PHONE-KIT-FIX-REVIEW/findings.md when written). Next: page diff, table.py diff + mutants, dry-run table recompute.
2026-12-26 09:42 UTC: claimed. Next: the brief.

## Result

B1 closed, no blocker. Ready to merge: claude/links-phone-kit, dcec09706 (draft PR 971 into claude/ring-fewer-notices); nothing pushed to the branch, not merged.
Pre-registration: the S23 sitting corrected in place at 3625bb87d (server on bbr-bound for every arm, old bar and Q2 struck, dated), before the kit's run 51923069213 (created 08:40 UTC) and before any phone run; Q2's figures match asked-frame-steps.md §Results under the bound.
Dry run recomputed: table.py over the committed visits and the run's own series bundle prints table.md byte for byte (ws 1.008 and 0.995 x wt, asked frame 21.4 vs 21.7 ms off, 47.0 vs 48.7 on: on the bar); 21 of 21 visits record bbr-bound. Behaviour only: one android-36 x86_64 emulator, WebView 162, dbts_a1, one runner, no phone.
Mutants redone: eleven on table.py's rules (controller, miss, 15 minutes, heat, decode on, leader decode on, leader judged, both halves, the 1 ms, none-on-bar), each caught; five test files pass. Nothing outside the brief changed.
Gate: comment budget ok, check_links 5 unresolved as the parent, line docs within size; --quick stops at prerequisites (no WASM client); CI's gate did not run.
Minors m1 (android.sh defaults to bbr, and "not decided" does not name the controller), m2 (the controller recorded is the script's, not the server's word): docs/queue/LINKS-PHONE-KIT-FIX-REVIEW/findings.md.
In plain words: the fix makes the phone test compare the links themselves rather than a quirk of the server's default sending mode, and it now only names a replacement for the simple socket if that replacement passes the same bar. I reran its emulator table and broke each new rule on purpose; the tests caught every break. It is ready for the owner to merge; the phone sitting is still owed and must be run with the command as the page gives it, CONGESTION=bbr-bound included.
