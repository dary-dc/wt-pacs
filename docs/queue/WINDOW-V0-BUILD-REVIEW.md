state: done
started: 2026-12-02 10:06 UTC
heartbeat: 2026-12-02 10:25 UTC
by: d3Ypu4ZC
outputs: findings in PR 468's body (§Review); claude/window-v0-build (docs/lines/client.md); rows WINDOW-V0-BUILD-FIX
  and -FIX-REVIEW appended; not merged
## Resume
Done. Next: WINDOW-V0-BUILD-FIX (any session), then WINDOW-V0-BUILD-FIX-REVIEW (a session that is neither j2nngHjf,
d3Ypu4ZC's review is fine to be checked by anyone but the fix's author).
## Result
* **One blocker, not merged.** B1 (measured, node stand-in): where the cache keeps in memory (OPFS refused or full),
  a keep-part frame larger than the room left is dropped silently and asked again on every run (frame 21 asked 19
  times in 30 runs); `room()` compares the mean frame, not the frame, and nothing checks the write kept it (R2's
  letter). Not reached by Friday's fixtures (largest 107 MB < 256 MiB) nor by the default path.
* Not blocking: N1 rule 4's re-ask cannot reach a decoder mid-group (g = 4 probe: fails as "frame 8 of its group did
  not decode" after a wasted fetch); N2 G never updated by g = 1 keep runs; N3 `drop` racing a `store` in flight;
  N4 two default-path edits unlisted (a `cached` message a frame; `store`'s early return); N5 a lost session's keep
  frames unkept for the session.
* Default path unchanged in behaviour (read line by line); mut.sh 21 of 21 killed at 60447c11d; gate --quick green in
  654 s on the PR merged with eval-release 32a70edcf (nginx, ingest, decoders' rebuild skipped); timing medians
  reproduced exactly from the rows.
* Fixtures/limits: node stand-ins (transport, decoders, OPFS); probes from a scratch copy of the test file, not
  committed; no browser run of keep-ahead on a series past its window, no DBT, link, phone or Firefox.
* WINDOW-V0-TIMED (running) is not affected: its fixtures fit 256 MiB and Chromium's OPFS keeps on disk.

*For the owner:* the "download ahead" switch changes nothing when off. When on, if the browser cannot store to disk,
one frame that no longer fits in memory is downloaded again and again; no Friday study is big enough to hit it, but
large studies are a main use case, so a few-line fix and its review come before the merge.
