state: started
started: 2026-12-06 08:28 UTC
heartbeat: 2026-12-06 08:47 UTC
by: CPJL59WH
outputs: claude/delete-own-worker 797b8630b (probe 26ca7da89 and a test fix; not merged)
## Resume
Done: 26ca7da89 on claude/delete-own-worker (from claude/release-2026-12-04 abc59e2c7): consumer.js takes its downloader only as `port`
(no `new Worker`, no `worker` option, no onerror, no #watchPage/#triggers); contract rigs, unit tests and 13 lab pages pass a Worker
as `port`; consumer.test.mjs's "a worker that does not load" removed (view.js owns that failure). Before the edit, consumer.test.mjs
failed (TypeError at the first connect without a port; the isolation check). Node tests pass after.
Done since: 797b8630b, the isolation check's fake port fails on the start alone (two mutants killed). Setup done. Was running: gate prerequisites (scratch setup.sh: dockerd, wasm-pack, playwright 1.56.1 symlinks, openjph, xxh3, venv, meson,
transport wasm build, ingest/tools.sh), then `PLAYWRIGHT_BROWSERS_PATH=/root/pwb PYTHON=.venv/bin/python scripts/gate.sh`.
First full gate on 797b8630b FAILED at run_browser.sh: 2 downloader workers outlived their clients (the unknown-codec clause: connect refused before the consumer exists, so nobody ended the rig's Worker). Fixed in the rig (begin() terminates its Worker when connect rejects); dispatch rig green. The second gate failed at settle-check.mjs on the host (Playwright's chromium_headless_shell-1194 path; fixed with symlinks under /root/pwb), everything before it green. Line doc committed. Running now: the third full gate (scratch gate3.log). Next: the gate's result; mutate the rewritten isolation check; the evidence page and docs/lines; result.
## Result
