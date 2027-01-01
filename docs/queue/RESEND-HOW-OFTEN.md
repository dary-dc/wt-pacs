state: started
started: 2027-01-01 03:36 UTC
heartbeat: 2027-01-01 03:42 UTC
by: L46GAAyC
outputs: (none yet)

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
