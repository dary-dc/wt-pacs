state: done
started: 2026-12-05 21:46 UTC
heartbeat: 2026-12-05 21:50 UTC
by: uMsZRWWr
outputs: findings in PR 495's body (no blocker; not merged); this file. No commit on `claude/exact-failed-blocked`.
## Resume
2026-12-05 21:50 UTC: done. Nothing left for this row.
2026-12-05 21:47 UTC: claimed (first due row in Amendment 21's order: RELEASE-1207-FIX and REVISIT-COST running, the rest wait on
them). (The claim's `by:` was mistyped; this one is the session's.)

## Result

Blind review of `claude/exact-failed-blocked` (`f78e57e6a`, `6f5be29f4`) against `claude/release-2026-12-04` (`abc59e2c7`). **No blocker.**

* **No frame checked `false` reaches the painter on any delivery** (*by reading*): the store's only two entries are `take` ->
  `store.put`, now behind the gate, and `#fetchExact` -> `#hold`, `exact === true` only (unchanged). The decoder sets `false` only
  with a digest and two misses; the downloader's cache keeps only `true`/`unchecked`, so the frame is not kept.
* **A frame checked `true` takes the parent's path**: one comparison more, no field added to any event.
* **Tests**: controller 73/73 on the tip; the new test fails on the parent's controller. All `client/**/*.test.mjs` and
  `lab/viewer/*.test.mjs` pass. Gate not re-run (the author's `--quick` was OK on `6f5be29f4`).
* **Mutants (mine, 12)**: 10 killed. Survivors: m1, the page's mark (`viewer.js` `withheld` reverted) has no test, as the PR says;
  m2, the gate moved after the level picture's check, equivalent for the rule (neither paints).
* Nits: `ARCHITECTURE.md` row 2 names a queue row where row 3 names a PR; a duplicate failed delivery is counted twice. The
  platform's footer dropped from PR 495's body.
* **Fixtures and limits**: node unit tests, 3x2 synthetic frames, one cloud container; no browser; nothing timed (*derived*: one
  comparison on the `true` path).

**In plain words.** A frame known to be wrong can no longer reach the screen: the one place that stores frames for painting turns it
away, and the other place already took only verified frames. Twelve deliberate breakages, ten caught; the two missed are the page's
wording (untested) and a reordering that changes nothing a reader sees. PR 495 can go to the release after with the others.
