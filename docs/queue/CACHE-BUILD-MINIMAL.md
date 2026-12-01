state: started
started: 2026-12-01 20:06 UTC
heartbeat: 2026-12-01 20:33 UTC
by: rLZfHVDA
outputs: claude/cache-design-1130 (building), draft PR into claude/eval-release to come
## Resume
Done: claude/cache-design-1130 86b0d850 = c1d5a876 + merge of claude/eval-release 709c3096 (docs/lines/client.md
conflict kept both sides). Read §11.6 with §11.14 C1-C4 and m1-m8; WINDOW-REFETCH-DIAGNOSIS hands over path 1 (the
rock); CACHE-WRITE-CELLS done (so C3: one PR removes all three decoded writers).
Pushed: bb7285c2 cache.js + tests 5-8 (4 mutants killed); ad271934 downloader + decoder.js, tests 1-4, 9-12, C1's
two (11 mutants killed, list in the PR body to come). 
2512615d removal (C3): view/cache.js, store-worker.js, frame-file.js and their tests, store/controller/view-worker/
consumer/decoder branches, the ?writer= lever; check.mjs --tabs reworked to both views (test 13); gate, deploy.
fc5dec46 docs; test 13 (check.mjs --tabs, both views) passes, its mutant (writes dropped) caught.
Measured (rows/chromium-1201.tsv, 200 synthetic grey-16 frames, loopback, 6 rounds): first-open fill slower with the
cache, page x1.46, worker x1.15; first picture and reopen unchanged. Serial writes against concurrent, interleaved:
page x0.83, worker x0.92 (rows/serial-vs-concurrent-1201.tsv), committed. Then: writes wait until nothing is owed (ddca4522, a test, mutated); against the parent page x1.06, worker x0.98, inside
the A/A pair's spread (rows/quiet-vs-parent-1201.tsv, rows/aa-parent-1201.tsv). 6a036d29: cache-plan §11.15 Built,
docs/lines/client.md, removed paths pointed to 709c3096 (check_links clean). Running: scripts/gate.sh --quick
(log /tmp/claude-0/gate.log). Next: draft PR into claude/eval-release, state done.
## Result
