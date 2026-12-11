state: done
started: 2026-12-11 13:15 UTC
heartbeat: 2026-12-11 13:19 UTC
by: SK6qiLhy
outputs: claude/link-ceiling 9e22a8ea2 (lab/link-ceiling: floor.py, floor_test.py, cells.tsv, cells-1211.tsv, grid-1211.tsv), 96de83897 (docs/transport/link-ceiling.md, docs/lines/transport.md); draft PR 519 into claude/release-v0 (existing, not merged)

## Resume

2026-12-11 13:19 UTC: done. Nothing to resume.

2026-12-11 13:17 UTC (corrected: written as 13:40, a time not from the clock; its commit is 13:17): claude/link-ceiling 9e22a8ea2: floor.py per-column sender (INITIAL_WINDOW cubic-restart 12 000, bbr 240 000, tcp 14 480; SENDER per column), cells.tsv a `way` column, C2r W new (M1), READ-AHEAD-O1 read-ahead and window CLEAN/LTE X (M2), H3-HOST-RUN cells "(run 1)" (m4), burst1-40 and policer-10 in the grid (m3), TCP restart from 14 480 (m2), tests: window per column, TCP restart, repair round (m5); 5 mutants killed. Next: the page docs/transport/link-ceiling.md §1, §2, §3, plain words; n1, m1; docs/lines/transport.md.

2026-12-11 13:15 UTC: claimed (due.py listed it; needs —). Next: read docs/queue/LINK-CEILING-REVIEW.md §Findings and the page on claude/link-ceiling; fix B1 first, then M1, M2, m1-m5, n1 by name. (corrected: written as 13:17; its commit is 13:15)

## Result
1. **B1 closed**: `floor.py` takes each column's sender (`SENDER`: before `cubic-restart` 12 000 B, after `bbr` 240 000 B, TCP 14 480 B;
   window per the release's own test `the_initial_window_is_each_controller_s_unless_the_flag_sets_it`); the grid has a new-window and a
   cold column per controller. X after the fill is ×1.2-1.7 of the release's floor (DEEP103 417 against 249, ×1.7; no measured cell under
   its floor but run 2's nginx C0, said so). §1, §2's sample, §3's table, list and plain words, and `docs/lines/transport.md` corrected
   in place, dated, old text quoted. Items 3-6 now headed as the earlier release's; item 3's new-window term under `bbr` is 0 (**theory**).
2. **Taken by name**: M1 (C2r W new window: 5 880 ms, ×1.15; item 6 ~0.9 s), M2 (READ-AHEAD-O1 read-ahead X ×4.8/3.3/2.9/2.2, window X CLEAN
   and LTE ×1.9/1.6; opportunity 1 is now 1.3-1.7 s, ×2.3-2.8, up to ×4.8 under read-ahead), m1 (dial: two round trips at least, draft-14
   §3.1 quoted, fetched and checked verbatim), m2 (TCP restart from 14 480 B), m3 (`burst1-40`, `policer-10` added to the grid by the one
   parameter the model takes, said so), m4 (run 1 named; run 2's nginx C0 1 087 under 1 140 said), m5 (a test), n1 (RFC 9001 §2.1).
3. **Derived numbers** equal `refloor-out.tsv` for every link and new-window floor except where `floor.py` adds its repair term (LOSS X 931
   against 908; LTE 389 against 382), as the review found for the Cubic ones.
4. **Tests**: `floor_test.py` 10 pass; 5 mutants killed (BBR's window set to 12 000, Cubic's to 240 000, the after column on Cubic, TCP's
   window to 12 000, the repair round dropped). Comment budget ok. `scripts/gate.sh --quick --no-browser` stops at its prerequisites
   (no WASM build here), as LINK-CEILING's did; nothing in the server or client changed.
5. **Fixtures and limits**: `dbts_b1` (view 23 208 339 B, exact frame 2 148 203 B), `dbts_b_max`, `usb_cine` frame 37 (77 593 B); relay
   rows one 4-vCPU container, software decode; host-path rows GitHub-hosted runners, ~53 Mbit/s and 114-161 ms; no phone. Nothing run:
   the BBR window is from the release's test and quinn's source, its paced start modelled at the link's rate; nginx's window not read.

**For the owner, in plain words**: the page assumed every new connection starts by sending 12 kB, which was the old controller. Today's
release uses BBR, which starts with 240 kB, so its least possible times for a fresh exact frame are lower and the gaps a bit larger. The
corrected page says the exact frame asked while the view is still loading waits 1.3-1.7 s longer than it must (2.3-2.8 times its floor),
and up to about five times its floor when the view reads ahead. Three items on the old list (a fresh connection for a small frame, the
fallbacks after a pause, our dial) were measured on the old release; the page now says so, and BBR may already have removed the first.
