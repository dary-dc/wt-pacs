state: done
started: 2026-12-26 21:16 UTC
heartbeat: 2026-12-26 21:23 UTC
by: 3PZovwp7
outputs: claude/exact-decoder-kept 3b1d81a37, PR 1032

## Resume

2026-12-26 21:21 UTC: 3a55f15ac on claude/exact-decoder-kept: T3+F3, T4+F2 fixed, tests unguarded and two added, mutants seen failing. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/EXACT-DECODER-KEPT/gate.log, line doc, draft PR into claude/release-gather-13.
2026-12-26 21:16 UTC: claimed. Next: the brief.

## Result

Done: `claude/exact-decoder-kept` `3b1d81a37`, draft PR 1032 into `claude/release-gather-13` (`f85ee6319`, an ancestor, so the merged tree is the branch).
T3 with F3: a failed exact frame is failed to the page and its kept copy is dropped from the cache. The chain test no longer applies to the exact decoder.
T4 with F2: `exact` keeps `init` and `held`. `held` is emptied on any answer carrying an index. `replace` respawns the exact decoder and fails each held index as lost. `askExact` reads the decoder after its wire wait.
Tests: the hunt's T3/T4 tests run unguarded. Two new tests: a failed kept exact copy is asked of the wire, and a failure then a crash fails each frame once. Four mutants each failed their tests (measured).
`downloader.test.mjs` is green. Under `DEFECTS=1` only T1 and T2 fail, which are DIAL-ONE-SESSION's.
Gate: stopped at its prerequisites (no `wasm-pack` here, nothing installed; log in `EXACT-DECODER-KEPT/gate.log`). 32 of 35 client Node suites pass when run by hand (`suites.log`). The other 3 need the WASM/TS build and fail the same way on the base. CI did not run.
Fixtures: Node suites with stand-in transport and decoders. No browser, network or phone, and no time measured.
Line doc: 12 259 bytes, and the queue-row name the review's m1 flagged has been removed.

For the owner, in plain words: when the decoder for full-quality frames failed or crashed, the page could wait forever for that frame. Now it is told the frame failed, a crashed decoder is restarted, and a bad saved copy is thrown away so the next request fetches the frame again. Nothing is asked of you.
