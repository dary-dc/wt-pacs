state: done
started: 2026-12-02 18:07 UTC
heartbeat: 2026-12-02 18:40 UTC
by: J7MAZ2aM
outputs: claude/simplify-build-view 4cae2577f (merge c01c60cab of eval-release 86f19817d; m1-m4 142f89fe7; line doc 4cae2577f), PR 466 §Fix; rows, mutants, gate and demo-check in docs/queue/SIMPLIFY-BUILD-VIEW-FIX/
## Resume
Done. Not merged (the fix row does not merge). Next: SIMPLIFY-BUILD-VIEW-FIX-REVIEW, by a session that wrote none of PR 466,
its review or this fix (not J7MAZ2aM), merges PR 466 into claude/eval-release by the rule.
## Result
* B1: claude/eval-release 86f19817d merged into the branch (c01c60cab), 16 conflicts resolved by redoing C1 over the
  cache (458), re-ask (463), ?client=ws (464), window v0 (468), removals (459, 460); 461 and 462 were not merged then.
  ?window=v0 now needs only the fill; under it the page dials with no want (its order is not the fill's).
* m1: view-worker.test.mjs join test kills dialled/sent mutants. m2: withheld-in-cine in view.test.mjs. m3: lines/client.md
  §One view names 86f19817d and the tag command. m4: glossary cine, cine clock.
* Unit tests ok; 15 mutants killed (mutants.txt); gate --quick OK in 693 s on 142f89fe7 (gate.txt); demo-check.mjs passed
  on dbts_b1-q8-g8 (demo-check.txt; a one-set copy of demo-series.sh, other 22 series not made).
* Timed, 12 rotated rounds (measured; rows.jsonl, summary.txt): B/W fill 1.011 [0.876-1.110], first 1.008, on demand
  0.956 [0.876-1.022], cine 15=15: a tie. B/A fill 1.283 [1.113-1.380], the view choice's cost (W/A the same).
* Fixtures and limits: 200 x one 160x160 16-bit HTJ2K frame, loopback, headless Chromium on SwiftShader, one 4-core
  container; demo-check one series. No GPU, phone, real link, Firefox, AV1 timing, or jump during a fill.
* No owner decision.

For the owner, in plain words: the change that leaves the view worker as the only view had fallen behind the release
(six other changes had touched the same files), so it was rebuilt on top of today's release. It still behaves exactly
like the view worker the phone round measured: in 12 alternating runs its fill, first picture and cine match it
(within about 10 %, measured on the cloud's software GPU). It is slower than the old page view on that software GPU
(about 28 % on the fill), which is the known cost of choosing the worker, already judged a tie on the real phone and
laptop. Two new tests now guard the lines a reviewer found untested, the gate passes, and the demo check passed on the
largest demo volume. A separate review session merges it.
