state: started
started: 2026-12-27 19:54 UTC
heartbeat: 2026-12-27 20:41 UTC
by: YiURehjM
outputs: claude/client-under-its-key e585a3bea5, PR 1075

## Plan

* Decided: written again, not merged. PR 502 (`claude/code-fresh`) is 157 commits on the 12-07 release, which is 2312 commits behind today's `claude/release-v0`; its five keyed commits are the design, rebuilt on today's files.
* Form, simplest first: (a) the build key at image build: the product's scripts name their code relative to themselves; one build step hashes `client/`, writes the two pages naming `/client/<key>/` and an nginx include aliasing that path `expires max`. (b) PR 502's form, `sub_filter` at serve time: needs nginx's sub module in the slim image and a validator fix (its B1). (a) chosen unless the image refuses it; it replaces (b) and today's heuristic freshness of modules.
* Checked: a two-build test on nginx and Chromium, one profile: build 1, open, build 2 (only an import changed), reopen: reads only build 2; mutant: today's headers (no key) reads the mix. Unchanged client: second open asks for no code. nginx is not in this container: the test runs in the gate's browser steps (CI has nginx) and in a row workflow.
* Open tab over a deploy: list every late load (dynamic imports, workers made later, decoders fetched on need, the transport fallback), choose the least that keeps the tab working, test it with a tab open across the second build.
* Measure: `lab/page-open` on the viewer under nginx, three header policies (today, `no-cache` on all, the key) interleaved seeded, cold and warm, RTT 40 and 80 ms; requests, bytes, first picture; bytes of the first open after a deploy. In a workflow on the row's branch (Linux runner, nginx), its page pushed before the first counted run.
* Docs: `docs/client/evidence/stale-client-code.md` (a dated section), `docs/client/design.md`'s line, `deploy/README.md`, the line doc.

## Resume

2026-12-27 20:41 UTC: e585a3bea5: CI deploy job failed on the hosted viewer check (preload paths read with the key); fixed in check-page.js. Waiting on CI again.
2026-12-27 20:32 UTC: PR 1075 open, result drafted in scratch; waiting on CI's gate (run 52167028461). Next: read CI, then ledger done.
2026-12-27 20:29 UTC: draft PR 1075 into claude/release-v0 at 79bdba72bc. Local gate stops at prerequisites (no WASM client build here). Next: read CI's gate on PR 1075, then ledger done.
2026-12-27 20:26 UTC: 80eb1d6df4: measured and written (84 opens, 2 void). Next: line doc, gate --brief to the ledger log, draft PR into claude/release-v0, result.
2026-12-27 20:22 UTC: 7f457117b: harness pushed. Running the counted run: ROWS=lab/page-open/rows/header-policy.jsonl RTTS=40,80 NGINX_ROOT=<scratch nginx> node lab/page-open/header-policy.mjs 5 > header-policy.txt. Then: results into stale-client-code.md, design.md, deploy/README.md, line doc, PR.
2026-12-27 20:09 UTC: 2312a40fa0: docs section with the protocol pushed (cites a0a6c7423). Next: write lab/page-open/header-policy.mjs, run RTTS 40,80, rows to lab/page-open/rows/header-policy.jsonl. series-server and pack-series built in target/debug.
2026-12-27 20:07 UTC: ee1f1c01d5: open-tab case closed by keeping the last build's files (volume client-builds, keep-client.sh at start), tested with five mutants. Next: docs (stale-client-code.md dated section, design.md, deploy/README.md), then the measurement page pushed, then the lab/page-open run.
2026-12-27 20:03 UTC: d7d6d8bdd: the two-build test passes keyed; mutants fail it (today's headers shows page 2 over module 1 and worker 1; key held; expires dropped). Local nginx: the Ubuntu 1.24 package unpacked in the scratchpad (NGINX_ROOT), not installed. Next: the open tab over a deploy — list the late loads, choose, test.
2026-12-27 19:58 UTC: 2a0e8f7f2: relative names, client-key.sh (build-time page rewrite + nginx include), equivalence and web-files checks. Next: run check_equivalence --local with the scratch nginx, then the two-build test deploy/nginx/client-key.test.mjs.
2026-12-27 19:54 UTC: claimed. Next: the brief.

## Result
