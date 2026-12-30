state: done
started: 2026-12-30 22:03 UTC
heartbeat: 2026-12-30 22:11 UTC
by: fCSLqc62
outputs: ledger docs/queue/LIST-MESSAGES-UNDER-OVERLOAD/{page.md,way.diff,assert-probe.diff} at d851c499c7; no branch, no PR

## Resume

2026-12-30 22:10 UTC: way.diff and assert-probe.diff pushed in LIST-MESSAGES-UNDER-OVERLOAD/; probe fails on 36a13101a6 and probe.diff alone (35 first), passes with the way (95..99); 4 mutants fail; cargo test --lib 225 pass. Next: page §3, §4 last row, §5, owner's paragraph, m1–m3.
2026-12-30 22:05 UTC: Claimed; read findings, page, both probes; scratch tree /tmp/wt-probe at 36a13101a6. Next: way (a) (lists in the channel while it has room, else a slot of one; an ask flushes the slot first) on the scratch tree, asserting probe, then the page.
2026-12-30 22:03 UTC: claimed. Next: the brief.

## Result

B1 closed by way (a), measured; m1–m3 closed. `LIST-MESSAGES-UNDER-OVERLOAD/page.md` is corrected in place with a dated note: the Answer, §2 (m1, m2), §3, §4's last row, §5's spec text, build line and scope, and the owner's paragraph.
The rule that holds (`way.diff` against `36a13101a6`): a list never waits. The reader puts it into the session's channel when there is room, and otherwise beside the channel, replacing the list already there. Any other ask goes in after the list beside, so their order is kept. The planner takes the list beside only once the channel is empty, and keeps `probe.diff`'s two lines. It is a new `asks.rs` (about 60 lines and an order test); nothing changes on the wire or in the page.
Probe (`assert-probe.diff`, made asserting per m3: the real `drive`, the session's channel, `forward`, twenty lists behind a 300 ms serve): fails on `36a13101a6` (35 first) and on `probe.diff` alone (35 first). Passes with `way.diff`: 95–99 in every run, current-thread once and 4 threads five times. Four mutants each fail it or the order test. `cargo test --lib`: 225 passed, 5 ignored (measured, this container, 2026-12-30).
Ruled out: (b) tokio's mpsc cannot replace a queued message (read: tokio 1.53.3 source), so it needs a hand-made channel; (c) a larger channel only moves the bound (derived, not run).
Fixtures: a LoopRecorder-shaped pipeline, no QUIC, no disk, the 300 ms standing for a slow read; the WebSocket reader shares `forward` but was not run.
For the owner: my first fix for the server's stale list was not enough. The lists also queue in a line of eight before the server decides, and the newest waited at the back. Now the newest list skips that line and replaces any older one waiting, and the rest keep their order. On the server's real path the first frame written after a slow read is now the right one every time, where before it was a stale one. ORDERED-LIST-LIMITS-BUILD builds `way.diff`, about 60 new server lines.
