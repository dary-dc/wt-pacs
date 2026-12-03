state: done
started: 2026-12-02 06:26 UTC
heartbeat: 2026-12-02 07:01 UTC
by: 9a7kMBvr
outputs: PR 458 reviewed (findings in its body) and merged --no-ff into claude/eval-release: f4d17359 (merge), 1d341e10
  (review rows lab/cache-build/rows/review-*-1202.tsv, docs/lines/release.md); docs/lines/client.md in the merge
## Resume
Done. Nothing left. No fix row appended (no blocker).
## Result
* **No blocker; merged.** §11.6's one rule, C1-C4 and Amendment 2's (a)-(c) hold in code; all 15 named node mutants
  re-run and killed; merged with PRs 452/454-457 (3 conflicts, named in the merge commit). Gate full on the merged
  tree: OK but nginx (none) and the decoders' docker rebuild (no daemon; decoders untouched), absence checks by hand OK.
* **Timed again** (measured; 200 x the contract's 160x160 16-bit HTJ2K frame, loopback, headless Chromium 158,
  SwiftShader, one 4-vCPU container, CPU-bound): 24 rounds against the parent beside a 16-round A/A: no cell differs
  from the A/A (|z| <= 1.05); §11.15's page fill x1.06 is the rig's own second-arm effect (A/A x1.059). The cache's
  open: 34 ms cold, 5-12 ms warm (measured under load), a fixed cost before the dial.
* OPFS remove-while-iterating (identity change): 0 of 10/200/600 files left, Chromium only.
* Minors in PR 458's body: m1 writes wait for a done after a cancel; m2 pending copies up to the series' coded bytes
  in memory (107 MB dbts_b1 exact, derived); m3 stale provisional marks; m4 the cache keyed by the server's URL;
  m5 no Firefox.
* **Owed to the 12-03 check on a real link**: dbts_a1/b1/c1 at CLEAN and LTE, the gain cells, Firefox, a phone (no DBT volume
  or relay here). WINDOW-V0-BUILD's "PR 458 merged" need is now met.

*For the owner:* the viewer now keeps every slice it downloads, compressed, in the browser's own file area, so a
slice seen once is never asked of the server again. I checked it line by line against the design and your 12-01
answers, broke each test on purpose (all caught it), merged it with the release and ran the full check suite: it
passes. The earlier hint of a 6 % slower fill turned out to be the test rig itself: timing the old viewer against
itself shows the same 6 %. Still to see: the real DBT studies over a slow link and a phone, by 12-03. Note that
slices kept under one server address do not carry over to another.
