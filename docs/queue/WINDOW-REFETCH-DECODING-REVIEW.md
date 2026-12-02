state: done
started: 2026-12-02 16:07 UTC
heartbeat: 2026-12-02 16:28 UTC
by: rPfiPZ6K
outputs: claude/eval-release 0d50cafd5 (PR 471 merged --no-ff), b2fc731b4 (lines/client); findings in docs/queue/WINDOW-REFETCH-DECODING-REVIEW/findings.md here (writing them into PR 471's body was refused by this session's permission check)
## Resume
Done. Owed by someone with permission: copy findings.md into PR 471's body. No fix rows: no blocker.
## Result
* No blocker. PR 471 merged --no-ff into claude/eval-release (0d50cafd5); gate --quick GATE OK in 673 s on the merged
  tree (identical to the PR head c8309c3c7, which held the tip 5d0d454cc), 26 skips by name.
* Mutated: the tip's rule (no held(index)) fails the new test, 16 and 17 twice at 45 ms. Stable: 3 runs at once under
  4 busy cores, 6/6 each. Window, downloader, controller, consumer, cache, view-worker, view tests and budget pass.
* Probed (measured, stand-ins, not committed): a wanted frame read from the cache with its predecessor not kept: the
  predecessor goes out as an ask, which a want move does not end; nothing fails. Theory: a queued wanted frame already
  satisfies the due-decoder clause, so the new clause decides only while decoding or reading.
* Nits: ask()'s local held shadows the module's (one name, two meanings); M6 unobserved (kept; costs bytes, not a
  failure); cells.jsonl lacks the decode time.
* Fixtures/limits: synthetic 1x1 frames, node stand-ins; headless Chromium rigs; one 4-core container; no coded series,
  real link or phone.
* For the owner: the fix stops the viewer re-asking for frames it is already decoding; the test catches the old code,
  the full check passes on the combined code, and it is in the release branch. Three small tidy-ups for later.
