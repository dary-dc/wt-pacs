state: done
started: 2026-12-26 13:21 UTC
heartbeat: 2026-12-26 13:45 UTC
by: rFYjAqS9
outputs: claude/cache-copy-off-wait db9ba4fe2, PR 992

## Resume

2026-12-26 13:38 UTC: PR 992 at db9ba4fe2; waiting on CI's gate (product, lab, deploy) on PR 992, then ledger.py done
2026-12-26 13:28 UTC: PR 992 at db9ba4fe2; gate stops here at the WASM client prerequisite (no wasm-pack, no decoder vendor; not installed); unit steps by hand green, logs in docs/queue/CACHE-COPY-OFF-WAIT/; waiting on CI's gate on PR 992, then ledger.py done
2026-12-26 13:27 UTC: db9ba4fe2 pushed, draft PR 992 into claude/release-v0; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/CACHE-COPY-OFF-WAIT/gate.log, then ledger.py done
2026-12-26 13:25 UTC: c412566cf on claude/cache-copy-off-wait: copy moved to the done handler, tests 3 rewritten + new copy test, 6 mutants caught; next: docs (client/README.md ring paragraph, ARCHITECTURE.md lost-decoder note, the lost decoder's path in evidence), line doc, gate, draft PR into claude/release-v0
2026-12-26 13:21 UTC: claimed. Next: the brief.

## Result

Done: draft PR 992 into claude/release-v0, claude/cache-copy-off-wait db9ba4fe2. Plan (1) held.
Change: dispatch posts the wire's bytes with no copy; decoder.js's done/failed replies carry `bytes` (the frame's view) in place of `buffer`; on done the downloader copies that view (the frame's own length) for a frame whose decode did not fail, then returns the buffer to the ring. The `copies` map is gone, and so is askExact's copy.
A frame lost with its decoder is read from the cache, or else asked of the wire again: one ask per frame it held, at most perDecoder per loss, the same as with no cache. Losses are rare (a crash, a hang past the deadline, a 2 s stall inside a group), so this is acceptable.
Gain, derived from PR 931's run at 14e7adf2e (one ubuntu runner, headless Chromium 141, dbts_a1; ratios only, never a phone's): 0.48 ms per frame, 4.5 % of the decode, moved off the wait for the picture. The processor does the same work. No new run.
Checked: the downloader's tests, whole; a new test (no copy at dispatch, one copy once decoded, 4 bytes out of a 64-byte buffer); test 3 rewritten. Six mutants each caught. A failed frame is never written (test 4, mutated). The local gate stops at the WASM client prerequisite (no wasm-pack, no decoder vendor; neither installed). Unit steps run by hand are green and their logs are in docs/queue/CACHE-COPY-OFF-WAIT/. CI's gate passed on PR 992 (product, lab, deploy, run 51954286129).
For the owner: the cache used to copy every new frame before decoding it, which made the reader wait about half a millisecond longer per frame. It now copies the frame after the picture is shown. The one cost: when a decoder crashes, the few frames it held are fetched again.
