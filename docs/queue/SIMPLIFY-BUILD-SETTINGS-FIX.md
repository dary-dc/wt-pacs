state: done
started: 2026-12-03 01:47 UTC
heartbeat: 2026-12-03 02:11 UTC
by: uhzm5cLM
outputs: claude/simplify-build-settings ef564612b (merge c31ff3dd6 of claude/eval-release ca3383225 into claude/simplify-build-settings-merged-2 e58d02492; line doc ef564612b), PR 461 (draft, §Fix in its body); gate, mutants, rows in docs/queue/SIMPLIFY-BUILD-SETTINGS-FIX/
## Resume
Done. Nothing more is owed by this row; SIMPLIFY-BUILD-SETTINGS-FIX-REVIEW reads the resolution and merges by the rule.
(This session first claimed FIXTURES-GLANCE-REVIEW at 01:45 and dropped it unworked: its branch moved inside 20 minutes.)
## Result
* Merged `claude/eval-release` ca3383225 into PR 461 (c31ff3dd6): 14 files conflicted; kept the tip's one view, start
  order, window v0, level series and metrics panel and PR 461's removals; levers refuse both lists (PR 461 §Fix).
* Mutants on the merged tree: 8 of 8 killed (measured; mutants.txt). Full gate: GATE OK in 741 s, decoders rebuilt in
  Docker (gate.txt); skipped by name: ingest builds, lavapipe/Xvfb, stacks end to end, Firefox/cross-codec, nginx.
* Timed vs the tip, 20 ABBA rounds + A/A (measured, rows.jsonl): fill B/A 0.997 [0.952-1.042], first picture 0.965
  [0.897-1.062], on demand 0.987 [0.940-1.026]; A/A as wide. A tie, no slowdown.
* Fixtures and limits: 200 x one 160x160 16-bit HTJ2K frame, loopback, headless Chromium on SwiftShader, one 4-vCPU
  container; no DBT, AV1, level series, link, Firefox or phone. demo-check.mjs not run (no fetched series).
* In plain words: PR 461 removes old experiment switches; it was reviewed clean but never merged, and the release grew
  new features under it. I combined both again, keeping the new features and the removals; the guard tests still
  catch each deliberate break, the whole gate passes, and it is as fast as today's release on the test series. It
  waits only for its review row to merge it. Owner decisions: none.
