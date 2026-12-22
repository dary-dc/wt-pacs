state: done
started: 2026-12-22 18:29 UTC
heartbeat: 2026-12-22 19:59 UTC
by: 1WhujNCY
outputs: claude/decoder-repin, 0f9e7e204, draft PR 657

## Resume

2026-12-22 19:46 UTC: Gate cannot run here: client/transport/wasm/pkg needs wasm-pack and the wasm32 target, not installed (procedure step 6); gate.yml does not run on PRs into claude/release-*. Decode tests + depth-cut.browser.mjs ok on 6.0.11 locally. Waiting on fill dbt12_c
2026-12-22 19:29 UTC: Rows of 7 of 9 jobs read locally (not yet committed): rule fails on frame and ask (no cell ≥8/10 ≤×0.97), nothing worse beyond A/A, projections gain not reproduced. Waiting on fill dbtproj_ge, dbt12_c of run 51143006908; then commit raw/repin, write Results + verdict on docs/decode/evidence/emscripten-6-pin.md, line doc, ledger done
2026-12-22 19:19 UTC: Counted run 51143006908 on 314de397d: 5 of 9 bench jobs complete with exact frames; waiting on frame, ask (projections..), fill g512/dbtproj_ge/dbt12_c. Next as before: download rows-*, summary.mjs --aa delA
2026-12-22 19:09 UTC: 2f634178d: summary.mjs --aa (its run 51145106107 cancelled, queued, a summary change). Counted run in progress: 51143006908 on 314de397d. Next: when it completes, download each rows-* artifact (gh api repos/dary-dc/wt-pacs/actions/runs/51143006908/artifacts) into lab/decode-bench/emsdk/raw/repin, summary.mjs per measure with --aa delA
2026-12-22 18:59 UTC: 314de397d: page.js onPreview dropped (client refuses it), venv for g512; counted = first run with every job complete. Waiting on decoder-repin run for this commit
2026-12-22 18:49 UTC: fa92dd013: harness fixes (root in delegated scope; congestion bbr). Waiting on the decoder-repin workflow run for this commit; then download rows-* artifacts into lab/decode-bench/emsdk/raw/repin and summarise (summary.mjs --ref del/ojph-del-3.1.74 --arms delA,em6 --bar 0.97)
2026-12-22 18:40 UTC: Draft PR 657 into claude/release-v0. Waiting on workflow run 51138057982 (decoder-repin) on bb9b87f78
2026-12-22 18:36 UTC: 8fb40eb8f: built/ + manifest from CI run 51137388750 (6.0.11; both glues read one .wasm; local decode tests ok; ~6 KB gz smaller). bb9b87f78: repin.sh + bench matrix (frame 1 job, ask 2 jobs, fill 6 jobs). Next: read the decoder-repin workflow run on bb9b87f78 (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/decoder-repin), fix harness failures, download rows-* artifacts into lab/decode-bench/emsdk/raw/repin, summarise with summary.mjs
2026-12-22 18:33 UTC: 366e1eb0e: protocol page docs/decode/evidence/emscripten-6-pin.md pushed before any run. 5f33abe9d: .github/workflows/decoder-repin.yml build job (UPDATE=1 build.sh, artifact 'built'). Next: download artifact, commit built/ + manifest; add bench job (frame, cold ask, fill; arms del, em6, delA)
2026-12-22 18:31 UTC: 2a32c7b04 on claude/decoder-repin: pins.sh 6.0.11, inside.sh INCOMING_MODULE_JS_API with wasmBinary (both glues), wasm-glue.test.mjs one-.wasm test (mutant: wasmBinary dropped from instantiate fails both). Next: page docs (protocol) pushed before any run; CI workflow building the 6.0.11 decoders (no docker daemon here) and the interleaved bench
2026-12-22 18:29 UTC: claimed. Next: the brief.

## Result

Not adopted: emscripten 6.0.11 fails P-EMSDK's rule as written, so the decoders stay on 3.1.74. claude/decoder-repin 0f9e7e204, draft PR 657 into claude/release-v0, not to be merged as the pin.
Built: pins.sh at 6.0.11 with its Node 24.19.0, plus wasmBinary and mainScriptUrlOrBlob in INCOMING_MODULE_JS_API for both glues. CI built it (run 51137388750) and a second CI build of the committed recipe produced identical bytes. New test: each glue reads exactly one .wasm, the one checked against the manifest. It fails when wasmBinary is dropped (mutated) and passes on 6.0.11.
Protocol docs/decode/evidence/emscripten-6-pin.md was pushed at 366e1eb0e, before the first counted run. Arms: del, delA (an A/A copy of del) and em6, interleaved within each job on GitHub ubuntu-24.04 runners (4 vCPU), Chromium 141, 10 rounds.
Sets: g512, dbt12_ea1141, dbt12_c, dbtproj_ge, syn2d_d, and ffdm_a for full-field (ffdm_d can no longer be fetched, as stated on the page).
Counted run: 51143006908. Every frame was exact (12 060 timed, 24 623 through the relay); the --mutate sample run failed 201 of 201. Misses: 9 of 1 440 visits (cgroup EBUSY at 4×) and 79 voided by the relay (78 of them g512 fills). Two earlier runs broke on the harness before any round was counted; both are reported on the page.
Frame: 0.940–1.012, best 7 of 10 rounds at or under 0.97. Cold ask: 0.963–1.053. Fill: 0.987–1.007. Nothing is worse beyond A/A. The projections' earlier gain does not show up here (1.008 at 1×, 0.971 at 4×). The page names the three things that changed since the earlier run.
Harness fix on the branch: total-time/page.js no longer passes onPreview, which the release's client refuses.
Not run: scripts/gate.sh. This container has no wasm-pack and no wasm32 target, and gate.yml does not run on PRs into claude/release-*. The decode tests and depth-cut.browser.mjs pass on the 6.0.11 build.
Nothing else needs fixing: the pin stays where it was, so nothing shipped changes.
Owner: 6.0.11 is not slower beyond the spread anywhere, and its five decoder files are 6.4 KB smaller gzipped. Adopting it for size alone is your call; EMSDKNET's "cells for the owner" now has a second host's cells beside it.
