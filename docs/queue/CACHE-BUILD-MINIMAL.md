state: done
started: 2026-12-01 20:06 UTC
heartbeat: 2026-12-01 20:44 UTC
by: rLZfHVDA
outputs: claude/cache-design-1130 6a036d29 (from c1d5a876 + claude/eval-release 709c3096), draft PR 458 into
  claude/eval-release; rows lab/cache-build/rows/; cache-plan.md §11.15; review row CACHE-BUILD-MINIMAL-REVIEW appended
## Resume
Done. Commits on claude/cache-design-1130: bb7285c2 cache.js; ad271934 downloader; 2512615d removal (C3); fc5dec46 docs;
4056a829 test 13; ee8f091e serial writes; ddca4522 writes after quiet; 6a036d29 §11.15. Gate --quick OK at 6a036d29.
Next: CACHE-BUILD-MINIMAL-REVIEW (appended). PR 453 (WINDOW-REFETCH-DIAGNOSIS) also edits downloader.js: whichever
merges second resolves the conflict (setWant/serveWant).
## Result
Built: the downloader keeps each frame's coded bytes (OPFS, a file a frame, XXH3 after them; memory where refused; no
eviction) once its decode did not fail (true, or unchecked for the AV1 view); a kept frame is read on all four ways to
the wire (reading state). The view's decoded cache and its three writers are removed (+257 -998 client lines).
Tests: 17 node tests and test 13 (--tabs, both views), every mutant killed (16 + 1). Departure, measured: writing at
each done slowed a first open's fill x1.46 (page view); writes now wait until nothing is owed. As built vs the parent,
interleaved, 8 rounds: fill page x1.06, worker x0.98; first picture x1.00 / x0.94; A/A x0.95 / x1.09 (measured).
Fixtures and limits: 200 x the contract's 160x160 16-bit HTJ2K frame, loopback, Chrome for Testing 158 SwiftShader, one
4-vCPU container, CPU-bound; no DBT volume, link, Firefox or phone. Owed: the cells on dbts_a1/b1/c1 at CLEAN/LTE and
the gain cells (§11.15). No owner decision needed.
For the owner: the viewer now keeps each slice as it arrived (compressed, ~0.46 MB instead of 17 MB decoded) in the
browser's file area, so scrolling back, pressing Lossless again or reopening the series reads it locally instead of
asking the server. The old lab-only decoded cache is gone. Writing to disk during the fill first made it ~1.5x slower;
it now writes once the fill is done, and then measures the same as today on a small test series. The real volumes
over LTE and a phone are still to be timed.
