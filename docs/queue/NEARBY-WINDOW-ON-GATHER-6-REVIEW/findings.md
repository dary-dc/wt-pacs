# NEARBY-WINDOW-ON-GATHER-6-REVIEW: findings

Reviewed `claude/nearby-strip-design` at `d55cf7c38` (PR 799, base `claude/release-v0`), the work of NEARBY-WINDOW-ON-GATHER-6. Blind: this session wrote none of it.
Fixtures and limits: Node v22 in one cloud container; the repository's stand-in transport and decoders, a 50-frame series at g 1 and g 8 (the census) and the
window tests' own series. Behaviour only: nothing here is timed or measured on a browser, link or phone.

## Checks (rerun here)

1. **The merge `d44a54212`.** Redone with git from its two parents: git's own merge differs from the commit only in the three conflicted files. `controller.test.mjs`
   imports the union (`decodedBytes`, `memoryWindow`, `openingWant`, `wantOrder`, `windowOf`); `decodedCount` went because 799 renamed it `windowOf`. design.md's
   *nearby* row keeps both sides word for word (802's re-dial sentence, 799's window-in-frames sentence). `lines/client.md` keeps both sides' rows. Nothing else changed.
2. **Fix (1) `f04c01ae3`.** `issueFill()` moved into the shared `dialling` promise: two lines fewer, no flag; `dialling` is read nowhere else, and `resume` still
   calls `reaskOwed()` after the fill, as before. Undone on `d55cf7c38`, 802's re-dial test fails (frame 24 on the wire 12 times); restored, it passes. Mutant MC (a fill
   issued even with one riding the dial) is killed too. No simpler form found.
3. **Census (2) `c8ce0b9fe`.** Four runs at the tip: 1 153 g 8 split places, nothing else, every run. The old drain (MI) fails with counts that differ from the producing
   row's two runs (g 1 split 2 638 here, 2 385 and 2 335 there): the extra places move from run to run, so they are the harness reading mid-flight, not behaviour.
   The census is a claim about the window once the messages have landed; that is its scope.
4. **Tests.** clock, controller (83/83), depth-cut, presets, view-worker, view (19/19), window (10), cache, consumer, downloader: all pass at `d55cf7c38`.
5. **Mutants** (`mutants.txt`): 799's and 802's reviews' mutants redone independently (MA/MJ no rounding: census 0 places; MB/MK rounding reading up too: 2 857;
   MD want set after the wait; ME no wait on the session; MF want served only at the next want; MC; MI) all killed. MG (= M7b) survives, as reported.
6. **CI.** Run 51567984442 (`gate`) on `d55cf7c38` at `claude/release-nearby-window-on-gather-6`: success, all five jobs. Comment budget ok at the tip.
7. **Line doc.** Merged in a scratch tree onto `claude/release-v0` (`8d8f81d40`, already an ancestor): no conflict; every line doc within 12 288 bytes (client.md 12 276).

## Findings

No blocker, no major.

* **m1 (minor, no action).** The census drain's in-flight loop is pinned by no test (M7b survives). It runs a second turn on about 38 % of the 9 588 drains,
  yet one timer turn gives the same counts. It is kept: it makes the drain wait for what its doc comment says (no message in flight) rather than for a turn count that
  happens to suffice, and it costs the reader, the server and the network nothing (test harness only).

ready to merge: claude/nearby-strip-design, d55cf7c38
