state: done
started: 2026-12-10 22:50 UTC
heartbeat: 2026-12-10 22:51 UTC
by: vrRASzzu
outputs: docs/queue/KEEP-WHAT-ARRIVES.md corrected in place (nine dated correction lines, the old text kept); docs/lines/client.md one entry; nothing built, no product code, no branch, no PR, nothing run against the host
## Resume
2026-12-10 22:50 UTC: claimed (docs/queue-2026-12-09.md: HOST-ASK-QUEUE-L and TCP-WAYS-RUN wait on HOST-LOCK, held by the phone sitting; H2-ARM-DESIGN-FIX-REVIEW's input moved at 22:38, under 20 minutes; this file's first due row).
2026-12-10 22:51 UTC: done. Nothing to resume. Next: KEEP-WHAT-ARRIVES-FIX-REVIEW (a session that wrote none of KEEP-WHAT-ARRIVES, its review or this fix).

## Result
By `docs/queue/KEEP-WHAT-ARRIVES-REVIEW.md`, each finding a dated "Corrected ... (KEEP-WHAT-ARRIVES-FIX, <finding>)" line under the
text it narrows, the text kept. Fixtures: none run here; the review's probe (`stray.ts`, `stray.txt`) and mutant (`mutant.diff`,
`mutant.txt`) cited as **measured** there, on node 22 in a container at `claude/release-v0` `95c78e0e9`; `frame-session.ts`
`deliver` re-read at that commit (**read**). No link, no browser, no timing.
* B1: §1 after the table (rows 3 and 4 hold only for a frame no one owes when it lands; once re-requested the stale copy is used,
  the request's copy dropped); §3 "The change" and "What it buys" (a crossing saved only inside that window, the share **not
  measured**); the plain words.
* m1: §1's "Checked" (the test asserts arrival only; the drop is real, the test's claim of it is not); §3's test sentence.
* n1: 36 to 42 jumps (**derived**), not 35. n2: `hold` may evict a frame outside the want at once. n3: `serveKept`'s order
  needs a cache; without one, arrival order. n4: on demand's first frame rides the dial as a one-frame fill.
Nothing else in the page changed.

For the owner: the page now says plainly that a late frame is thrown away only when it beats its own second request; once
the browser has asked for it again the late copy is used and the second one is wasted. The frame crosses twice either way, so
the cost is as the page said, but keeping late frames in the cache would only save the download for the few that land in that
short gap, and nobody has counted how many that is. Nothing to decide.
