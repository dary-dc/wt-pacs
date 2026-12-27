state: done
started: 2026-12-27 16:57 UTC
heartbeat: 2026-12-27 16:59 UTC
by: xDj5UsMo
outputs: claude/links-leanest-first, c523860f46, PR 1067

## Resume

2026-12-27 16:59 UTC: c523860f46 pushed to claude/links-leanest-first (PR 1067): B1, B2, m1 corrected in place; next: scratch merge onto claude/app-docs-gather, line-doc size and links check, then done
2026-12-27 16:57 UTC: claimed. Next: the brief.

## Result

Done, text only, nothing run: `claude/links-leanest-first` c523860f46, pushed to draft PR 1067 (into `claude/app-docs-gather`).
`docs/app/evidence/page-kept-whole.md`, each correction in place with the old words quoted:
* B1: §In plain words' *app away and back* paragraph now says the iPhone's reopened socket and its ~30 lines are the fallback's return; the recommended form has no socket of ours to reopen, only the network's re-dial (§1's "iOS at a return" row), no new line count. "Nothing here ran on a real phone" now says the S23 ran the links 12-26 (§1) and the return ran only on the emulator, on no phone.
* B2: §1's bullet *Where the loopback is lower*, §1's Recommendation and the plain words give `ws` against `journal` from §1's table (*measured*, one S23, loopback, two rounds): peak PSS 254.5 against 266.25 MiB decode off, 329.45 against 369.95 on; renderer main 0.569 against 0.648 s a GiB decode off; UI thread as before.
* m1: the plain words' ×`wt` ratios now say `wt` stalled in three of four counted visits, so they carry its stalls.
§2 to §7 and §8 unchanged. `docs/lines/app.md` 12 286 bytes. Scratch merge onto `90916d34fe`: no conflict, every line doc within 12 288 bytes, `check_links.py` 3 unresolved (the base's 3), comment budget ok; full gate not run (documents only); CI did not run.
In plain words: the page now says the same thing everywhere. The socket inside the phone is only the backup, so the iPhone's extra work at each return belongs to the backup, not to the recommended design. Where the socket does better (memory, and two threads), the page now gives every case from the phone's table. The recommendation itself does not change. Next: LINKS-LEANEST-FIRST-FIX-2-REVIEW.
