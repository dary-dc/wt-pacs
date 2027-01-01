state: done
started: 2027-01-01 03:36 UTC
heartbeat: 2027-01-01 03:43 UTC
by: L46GAAyC
outputs: claude/work-ledger, docs/queue/RESEND-HOW-OFTEN/page.md, no PR

## Plan

Decided: reading and arithmetic only, one page `docs/queue/RESEND-HOW-OFTEN/page.md` on the ledger; no build, no run.
1. List the cases from LIST-ONLY-MESSAGE §1 and LIST-NEVER-TWICE §1; check each against the client on
   `claude/ordered-list-only` (grep for where a frame's bytes are dropped: memory copy eviction, store write/evict,
   decode failure, reload); add or strike with file:line.
2. Per case: (a) who can meet it, vendor docs quoted, share only where published, else "not known"; (b) series and
   gestures that reach it, from the repo's fixtures vs the code's limits; (c) frames per visit, derived, as a range.
3. Removal per case, one line; cases left.  4. Cost of a new connection instead (LIST-NEVER-TWICE §5).
5. Field reports: do they show it; smallest count that would (proposal).
Ends: table, <= 8 plain lines for the owner, proposed lines for `docs/WIRE.md` §The list.
Checked by: every case has a code line; every quote a source; every number labelled measured/derived/not known.

## Resume

2027-01-01 03:42 UTC: 04:20 page pushed (docs/queue/RESEND-HOW-OFTEN/page.md). Next: line doc, then ledger.py done.
2027-01-01 03:38 UTC: 03:55 plan pushed; reading the client on claude/ordered-list-only 27eebeff2a (downloader.js hadHere/sendList, cache.js, store.js). Next: write docs/queue/RESEND-HOW-OFTEN/page.md in /tmp/wt-ledger and push.
2027-01-01 03:36 UTC: claimed. Next: the brief.

## Result

Page: docs/queue/RESEND-HOW-OFTEN/page.md (reading at claude/ordered-list-only 27eebeff2a; nothing built or run).
`resend` names a frame only when this connection brought it, the page no longer holds it and the device keeps no copy (downloader.js l. 397-419).
Seven cases: C1 no coded copy past 256 MiB (no OPFS: Firefox private by pref, Safari private by WebKit source; a full store), C2 no copy at all (hasher failed; added), C3/C3' a decoder lost, C4 the exact decoder lost, C5 a kept copy refused on the same connection, C6 a store write failing other than full (added), C7 failed on its way and wanted later. Five struck.
Derived: no repository series passes the 256 MiB memory copy (dbts_b1 view + exact 130.6 MB; dbts_b_max about 221 MB, estimated); C1 needs a series past 256 MiB coded and past the view window, e.g. a 2 000-frame CT: up to 364 frames (59.7 MB) each pass back without a store.
Removable by the page alone: C2, C3, C4, C6. Left: C1, C5, C7. Without `resend`: one re-dial a pass back, about 0.15-0.87 s (LIST-NEVER-TWICE §4).
Shares of readers in private windows or web views, and decoder-loss rates: not known. Proposed: report fields `resent` and `store`.
Proposed (not edited): WIRE.md §The list "Why resend" line; LIST-NEVER-TWICE / LIST-ONLY-MESSAGE §1 "the common case" corrected.
No fix row appended: the removals in §3 wait on the owner's choice on the field; no defect costs the reader today on the fixtures.
Owner: whether to keep `resend`, remove C2/C3/C4/C6 at the page, and add the two report fields.
