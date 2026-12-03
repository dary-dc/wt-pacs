state: done
started: 2026-12-03 16:26 UTC
heartbeat: 2026-12-03 16:29 UTC
by: yPvjYNzg
outputs: claude/window-v1 80ce9993f (docs/design/window.md: the rules fixed in place, §Fixed (WINDOW-RULES-FIX)), a905813ff (docs/lines/client.md)
## Resume
Done. Nothing left. Next: WINDOW-RULES-FIX-REVIEW (another session). Claimed 16 min after the inputs moved: Amendment 12's waiver
read as covering the WINDOW-RULES rows.
## Result
Read: window.md and its §Review at claude/window-v1 b1b754bcb; the code at claude/eval-release c5b811b9b (cache.js, downloader.js
isQuiet, store.js withheld and #farthest, controller.js paint loop and #paintable). Docs only; nothing built, run or timed.
Fixtures: none run; the page's own (dbts_b1, 50 slices, the largest; no multi-gigabyte series, no phone run).
* B1 closed in the rules: N-memory is one 256 MiB limit over decoded frames, coded writes waiting and coded kept where the store
  refused, shared in rank order; writes waiting capped at one decoded frame (17.0 MB on dbts_b1), past it the oldest goes without
  quiet(). Cost (derived): W 15 -> 14 only while >13 MB of writes wait (phone writes 9.9 MB/s in a fill, measured, cell S); a full
  store keeps ~13 MB coded in memory, not 256 MiB. Store row and a breaks-table row added.
* B2 closed: N-pace up to 9.4 slices/s (derived, WINDOW-V1-READER §2); N-missing: a withheld frame is owed no more, shown missing
  under its number, passed. The held reader is not frozen: controller.js #paintable already counts withheld frames (read in code).
* N1 R0 holds R3 only; N2 CPU named (theory); N3 wire bound = bytes handed to the transport, paint out of N-bound; N4 #farthest
  break added; N5 scopes stated.
Owner: none asked. In plain words: memory now counts the compressed slices waiting to be saved as well as the pictures, and a slow
store can cost at most one of fifteen pictures; the reading pace has its number, about 9 a second; a slice that can never arrive
shows as missing and the reader moves on, as the viewer already does; the exact frame pauses only the background download.
