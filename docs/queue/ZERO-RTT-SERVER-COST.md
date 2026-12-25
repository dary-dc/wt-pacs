state: done
started: 2026-12-25 00:45 UTC
heartbeat: 2026-12-25 01:55 UTC
by: p8FbN5MC
outputs: claude/zero-rtt-server-cost, 3fc01819f, PR 857

## Resume

2026-12-25 01:51 UTC: gate stopped at its prerequisites (no wasm pkg: needs wasm32 target and wasm-pack, not installed by rule); running its cargo steps directly (server default/telemetry/lab-levers, native-client, lab window-harness --locked); next: draft PR, done
2026-12-25 01:41 UTC: results and verdict pushed 41cd213c6; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/ZERO-RTT-SERVER-COST/gate.log, line-doc size on the merged tree, draft PR into claude/release-v0, ledger.py done
2026-12-25 01:39 UTC: rows pushed ba5e7f28e (225, 0 failed); next: results + verdict on docs/transport/evidence/zero-rtt-server-cost.md, design.md's 0-RTT line, docs/lines/native.md, gate, draft PR into claude/release-v0
2026-12-25 01:29 UTC: counted run started 01:29: lab/scripts/zero_rtt_cells.sh <scratch arms> <scratch out> 5 100 (protocol at d75905378, pilot of arm all only, uncounted); next: rows into docs/transport/evidence/zero-rtt-server-cost/rows.jsonl, results, verdict, gate
2026-12-25 01:26 UTC: protocol pushed at d75905378 (docs/transport/evidence/zero-rtt-server-cost.md) before any counted run; arms building in scratch worktrees (base done); next: pilot (uncounted), then lab/scripts/zero_rtt_cells.sh ARMS OUT 5 100, rows into docs/transport/evidence/zero-rtt-server-cost/
2026-12-25 01:21 UTC: commits 1671b667d f3f2ae70f 7fe0b3833 5d666e138 pushed: the three changes, 5 tests, each mutated and caught. Next: lab/window-harness bin zero_rtt (counted round trips over lab/scripts/link_impair.py), the protocol page docs/transport/evidence/zero-rtt-server-cost.md pushed before the counted run, 5 server builds (base, +1, +1+2, +1+2+3, base+3)
2026-12-25 01:06 UTC: commits 1671b667d (tickets offer 0-RTT) and f3f2ae70f (into_0rtt + only a read early) pushed, tests mutated (both caught); next: commit 3 quinn-proto bloom + token tests (cap lifted, crowded no Retry), then lab bin, protocol page, interleaved runs
2026-12-25 00:49 UTC: Branch claude/zero-rtt-server-cost from release-v0 2b7610d05; next: commit (1) max_early_data_size in build_endpoint, (2) into_0rtt on wt-pacs/1 + early-data read-only refusal + test, (3) quinn bloom; then lab/window-harness bin zero_rtt counting over link_impair.py
2026-12-25 00:45 UTC: claimed. Next: the brief.

## Result

Built on `claude/zero-rtt-server-cost` (draft PR 857 into `claude/release-v0`, head `3fc01819f`, not to be merged by itself), native ALPN only: (1) tickets offer 0-RTT, 1 line; (2) `into_0rtt()` with only a read taken before the handshake, ~21 lines; (3) address tokens, quinn-proto `bloom` (+fastbloom, siphasher). Five tests, each mutated and caught.
Counted (protocol pushed first at `d75905378`; 5 server builds interleaved, 5 rounds, 225 rows, 0 failed; 100 ms userspace relay, three synthetic frames, one cloud host; counts, not a phone's times): tickets alone earn nothing; (1+2) one round trip to the first byte for a returning reader (2.03 to 1.02), the whole frame sooner only under the ~3.6 kB unvalidated budget; tokens alone one round trip on a crowded server (3.04 to 2.03); all three: 12 kB frame whole at 1.15 against 2.03, crowded 1.16 against 3.04.
Missed: the 262 kB frame's last byte (predicted 3/2, read ~4.3/3.8), and with early data but no token it rose to 4.95 median; cause not read. No served path carries it (unmerged), so nothing to fix now.
Replay (theory, source, one test): once per captured flight per process; without a token at most 3x received + one datagram (5 100 B bound); with a token, up to the first window (240 kB) to the token's own IP; memory up to the 10 MB send window for 30 s.
Found and fixed: a raw refusal closed before the handshake lost its code and reason (existing test caught it; `769bfee3a`).
Gate: stopped at its prerequisites (no WASM pkg; no wasm32 target or wasm-pack, not installed by rule); its cargo steps for this change run directly and green (logs in docs/queue/ZERO-RTT-SERVER-COST/); CI did not run.
Page: docs/transport/evidence/zero-rtt-server-cost.md (verdict, limits, the owner's plain-prose explanation).
Owner decision: take 0-RTT with the first native version, later, or never. Recommended: later, with the app keeping its ticket and tokens across launches; tokens first if crowded servers matter sooner. Provisional on how often readers return to an address and one round trip's share of a phone's open.
