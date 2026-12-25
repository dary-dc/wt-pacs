state: done
started: 2026-12-25 00:40 UTC
heartbeat: 2026-12-25 01:11 UTC
by: YjKoAX2q
outputs: claude/exact-own-file-redial 28c873d826, PR 846

## Resume

2026-12-25 00:56 UTC: gate's second run stopped at merge_test.py (no xxhash); ingest venv built per README; gate rerunning with PYTHON=.venv/bin/python, log as before; then done
2026-12-25 00:49 UTC: line doc trimmed under 12 288 (gate's first run failed only that); gate rerunning, log as before; then done
2026-12-25 00:48 UTC: 9d328fd10 pushed; prerequisites built; gate running (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/EXACT-OWN-FILE-REDIAL-TEST/gate.log); then the result and ledger.py done
2026-12-25 00:42 UTC: 9d328fd10 pushed; gate stopped at prerequisites (no WASM build); building README §Prerequisites (wasm-pack, cargo-audit, decoder fetches; Playwright preinstalled), then scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/EXACT-OWN-FILE-REDIAL-TEST/gate.log, then done
2026-12-25 00:41 UTC: 9d328fd10 pushed (test + evidence + line doc, both mutants fail); next: gate --brief to the ledger log, then done
2026-12-25 00:40 UTC: claimed. Next: the brief.

## Result

Done. M1 of EXACT-OWN-FILE-REDIAL-FIX-REVIEW is closed by brief option (a), with no code change. aRedialKeepsTheExactFile now starts its world with a wsUrl and checks that the first dial's WebSocket URL carries exact=.
Mutated (measured, the downloader's Node test world: a fake transport, no browser, no network). The first dial's wsUrl: cfg.wsUrl now fails the new check. keepExact returning url fails all three checks. The source was restored after each mutant.
Option (b) was not needed: the re-dial's existing checks see the same values with the new wsUrl.
The evidence's Tests line in exact-frames-as-further-indexes.md says it. The transport line doc was trimmed to 12 282 bytes, and a scratch merge onto claude/exact-own-file-dial has no line doc over 12 288.
Gate: OK in 825 s on 28c873d826, log docs/queue/EXACT-OWN-FILE-REDIAL-TEST/gate.log. It took two failed runs first: the line doc was over its size, then this container had no ingest Python packages. Prerequisites were built per README §Prerequisites (wasm-pack, cargo-audit, the decoder fetches, the ingest venv). The gate skipped by name what this container lacks: docker, nginx, a GL display, PyYAML and the ingest build. CI did not run.
Outputs: claude/exact-own-file-redial 28c873d826, draft PR 846 into claude/exact-own-file-dial (updated, not merged).
For the owner: the code that makes a phone's first WebSocket connection ask for the exact file was right but untested. A test now fails if that line is broken. Nothing the reader sees changes.
