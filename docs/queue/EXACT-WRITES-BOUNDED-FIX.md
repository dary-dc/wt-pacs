state: done
started: 2026-12-26 20:24 UTC
heartbeat: 2026-12-26 21:25 UTC
by: Y6eCG1fM
outputs: claude/exact-writes-bounded, a09efc571, PR #1026

## Resume

2026-12-26 21:11 UTC: f6a9f14f2 pushed; n1 flake (a_stream_ranked_after_its_header_is_queued...) interleaved: fix 0/8, bf428ac6f 1/8 suites; rerunning gate --quick --no-browser --parts lab,native; next: product server steps by hand, PR 1026 body, done
2026-12-26 20:53 UTC: f6a9f14f2 pushed; gate's product part cannot run here (client/transport/wasm/pkg missing: wasm-pack and the wasm32 target not in the container); running gate --quick --no-browser --parts lab,native, then the product part's server steps by hand; next: PR 1026 body, done
2026-12-26 20:53 UTC: f6a9f14f2 pushed (code, tests, docs); running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/EXACT-WRITES-BOUNDED-FIX/gate.log; next: commit the log, PR 1026 body, line-doc size on release-gather-13, done
2026-12-26 20:53 UTC: 6f46426fa pushed; probe fails on bf428ac6f (9 and 64), passes here; mutants bound-removed, acks.len, wait-in-send, once-per-frame, names-held each fail a test; next: design.md line 44, line doc, gate, PR 1026 body
2026-12-26 20:29 UTC: 06b21225e pushed: planner holds exact asks without room (link.exact_room), probe as a_view_ask_is_not_held_behind_exact_asks_unacknowledged; next: tests, three mutants, probe on bf428ac6f, docs, gate
2026-12-26 20:24 UTC: claimed. Next: the brief.

## Result

B1 closed by option (a), on `claude/exact-writes-bounded` `a09efc571` (PR #1026, draft, into `claude/release-gather-13`; not merged). `Link::exact_room` counts exact writes alone (entries `≥ exact_from`); without room the planner holds exact asks in hand, in their order and once per frame, and serves view asks and fills past them; the loop wakes on a new ask or an exact write ending. The wait in `send` is removed.
Measured (this container, loopback, a relay dropping the server's datagrams, the 8-entry paired fixture; behaviour only): the review's probe, kept as `a_view_ask_is_not_held_behind_exact_asks_unacknowledged` (9 and 64 exact asks), passes here and fails on `bf428ac6f` at 9 and at 64. Five mutants each fail a test: bound removed, the `acks.len()` form, the wait back in `send`, no once-per-frame hold, held exact frames named to read ahead. 13 exact tests pass; `series-server` 202 passed, with telemetry 208.
n1's flake (`a_stream_ranked_after_its_header_is_queued_is_sent_at_its_rank`) failed in 1 of 8 suites on `bf428ac6f` and 0 of 8 here, interleaved: it was there before this change.
Gate: `--quick --no-browser --parts lab,native` green (log in this row's folder); the product part cannot run here (no wasm target, so `transport_wasm_bg.wasm` is missing), so its server steps were run by hand. CI did not run. The line doc is within its size when merged onto the target.
In plain words: an app asking for many lossless frames on a slow link could stop the server from reading the reader's next ordinary ask. Now those lossless asks wait their turn in the server's queue, and ordinary asks go past them. A lossless frame asked twice while it is still waiting is sent once.
