state: done
started: 2026-12-26 23:43 UTC
heartbeat: 2026-12-27 00:12 UTC
by: XMwSL65j
outputs: claude/list-in-the-product, 13df05f20d, PR 1039

## Resume

2026-12-27 00:06 UTC: B1-M2, m1, m2, empty-want fix pushed (tip e8474894c5); M3 rows on ledger f54a78970 (switch off: frames+FoD same as base, dial adds list=default). Next: line doc, gate --brief --log, PR 1039 body, result.
2026-12-27 00:01 UTC: B1-M2 pushed (tip 83930c241). M3 in progress: traced worktrees /tmp/claude-0/{base,tip} (trace.py adds wire-trace eprintln/console.log), release builds running; then check.mjs --cine and --preset on-demand on grey series, both trees, logs to ledger docs/queue/LIST-IN-THE-PRODUCT-BRANCH-FIX/.
2026-12-26 23:57 UTC: B1, B2, M1, M2 pushed (tip 83930c2410). Next M3: viewer check with switch off, frames + FoD messages logged both ends, this tip vs base 1a5f52324; rows to docs/queue/LIST-IN-THE-PRODUCT-BRANCH-FIX/ on the ledger.
2026-12-26 23:56 UTC: B1 24bef4c60, B2 ec92f23c8, M1 e30283e8c, M2 server tests pushed. Next: M2 page mutants (issueFill routing, wanted pruning) in downloader.test.mjs; then M3 viewer trace vs base 1a5f52324.
2026-12-26 23:53 UTC: B1 24bef4c60, B2 ec92f23c8, M1 e30283e8c pushed (dial list=default; test an_older_pages_first_control_message_decodes_under_list_default). Next M2: four mutant tests (opening-ask list, stop during write, issueFill routing, wanted pruning).
2026-12-26 23:50 UTC: B1 24bef4c60, B2 pushed (no list under keepMs>0; test aKeepPresetAsksAsToday, 2 mutants killed). Next M1: dial list=default, server tells only list=1 or list=default under --list-default; test with the base FodMsg.
2026-12-26 23:49 UTC: B1 pushed at 24bef4c60 (Served::Walk ranks; test a_later_lists_head_outranks_what_earlier_lists_began + planner place test, 3 mutants killed). Next B2: no list under keepMs>0 in downloader.js listed()/offer; then M1 dial list=default.
2026-12-26 23:45 UTC: Claimed; on claude/list-in-the-product at 9efbea46d. Doing B1 (Next::Walk carrying want/place, ranked in a band per want), B2 (no list under keepMs>0), M1 (dial list=default; old dials never told), M2, M3 in that order; nothing pushed yet.
2026-12-26 23:43 UTC: claimed. Next: the brief.

## Result

Done. `claude/list-in-the-product` at `13df05f20d`, draft PR 1039 (into `claude/release-next`) updated; switch still off; not merged.
B1 `24bef4c60`: walk frames ranked by list, a band per list above every earlier one's, place inside; asks above, fill below; WIRE.md corrected. Test mutated (asks' rank restored: fails).
B2 `ec92f23c8`: chose "no list under a preset with keepMs > 0" (simplest; the keep part is fetched and timed by runs, a list has none); said in WIRE.md and presets.js; test, 2 mutants.
M1 `e30283e8c`: `list` only to a dial offering it: `list=1`, or `list=default` under `--list-default`; older pages never told. Test decodes the first control message with the base's FodMsg, mutated.
M2: a test per surviving mutant (opening-ask path, stop during write via a delaying relay, issueFill routing, wanted pruning), all 4 killed.
M3 (behaviour, not time): viewer check, switch off, base 1a5f52324 vs 83930c241, cine + on-demand x2, interleaved: identical frames and FoD messages both ends; only the dial address gains `&list=default`. Rows: docs/queue/LIST-IN-THE-PRODUCT-BRANCH-FIX/switch-off-trace/.
Also: m1, m2 fixed; an empty want at the server's word (seen in the list-on trace) removed `dac7d3784`, mutated; m3 (1 ms wake) left to the gathering row.
Lines (non-blank, 9efbea46d..tip): product +83/-46, tests +206/-23, docs +17/-10.
Checked: series-server 220, lab-levers 245, telemetry 226, fod 8; 42 node tests; TS tests, tsc, pin; comment budget; links (base's 3); patch check; line doc 12 288 B. gate.sh stops at prerequisites (no WASM pkg); CI does not run into this base.
Fixtures/limits: the gate's 3-frame 16-bit grey HTJ2K series, headless Chromium, TS client, loopback; no WASM client, WebSocket, loss, phone or timing.
For the review: whether LIST-UNDER-CUBIC's cells (run on 9efbea46d, the asks' rank) need a rerun on this tip.
For the owner, in plain words: the reviewer found the list could make the newest request wait behind older ones and that the "keep more on this device" settings silently kept nothing with it on; both are fixed (newest request now first; those settings simply don't use the list). Older pages can no longer be confused by the new server, and with the switch off the browser and server exchange exactly what they did before. The list is still off; adopting it remains your call.
