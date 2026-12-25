state: done
started: 2026-12-25 00:40 UTC
heartbeat: 2026-12-25 01:13 UTC
by: MFeCion1
outputs: claude/ask-ahead-test-timing 6a9d9f8fe, draft PR #852 into claude/exact-own-file

## Resume

2026-12-25 01:09 UTC: branch at 91951525a: patch, replaced test, docs; rows on the ledger; next: gate --brief to docs/queue/ASK-AHEAD-TEST-TIMING/gate.log, then draft PR into claude/exact-own-file, result
2026-12-25 01:01 UTC: branch at 3ee8b53b4: patch 9fb1bbcc9, docs; uncommitted: the replaced test in server.rs (30 full-suite runs in progress, scratch eprintln BEGUN); next: tally, drop the eprintln, comment at link.rs:140, gate, draft PR into claude/exact-own-file
2026-12-25 00:57 UTC: patch committed on the branch; found: after it the test's wtransport client blocks accepting streams on headers (driver channel(4)), at=60; next: a quinn-level flow-control test of the patch, then replace the server test
2026-12-25 00:53 UTC: raw rows on the ledger 6fa51f4df: at 7-30 of 65 in 30 full-suite runs (bimodal), 8-12 alone; trace: 54 fill streams' first packets (74 KB) sent between the ask and its first byte; next: quinn-proto patch, set_priority requeues a queued stream
2026-12-25 00:44 UTC: 30 full-suite runs in progress (scratch eprintln, not committed); read: quinn-proto queues the ask stream's WT header at priority 0 behind fill headers (state.rs write_stream_frames, set_priority does not requeue); next: tally, trace one run, then fix
2026-12-25 00:40 UTC: branch claude/ask-ahead-test-timing at 5ada02cb4 (= claude/exact-own-file); next: 30 full-suite runs of cargo test -p series-server with a scratch eprintln of at/order.len()
2026-12-25 00:40 UTC: claimed. Next: the brief.

## Result

Done 12-25. A product defect, not the test's bound (plan case 3), traced then fixed. Measured (one 4-vCPU container, the test's 64-frame loopback fixture behind its datagram-dropping relay, bbr): before, the ask finished 7th-30th of 65 in 30 full-suite runs (7-12 alone), never first; a STREAM trace shows the server sent one packet on each of 54 not-yet-begun fill streams (74 KB) between the ask and its first byte. Cause (source: wtransport 0.7.2 OpeningUniStream, quinn-proto 0.11.19 set_priority/write_stream_frames): each stream's WebTransport header is queued at quinn's rank 0 before Media::send ranks it, and quinn does not move a queued stream when its rank changes. Fix: patches/quinn-proto-0.11.19-requeue-on-priority.patch (17 lines). The old test read wtransport's client accept order (it holds at most 4 header-less streams), which after the fix puts the ask 60th although the server sends it first; it is replaced by a quinn-client test of the server's order: 1-2 of 48 fill streams begun when the ask ends in 30 full-suite runs, 38-40 with the patch removed (red). One unrelated known flake (the goodbye test, fixed by 574c88dc9 elsewhere) in 1 of 30. The §J1-traced claim "the release is not affected" corrected in place. Not measured: the wait on the product's viewer (derived ~33 ms at 18 Mbit/s for 74 KB); wtransport's own client limit touches no product client today, so nothing to fix there. Gate: prerequisites missing here (no wasm-pack); its cargo lines, comment budget, patch checks, line-doc size pass; CI did not run.
For the owner: when the reader jumped to a frame during a download, the server meant to send that frame first, but a library detail made it wait its turn behind a slice of every frame already queued; a small patch to that library makes "first" mean first, and the test now checks the server rather than the test's own client.
