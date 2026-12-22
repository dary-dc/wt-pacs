state: done
started: 2026-12-22 20:01 UTC
heartbeat: 2026-12-22 20:05 UTC
by: xA7ox2uG
outputs: docs/queue/DECODER-REPIN-REVIEW/findings.md at f521f0d00; reviewed claude/decoder-repin 0f9e7e204, PR 657; fix rows DECODER-REPIN-FIX, -REVIEW

## Resume

2026-12-22 20:03 UTC: rows recomputed: frame/ask/fill/exactness/misses match the page; found: owner paragraph says nothing faster beyond spread but 3 frame cells resolved faster; ask cell resolved on slow side of A/A. Next: arms sha256, test mutant, sizes, scope
2026-12-22 20:01 UTC: claimed; reviewing claude/decoder-repin 0f9e7e204 (PR 657) by §Reviews: page before run, rows recompute, claims in fixtures, test mutant, scope
2026-12-22 20:01 UTC: claimed. Next: the brief.

## Result

Blind review of claude/decoder-repin at 0f9e7e204 (draft PR 657). The verdict stands: not adopted by P-EMSDK's rule, and the pin stays at 3.1.74.
Checked: the protocol was pushed at 366e1eb0e, before counted run 51143006908 (at 314de397d), and no protocol line changed after the run. The rule is quoted right.
Recomputed from the committed rows with summary.mjs: every frame, cold-ask and fill number, the exactness counts and the misses match the page.
Fixtures: the rows of that run (GitHub ubuntu-24.04, 4 vCPU, Chromium 141, 10 rounds); nothing was timed here.
In all nine jobs the arms' sha256 equal the release's and the branch's manifests, and CI's build reproduces the committed bytes.
The glue test passes, and both mutants are killed: the client not passing wasmBinary, and glues built without it.
The 6.4 KB gzip saving recomputes (-6 436 B). Nothing outside the brief changed.
Not run: scripts/gate.sh. It stops at its prerequisites (no wasm-pack here). comment_budget is ok; check_links shows the same 3 unresolved links as release-v0.
Blocker M1: the owner paragraph says the newer toolchain is "neither faster nor slower beyond its spread", but the page's own table resolves three 1x frame cells as faster (x0.940-0.982).
Also m1 (the resolved cold-ask cell's direction) and nits n1-n5. Fix row DECODER-REPIN-FIX and its review appended; the line doc follows in the fix row, since the branch is not this row's to push.
Not merged: the branch is not the pin. Findings: docs/queue/DECODER-REPIN-REVIEW/findings.md.
Owner: 6.0.11 is never slower and is a few percent faster on three single-frame cells. It does not meet the rule's 8-of-10-rounds bar on any set. Adopting it for the 6 KB size saving alone remains your call.
