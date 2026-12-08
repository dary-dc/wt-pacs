state: done
started: 2026-12-08 19:26 UTC
heartbeat: 2026-12-08 19:48 UTC
by: cbuuhak3
outputs: findings in this file; nothing built, nothing pushed to the reviewed branch
## Resume
Done. No blocker: claude/v0-test-gaps-client-2 at a12cca33a is ready for the next gather into claude/release-v0
(its docs/lines/release.md line conflicts with the tip, m1). Nothing owed by this row.

## Result

Read: claude/v0-test-gaps-client-2 at a12cca33a against its base claude/release-v0 4c45b8e42 (5 files, +47 −11: four tests,
the stale-port header, the line doc). Each claim re-run independently, with my own runner applying spec.json's replacements.

| claim | re-run | verdict |
| --- | --- | --- |
| the four tests pass unmutated | fullscreen, controller, view tests rc 0; stale-port 2/2 ok, 3 runs; controller 5 runs, no flake | holds |
| J2, J3, J4, J5 survive on 4c45b8e42 | all four rc 0 there (*measured*) | holds |
| each is killed on the branch | J2 (F8), J3 (SP4), J4 (C8), J5 (VW3) all rc 1 (*measured*) | holds |
| J1 equivalent in contract | j1.mjs re-run: 48 cells, pixels identical in all; the 15 range differences are all at values above 2^bits − 1 | holds |
| a failed connect leaves its downloader | viewer.js's connect catch calls fail() and rethrows, never dialled.downloader.terminate(); stale-port prints "downloaders left 1" | holds |
| gate --quick green | GATE OK in 606 s, 22 skips (docker, nginx, fetched stacks, the ingest build, GL, cargo-audit) | holds |

Findings, none a blocker:
* m1: docs/lines/release.md conflicts with claude/release-v0's tip 4c07d34da (RELEASE-V0-GATHER-3's entry on the same one-line
  paragraph); the only conflicting file, resolved at the gather by keeping both entries.
* m2: the leak the row found (a dial whose connect fails keeps its downloader worker) is real and has no row. One line in
  viewer.js's catch; stale-port's second case then flips its "stopped" flag to true and becomes its test. Not queued here
  (no blocker); for the coordinator.
* n1: the full-screen test kills J2 by a TypeError (onclick undefined) rather than by its assertion; still a failure, fine.
* n2: the gate needs wasm-pack, the two fetched decoder files and Python's xxhash, numpy and pydicom in a fresh cloud
  container; none is installed by its prerequisites message in one go (three separate stops). Environment, not this branch.

Fixtures and limits: unit tests with their own fakes; one headless Chromium (Playwright's) for stale-port, no series server;
one cloud VM; no phone, no other browser; the gate --quick with the 22 skips named above.

**For the owner, in plain words.** Another session wrote four small tests that catch four ways the release's client code
could quietly break: the full-screen button not wired, a refused link's background downloader left running, the slice you
look at not fetched lossless first, and a link that cannot work starting anyway. I broke the code those four ways myself, on
the release and on the new branch: the release noticed none, the branch notices all four. The fifth break is truly harmless,
as claimed. The leak it found on the way (a failed connection leaves an idle downloader) is real and one line to fix; it is
not queued yet. Nothing for you to decide.
