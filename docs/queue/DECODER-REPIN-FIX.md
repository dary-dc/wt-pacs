state: done
started: 2026-12-22 20:07 UTC
heartbeat: 2026-12-22 20:09 UTC
by: 1LSF3hjS
outputs: claude/decoder-repin, 585c0c96b, draft PR 657

## Resume

2026-12-22 20:09 UTC: 585c0c96b pushed to claude/decoder-repin: page corrected (M1, m1, n1-n3, n5), line doc updated; next: PR 657 body, done
2026-12-22 20:07 UTC: claimed. Next: the brief.

## Result

Done. `claude/decoder-repin` 585c0c96b, draft PR 657 (body updated). The verdict stands: not adopted by P-EMSDK's rule, the pin stays at 3.1.74.
Text only, no run, no code; corrected in place on `docs/decode/evidence/emscripten-6-pin.md`, first wording kept:
M1: the owner paragraph now says three 1× frame cells are faster beyond A/A (931×2124 ×0.982, synthesized 2D ×0.977, full-field ×0.940), short of 8 of 10 rounds, none slower beyond it.
m1: the resolved cold-ask cell (931×2124, 50 Mbit, 1×) sits above delA's trimmed band ×0.944–0.991, which excludes 1.00: the runner's bias, not the toolchain.
n1 stray line removed; n2 the 20 % VOID bar that drops every g512 fill cell (13–26 of 30 void), both readings (strict ×1.020 on 6, round-paired ×1.001 on 10); n3 run 51140787368 named; n5 no queue row name on the page. n4 left as the findings allow.
Checked (derived, from the committed rows of run 51143006908): every band and median above recomputed here; check_links.py 3 unresolved, the same as claude/release-v0. The codecs row does not repeat M1's sentence and is unchanged; the line doc names the correction.
Owner: the newer compiler is never slower, a few percent faster on three of twelve single-frame cells, and 6.4 KB smaller compressed, but it misses the rule's bar on every set; adopting it for size or those cells alone is your call.
