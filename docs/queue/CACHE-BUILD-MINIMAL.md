state: started
started: 2026-12-01 20:06 UTC
heartbeat: 2026-12-01 20:09 UTC
by: rLZfHVDA
outputs: claude/cache-design-1130 (building), draft PR into claude/eval-release to come
## Resume
Done: claude/cache-design-1130 86b0d850 = c1d5a876 + merge of claude/eval-release 709c3096 (docs/lines/client.md
conflict kept both sides). Read §11.6 with §11.14 C1-C4 and m1-m8; WINDOW-REFETCH-DIAGNOSIS hands over path 1 (the
rock); CACHE-WRITE-CELLS done (so C3: one PR removes all three decoded writers).
Next, in order: client/transport/cache.js + cache.test.mjs (tests 5-8, a stand-in OPFS); downloader.js (reading
state, serveWant/addToFill/askFor/again, copy map, open awaited by start and dial) + tests 1-4, 9-12 and C1's two;
decoder.js done carries exact; remove the old writers (C3); viewer.js passes cache {key, identity}; lab/gate rework;
docs; gate; timed cells; draft PR. Commands: cd wt-pacs; git checkout claude/cache-design-1130;
node client/transport/cache.test.mjs; node client/transport/downloader.test.mjs; scripts/gate.sh.
## Result
