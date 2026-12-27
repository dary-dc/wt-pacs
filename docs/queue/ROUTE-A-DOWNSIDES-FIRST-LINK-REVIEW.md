state: done
started: 2026-12-27 19:58 UTC
heartbeat: 2026-12-27 20:02 UTC
by: NfvByAAp
outputs: docs/queue/ROUTE-A-DOWNSIDES-FIRST-LINK-REVIEW/findings.md; ready to merge: claude/route-a-downsides, c4c6bf1e74 (PR 1072)

## Plan

Text review, blind (this session wrote none of it). Work: `claude/route-a-downsides` 2ae6649696..c4c6bf1e74 (PR 1072).
1. Every sentence of `docs/app/evidence/route-a-downsides.md` that names a link: none may still give the loopback WebSocket as the first version's link (grep socket, loopback, WebSocket, first version; read each hit).
2. Against `page-kept-whole.md` §1 at `c523860f46`: the corrected link per system matches it word for word in substance.
3. Each main-thread cost sits beside its own link; every number traced to its run's rows or page (kit run 51923069213, run 52155015626), scope and fixtures kept.
4. Old words quoted where corrected (disk-access §2 form); nothing outside the brief changed; line doc within size.
Ends "ready to merge: branch, commit" or fix rows. Findings in `docs/queue/ROUTE-A-DOWNSIDES-FIRST-LINK-REVIEW/findings.md`.

## Resume

2026-12-27 19:59 UTC: plan pushed; next: read the diff 2ae6649696..c4c6bf1e74 and page-kept-whole §1 at c523860f46
2026-12-27 19:58 UTC: claimed. Next: the brief.

## Result

Done 12-27, blind, text review of `claude/route-a-downsides` 2ae6649696..c4c6bf1e74 (PR 1072, into `claude/app-docs-gather`); no blocker. ready to merge: claude/route-a-downsides, c4c6bf1e74 (not merged).
No sentence of `docs/app/evidence/route-a-downsides.md` still names the loopback WebSocket as the first version's link: items 3, 4, 5, the table's rows 3, 4, 4', 5 and the plain words give `page-kept-whole.md` §1 at `c523860f46`, old words quoted; the loopback's costs sit under "the fallback".
Each main-thread cost is beside its link. Android figures recomputed from the S23 sitting's raw rows (`docs/phone-rows/raw/2026-12-26/links-phone/rows.jsonl`: one S23, two rounds, loopback on the phone): journal 0.797/0.98, port 1.227/1.549, loopback 0.069/0.089 s a GiB on the app's UI thread, the 11-12x and 17-18x ratios and "less processor in all" hold. iPhone figures (3.00 and 1.19 ms a MiB, one iOS 27.2 simulator, run 52155015626) match `claude/iphone-named-buffer-live` 53046e0e63, with both of that run's review caveats carried.
The carrier claim checked in `carrier/src/lib.rs`: the page-written counter is taken modulo the slots, the last record word inside the mapping.
Scratch merge onto `claude/app-docs-gather`: clean, line docs within 12 288 bytes, links the same 3 unresolved before and after. Gate not run (docs only).
Minors, no fix row (`docs/queue/ROUTE-A-DOWNSIDES-FIRST-LINK-REVIEW/findings.md`): m1 the iPhone figures aren't yet on the linked `iphone-memory-doors.md` here (PR 1074 first, or name its branch); m2 "the relay" in items 2 and 9 names the loopback's Rust piece; m3 run 51923069213 is the kit's run, not the sitting's rows.
Line doc not touched: the reviewed branch is not this row's to push.
For the owner: the downsides page now names the reviewed links and puts each cost on its own link. Its numbers check out against the phone's raw rows. Merge it after the iPhone buffer page (PR 1074), so its iPhone figures point at a page that has them. No decision is asked.
