state: done
started: 2026-12-28 01:01 UTC
heartbeat: 2026-12-28 01:46 UTC
by: yVmajEii
outputs: claude/iphone-scheme-check-stall d88c05ddec, PR 1084, run 52200230052

## Resume

2026-12-28 01:44 UTC: Run 52200230052 rows pushed: 24 of 24 full (outcome E); 9 of 56 frames sent twice a visit (fill + asks). Next: Results/verdict in the page, append rows for the duplicates and an interleaved stamped/unstamped rerun, line doc, done.
2026-12-28 01:41 UTC: Run 52200230052 still on its visits at 01:41Z (more than 3: fewer stop short). Next: as before.
2026-12-28 01:29 UTC: Run 52200230052 (524dc72cff) on its visits since 01:15Z; ledger: CAUSE row's Result corrected in place (bfe7dac09a). Next: download artifact into docs/app/evidence/scheme-check-stops-short/runs/52200230052-524dc72cf-ios27/, read with the W/S/R table.
2026-12-28 01:10 UTC: Protocol pushed e8d1e4ba84+77805160f4; job stamps 524dc72cff; run 52200230052 started 01:10Z. Next: when done, gh api .../actions/runs/52200230052/artifacts, download scheme-check-stall-ios27 into docs/app/evidence/scheme-check-stops-short/runs/52200230052-524dc72cf-ios27/, read W/S/R per §Why the bytes slow.
2026-12-28 01:05 UTC: B1, m1-m3 and the rerun's protocol pushed (e8d1e4ba84, claude/iphone-scheme-check-stall). Next: relay 'head of frame' note + job RUST_LOG=series_server::transport::link=debug, checked locally, pushed to start run; then read W/S/R per the page's §Why the bytes slow.
2026-12-28 01:01 UTC: claimed. Next: the brief.

## Result

Done on `claude/iphone-scheme-check-stall` at `d88c05ddec` (PR 1084, draft, updated). Run 52200230052 at `524dc72cf`, its protocol pushed before it (`e8d1e4ba84`, `77805160f4`).
B1: the bytes ratios are recomputed by the visit each path session starts in: 1.14× and 1.19×, against the control's 1.04×. m1 (the 6 s doubled wait), m2 (the link checker is back to the base's 3) and m3 (cwnd 0.006 to 2.67 MB) are closed in `docs/app/evidence/scheme-check-stops-short.md`. The CAUSE row's Result is corrected in place on the ledger.
B2: `ask written` was lost for two reasons, both shown on a cloud container. The server's `series_server=info` overrides `RUST_LOG=series_server=debug`, and the server logs to its stdout (`host/server.out`), which the job did not keep. The job now sets `series_server::transport::link=debug`, keeps `*.out`, and the relay stamps `head of frame`. The product is unchanged.
Measured (outcome E): 24 of 24 visits whole, with no slow session, at the same load (ps sums 100 to 306 %, median 225 %). The uncounted run 52195231955 had 1 visit short and slow sessions in 3 of 24 visits. The slow bytes are not settled, and the old "runner saturates, no product fix" is withdrawn. Appended: SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES and its review, which count slow sessions, not stops.
Found: 1 to 12 frames per visit are sent twice. The page asks frames that its own fill already has in flight, and the server sent 1.07× to 1.25× the series. Appended: FILL-FRAMES-SENT-TWICE-CAUSE and its review.
Fixtures and limits: `dbts_a1`, iOS 27.2 simulator, one `xcode-27` runner (3 cores), loopback relay. Behaviour only, no iPhone's time.
Gate: stops at its prerequisites here (no WASM build). Relay tests, comment budget, link check and line-doc size (12 286) pass. CI's gate does not run on a PR into this base.
For the owner: the stalls happen because the relay holds whole frames, and that fix stands. Why the server's bytes sometimes slow is still open, so no "nothing to fix" is claimed. Separately, the check visit sends some frames twice, and a row now finds which side does it.
