state: done
started: 2026-12-01 11:05 UTC
heartbeat: 2026-12-01 11:13 UTC
by: tzdzueKm
outputs: claude/cache-design-1130 at 124b7128b (cache-plan.md §11 fixed in place, 2bc2ba7a1..124b7128b; §11.13
  *How each closed*; docs/lines/client.md); no PR
## Resume
Done. Next: CACHE-DESIGN-1130-FIX-REVIEW (blind; findings as cache-plan.md §11.14, latest 12-01 20:00). M1's in-place
edit of docs/queue/CACHE-DESIGN-1130.md is left to the coordinator (this row may push its own status file only); the
corrected values are in §11.13 *How each closed*.
## Result
B1-B3, M2, M3 and the minors closed in place in cache-plan.md §11; docs only, nothing built or run; code at
claude/eval-release 1fdb51eb (still its tip). Fixtures: none run; §9's cloud rows, one phone, CDD floors.
B1: a frame is kept when its decode did not fail (true or unchecked), its stored bytes' XXH3 checked on read; a
series kept with or without digests, its identity its metadata's XXH3. B2: the four ways to the wire (serveWant,
addToFill, askFor for the exact frame and page-view misses, again() with the dispatch copy), a reading record, the
opening run built after the cache's open with a pre-stated fallback, G > 1 limit; tests 9-12 added, 13 in all.
B3: questions 1-2 recorded as answered; R8 per device (desktop fits ~4x, phone unmeasured); decoded frames an arm
with a rule for CACHE-WRITE-CELLS written first; no eviction, no Web Locks. M1 not edited (permission), values given.
Day re-sized: ~110 code + ~300 test lines in, ~1 000 out, 9-10 h; removal a second PR if CACHE-WRITE-CELLS is late.
Owner (11-30; each place marked provisional, a no changes only those): (3) keep view frames on a decode that did
not fail, guarded by their bytes' XXH3: yes; (4) decoded frames in this release: no, later; (5) no eviction: yes.
For the owner: the cache now keeps the AV1 view slices the demo shows, guarded by a fingerprint of their stored
bytes, and every road to the server (scroll, exact button, page view, first request, crashed decoder) asks it
first; decoded slices are measured in this release rather than ruled out on paper.
