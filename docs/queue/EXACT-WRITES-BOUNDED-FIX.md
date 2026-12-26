state: started
started: 2026-12-26 20:24 UTC
heartbeat: 2026-12-26 21:11 UTC
by: Y6eCG1fM
outputs: (none yet)

## Resume

2026-12-26 21:11 UTC: f6a9f14f2 pushed; n1 flake (a_stream_ranked_after_its_header_is_queued...) interleaved: fix 0/8, bf428ac6f 1/8 suites; rerunning gate --quick --no-browser --parts lab,native; next: product server steps by hand, PR 1026 body, done
2026-12-26 20:53 UTC: f6a9f14f2 pushed; gate's product part cannot run here (client/transport/wasm/pkg missing: wasm-pack and the wasm32 target not in the container); running gate --quick --no-browser --parts lab,native, then the product part's server steps by hand; next: PR 1026 body, done
2026-12-26 20:53 UTC: f6a9f14f2 pushed (code, tests, docs); running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/EXACT-WRITES-BOUNDED-FIX/gate.log; next: commit the log, PR 1026 body, line-doc size on release-gather-13, done
2026-12-26 20:53 UTC: 6f46426fa pushed; probe fails on bf428ac6f (9 and 64), passes here; mutants bound-removed, acks.len, wait-in-send, once-per-frame, names-held each fail a test; next: design.md line 44, line doc, gate, PR 1026 body
2026-12-26 20:29 UTC: 06b21225e pushed: planner holds exact asks without room (link.exact_room), probe as a_view_ask_is_not_held_behind_exact_asks_unacknowledged; next: tests, three mutants, probe on bf428ac6f, docs, gate
2026-12-26 20:24 UTC: claimed. Next: the brief.

## Result
