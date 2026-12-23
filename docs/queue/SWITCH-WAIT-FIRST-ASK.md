state: done
started: 2026-12-23 06:05 UTC
heartbeat: 2026-12-23 06:13 UTC
by: syfeJgEp
outputs: claude/switch-wait-first-ask, cfcae20f6, PR 714

## Resume

2026-12-23 06:11 UTC: 535073f3e: page corrected in place, line doc. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SWITCH-WAIT-FIRST-ASK/gate.log, then draft PR into claude/release-v0, ledger done.
2026-12-23 06:10 UTC: 42956be3d: rows recomputed (only D1's waits move: 27 runs; no run changes band; 462/480 stands). Next: correct migration-arms-emulated.md in place (summaries, the waits paragraph, verdict line, sitting-3 rule), line doc, draft PR.
2026-12-23 06:08 UTC: d6661031c: emulated_rows.py first-ask rule + land_ms, test (fails on old rule and 3 mutants), in gate. Next: recompute runner-cells and runner-cells-appears-2 runs.tsv/summary.tsv from run 50949525501's artifacts (captures) + committed rows; correct migration-arms-emulated.md in place.
2026-12-23 06:05 UTC: claimed. Next: the brief.

## Result

Done: `emulated_rows.py` times each pace wait from the frame's first ask (or the switch, the later), as NM §5.3's statistic says, with `land_ms` (landing time from the switch) beside it; test `emulated_rows_test.py` in the gate's lab step fails on the old last-ask rule and three mutants. Draft PR 714 into `claude/release-v0`, tip `cfcae20f6`.
Recomputed (*derived*, nothing ran): every `runs.tsv`/`summary.tsv` of `rows/2026-12-22-emulated/`; runner-cells from run 50949525501's artifacts with captures (the old rule reproduces the committed files byte for byte first). 27 runs change wait, all D1 pace; no run changes band (462/480 and 153/160 stand). D1's S_emul-500 pace median 263 ms (0 %), 217 (1 %), was 108/108. On landing time, asks in the first 600 ms: D1 12/12 and E-os 11/11 at 691–693 ms (0 %): a tie, not one R.
`migration-arms-emulated.md` corrected in place (the *was* kept), with the rule sitting 3's read must follow; native line doc updated.
Fixtures and limits: Linux namespaces on ubuntu-24.04 runners (4 vCPUs), quinn 0.11.19, netem R 80/40 ms, dbts_a1-q8-g8-cut sizes; behaviour and order only, no phone time.
Gate: not run whole here: its prerequisites step stops on the WASM client (no wasm-pack; not installed by rule). Run directly: the new test, comment budget, check_links (3 unresolved, as on release-v0), line-doc sizes, all green. gate.yml does not run on PRs into claude/release-v0.
For the owner: the tool that read the fake-network test counted the reconnect's wait from its second request, after it had already reconnected, so it looked faster than moving the connection when the network vanished for half a second. Counted from the first request, both deliver the picture at the same moment; nothing else in the results changes.
