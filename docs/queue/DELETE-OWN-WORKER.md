state: done
started: 2026-12-06 08:28 UTC
heartbeat: 2026-12-06 09:01 UTC
by: CPJL59WH
outputs: claude/delete-own-worker 7a5c4c600 (probe 26ca7da89, test fix 797b8630b, rig fix 8df99c81e, line doc 7a5c4c600), from claude/release-2026-12-04 abc59e2c7; no PR, not merged; gate log DELETE-OWN-WORKER-gate-7a5c4c600.log here
## Resume
Done 2026-12-06 09:01 UTC. Nothing to resume. API-V0-OPTIONS reads this Result; the owner decides whether the probe is kept.
## Result

The candidate: `V0-INVENTORY.md` section 2, row 3, `DownloaderClient`'s own-Worker mode (`client/transport/consumer.js`).

**Deleted (product, one commit 26ca7da89):** in `consumer.js`, `new Worker(opts.worker ?? downloader.js)` when no `port` is given,
the `worker` option, the consumer's own `onerror` on that Worker, and `#watchPage`/`#triggers` (the page's visibility, pageshow,
freeze and resume forwarded as `check`). `port` is now required. Net -11 product lines (16 out, 5 in); the exported `watchPage`
stays (view.js uses it).

**Why it existed** (derived from the code and `docs/client/evidence/frame-store-owner.md` "What fought the shape"): the consumer was
first the page's, owning its downloader Worker; when the view worker took the frame store, the consumer gained `port` and the page
kept the Worker (`view.js` `#link`: makes it, its `onerror`, its page triggers, `refuseUnstartable` before the start). Since then no
product path reaches the own-Worker branch: `view-worker.js` always passes the page's port.

**What broke** (each a caller of the mode, none product):
1. `client/transport/consumer.test.mjs`, at its first connect without a port (TypeError) and its isolation check, which counted on
   the consumer making a Worker. Fixed: tests pass a fake `port`; the isolation check's port now fails on the `start` alone (two
   mutants killed: the isolation condition dropped, the start never posted). Its "a worker that does not load" test removed: that
   failure is the page's, already tested in `client/view/view.test.mjs` (two checks, "the downloader did not start").
2. The contract rigs (`dispatch-rig.ts`, `downloader-rig.ts`, `ask-during-fill.html`) and `downloader.test.mjs` now make the Worker
   and pass it as `port`. **The full gate then failed** (`run_browser.sh`: "2 workers outlived their closed clients"): the
   unknown-codec clause's `connect` is refused before the consumer exists, so nobody ended the rig's Worker. The own-Worker mode
   carried one real thing: a refusal never left a worker, because the worker was made after the refusal. Fixed in the rig
   (`begin` ends its Worker when `connect` rejects, 8df99c81e); the unfixed state is its mutant, and it failed.
3. 13 lab pages (av1/delivery x3, session-survival, harness x2, htj2k-tiles stage3, downloader-cost, faultbench, devices/visit,
   page-open x3) changed to pass `port: new Worker(...)`; `page-open/first-byte.html`'s bundle and blob rungs pass their worker URL
   the same way. **Not run**: no gate step opens them (lab pages need a server and their own harness); they lose the forwarded page
   triggers, which no lab measurement there names.

**What did not break:** nothing in the product. The view worker's path is unchanged.

**What stays for the callers that hand a Worker, not a port** (not deleted; a second probe if wanted): `#end`'s
`(terminate ?? close)` and the downloader's `consumer ?? globalThis` reply. In the product, `link` always comes first and the port
is closed. Removing them means each rig and lab caller links a channel and ends its own Worker.

**Behaviour** (measured by the gate, not timed): the full `scripts/gate.sh` on 7a5c4c600, GATE OK in 851 s, 60 steps; the viewer's
page check (3/3 frames exact and drawn, wasm client, SwiftShader), the crafted-link check, and the contract 244/244, dispatch over ts
783/783 and over wasm 101/101, downloader 58/58 twice. Skipped by name, because of the host: native painter and window (no lavapipe,
Xvfb), the stacks end to end (fixtures not fetched), the viewer's cross-codec arm and Firefox, the web host's check (no nginx). No
speed run: the change never runs in the product, so there is nothing to time.
Host notes for a rerun: dockerd started by hand; PLAYWRIGHT_BROWSERS_PATH=/root/pwb with chromium-1194 and
chromium_headless_shell-1194/chrome-linux/headless_shell linked onto /opt/pw-browsers/*-1243; PYTHON=.venv/bin/python;
client/transport/wasm/build.sh and ingest/tools.sh before the gate.

**For the owner, in plain words.** The page-side object that talks to the downloader could make its own downloader thread when it
was not given one. The real viewer always gives it one, because the page makes the thread and hands it over through the view
thread, so that branch never runs in the product. Only test rigs, unit tests and lab pages used it. Deleting it removes 11 lines
and one way of starting the downloader; each test and lab page now makes its own thread, one line each. The deletion found one thing
the old path did quietly: when the start is refused (an unknown codec, say), the thread had not been made yet, so nothing leaked.
Now the caller made the thread first and must end it, which the test rig does now. The full gate is green. The proposal (not
the decision): keep the deletion; the evidence is the gate on one host, with the lab pages edited but not run.
