state: done
started: 2026-12-22 17:25 UTC
heartbeat: 2026-12-22 17:29 UTC
by: 8DnWxNCP
outputs: claude/work-ledger 7d492bac4, docs/queue/AV1-UNUSED-OUT-REVIEW/findings.md; ready to merge claude/av1-unused-out db1f0cf5e (PR 643)

## Plan

Blind review of AV1-UNUSED-OUT (`claude/av1-unused-out` db1f0cf5e, PR 643) by §Reviews; I wrote none of it.
1. Scope: the diff against `claude/release-v0` holds only COMPLEXITY-SUMMARY item 4's two pieces (4:2:0 grey, the spatial-layer walk), no
   other behaviour change; the removed one-off workflow leaves nothing behind; no queue names in `docs/`.
2. Claims rerun: node tests (av1.test.mjs and the rest the gate runs without docker), `git grep` absence of each removed name,
   the line counts; CI's gate run on 29c728e8a read, and whether db1f0cf5e differs from it beyond the workflow's removal.
3. Mutants redone: drop each new refusal (layer, mono_chrome, RGB) and watch a test fail.
4. Simpler form looked for; the left `av1_next`/`av1_layer` decision checked.
Ends "ready to merge: claude/av1-unused-out, <commit>" or fix rows appended to the queue file.

## Resume

2026-12-22 17:28 UTC: 17:55 UTC: node tests 706 ok, 3 mutants caught + 1 survives (dav1d layout<=1, also on base), CI run 51114471114 read (GATE OK, rig mutant caught), merges clean with release-v0 tip. Next: gate here if it can run; findings; append m-notes to AV1-LOSSLESS-TO-LAB brief; done.
2026-12-22 17:26 UTC: 17:40 UTC: diff read (product JS, C left, ingest/lab callers grepped) in /tmp/rv at db1f0cf5e. Next: node tests, mutants, dispatch-rig + docs diff, CI run, merge check with release-v0, findings.
2026-12-22 17:25 UTC: claimed. Next: the brief.

## Result

Done, no blocker. **Ready to merge: `claude/av1-unused-out`, `db1f0cf5e`** (PR 643). Not merged here. It merges cleanly into `claude/release-v0` at `524e57ed0`. Findings: `docs/queue/AV1-UNUSED-OUT-REVIEW/findings.md`.
Scope: only COMPLEXITY-SUMMARY item 4's two pieces (4:2:0 grey, the spatial-layer walk). No product ingest writes either (grepped). The one-off workflow is gone at the tip.
Reran, measured here: `av1.test.mjs` "706 ok" (golden payloads through the committed WASM); `decoder.test.mjs` passes; the absence shown by `git grep` in `client/`. CI run 51114471114 read: GATE OK, only the allowed skip, the rig's layer mutant caught.
Mutants redone: the layer, `mono_chrome` and RGB refusals dropped each fail a test. One survives (m1): dav1d taking layout 1 as grey passes every node test, on the base too.
m2: the native client still reads 4:2:0 grey through `decode.cpp`, and its only test (the grey420 digest) is gone. m3: `lab/av1/decode/grey-path/products.mjs` fails on start.
Action: m1 to m3 are appended to AV1-LOSSLESS-TO-LAB's brief as inputs, since they sit inside its scope. No reader pays for any of them today.
Not run here: `scripts/gate.sh` (no wasm-pack, and a worker installs nothing). Deploy job not run on the branch.
Fixtures: the committed 16×16 probes, the 64×48 golden payloads and the l2g1 scalable set. Node 22 here; the CI rig in headless Chromium. Nothing timed.
For the owner: the removal does what it says and breaks nothing the product serves. Three small loose ends (one missing test, the native client still reading the removed shape, one old lab script) go to the next AV1 row.
