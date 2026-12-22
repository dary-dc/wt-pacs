state: done
started: 2026-12-22 20:26 UTC
heartbeat: 2026-12-22 21:14 UTC
by: mvfNaKFV
outputs: claude/openjph-c-abi, 4ea11248f, draft PR 669

## Resume

2026-12-22 21:10 UTC: Results pushed (run 2: 12060/12060 exact; open -13.9 KB gz; 2 of 12 cells slower beyond A/A -> not adopted as is). Waiting on run 2's gate job. Next: line doc codecs.md PR row, draft PR into claude/release-v0, ledger done.
2026-12-22 21:00 UTC: Run 2 CI 51166697996 at dc3f8878c in progress (gate past check_links, bench running). Next: rows-frame artifact -> lab/decode-bench/c-abi/raw, summary.mjs, Results, line doc, draft PR into claude/release-v0.
2026-12-22 20:51 UTC: Run 1 (51163357174) not counted: htj2k.js read M.HEAPU8 before the call that grows the heap; fixed + test (mutant killed) at dc3f8878c. Run 2 = CI 51166697996 (gate + frame bench). Next: wait, download rows-frame to lab/decode-bench/c-abi/raw, summary.mjs with ojph-par-3.1.74 names, write Results, PR draft into claude/release-v0.
2026-12-22 20:39 UTC: Open counts done (64d50aed2): cold HTJ2K open 174.6 -> 160.7 KB gz (-13.9), raw 542.6 -> 492.6 KB; glue 14 645 -> 5 174 gz. Waiting on CI run 51163357174 (gate + frame bench). Next: download rows-frame artifact, summary.mjs, results into docs/decode/evidence/htj2k-binding.md.
2026-12-22 20:35 UTC: Page ba4ed5242 (predictions) and workflow d03e1d773 pushed together; CI run 51163357174 (gate in full + interleaved frame run). Next: open-counts.mjs locally (claude/waste-open's script) on parent and fix; then read the run: gh api repos/dary-dc/wt-pacs/actions/runs/51163357174/jobs; rows artifact rows-frame -> lab/decode-bench/c-abi/raw; summary.mjs --ref par --arms parA,cabi --bar 1 --aa parA.
2026-12-22 20:33 UTC: Code pushed (C ABI, htj2k.js, built bytes from a local inside.sh run: openjph.js 16 869 B / 5 152 gz-9, wasm 246 943 B). Node decode tests pass. Next: gate --quick, contract browser rig, the page with predictions, a CI workflow for the rebuild and the interleaved run.
2026-12-22 20:30 UTC: Branch claude/openjph-c-abi at release-v0 524e57ed0. A local run of inside.sh (no docker; emscripten 3.1.74 from the pinned tarball) reproduces the committed manifest bit for bit. Next: the C ABI in htj2k_decoder.cpp, htj2k.js speaking both, the glue's size measured locally.
2026-12-22 20:26 UTC: claimed. Next: the brief.

## Result

Done; not adopted as is, by the page's own pre-registered rule. claude/openjph-c-abi 4ea11248f, draft PR 669 into claude/release-v0 (not merged).
Built: htj2k_decoder.cpp on extern "C" exports, --bind dropped, htj2k.js calling them (the package's embind path kept for the contract rig). Bytes from inside.sh at the pins; CI's full gate (run 51166697996, at dc3f8878c) rebuilt them identical and is green.
Page docs/decode/evidence/htj2k-binding.md pushed at ba4ed5242 before the counted run. Run 1 (51163357174) not counted: an htj2k.js bug (the heap view read before the call that grows it); fixed, with a test over a growing stand-in (mutant killed).
Measured: 12 060/12 060 frames exact, the sample mutant 0/201. Glue 55 574 -> 16 869 B (14.5 -> 5.2 KB gz). A cold HTJ2K open 174.6 -> 160.7 KB gz (open-counts.mjs at f70997681, TS client, grey-16 x24, this container).
Decode time a frame, interleaved with an A/A arm (one 4-vCPU ubuntu-24.04 runner, Chromium 141, six sets at 1x and 4x, 10 rounds): 9 cells within A/A, one faster (g512 1x, x0.994), two slower beyond it (dbt12_ea1141 1x x1.009; ffdm_a 4x x1.025). The rule said any slower cell means not adopted as is.
Not changed: five lab tools call embind on the product build directly; named on the page. Each stays valid at its own commit and would fail loudly on this tree.
Owner: take the 14 KB gz off every first HTJ2K visit now (two cells 1-2.5 % slower, plausibly chance across 12 tests), or ask for a second pre-registered run on those two cells first.
