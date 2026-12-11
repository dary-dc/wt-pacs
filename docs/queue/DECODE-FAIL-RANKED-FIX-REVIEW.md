state: done
started: 2026-12-11 04:47 UTC
heartbeat: 2026-12-11 05:05 UTC
by: ZTsisb8m
outputs: claude/decode-fail-ranked-fix-review 3b929ff61 (from claude/decode-fail-ranked 0a2d2bd86): lab/decode-fail-ranked/rows-fix-review-{on,off}.jsonl, probe.mjs, build-rig.sh; the line note in docs/lines/release.md; findings below. No PR (the brief names none).
## Resume
2026-12-11 05:05 UTC: done, no blocker. Next: RANKED-ADOPT (its needs: this review done with none).
2026-12-11 04:54 UTC: rig built (fixture dbts_b1-q8-g8 23,208,296 bytes, as the row's). Intervention started: ON_TREE=/tmp/claude-0/won OFF_TREE=/tmp/claude-0/fx AF_BIN=/tmp/claude-0/tgt/target/release/series-server DIR=/tmp/claude-0/demo-series RUNS=15 bash /tmp/claude-0/rv2/run.sh (run.sh with OUT to rows-fix-review-{on,off}.jsonl in the review branch's worktree /tmp/claude-0/rb); a resume continues with FIRST= the next round.
2026-12-11 04:50 UTC (stamp corrected: first written as 05:12, not read from the clock): three probes of my own (recycle, re-dials run out, silence with only the kept frame owed) pass on the fix and catch the two surviving mutants. Building the rig in the background: `bash /tmp/claude-0/rv2/build.sh > /tmp/claude-0/rv2/build.log 2>&1` (idempotent; worktrees won = f4590fb47, fx = 0a2d2bd86, tgt = 83d56fb8c + log.patch; fixtures to /tmp/claude-0/demo-series). Then: ON_TREE=/tmp/claude-0/won OFF_TREE=/tmp/claude-0/fx AF_BIN=/tmp/claude-0/tgt/target/release/series-server DIR=/tmp/claude-0/demo-series RUNS=15 with run.sh's OUT to the review's files; a resume continues with FIRST= the next round.
2026-12-11 04:48 UTC (stamp corrected: first written as 04:58, not read from the clock): suite green on 0a2d2bd86 (node 22); eight mutants run (worktree /tmp/claude-0/fx, /tmp/claude-0/rv2/mutate.sh): recycle-without-reask and watch-without-owed survive. Next: the new tests on 6335e5a41's downloader.js exactly, own probes (recycle, re-dials run out), then the relay rig (scripts/demo-series.sh ingest, lab/decode-fail-ranked/run.sh, 15 rounds).
2026-12-11 04:47 UTC: claimed. Next: read the fix (claude/decode-fail-ranked 0a2d2bd86 from 6335e5a41), run the probe and new tests on the fix and their mutants, then the relay intervention (lab/decode-fail-ranked/run.sh, 15 rounds) on the fixed client.

## Findings

**The fix, *read*** (`0a2d2bd86`, `client/transport/downloader.js` `forgetEnded()`): an ended `wire` record that
`waitedOn` keeps gets priority `ask`, so `owedAsks()` counts it; `resume()` and `recycle()` re-ask it through
`reaskOwed()`, `watch()` and `resume()`'s early return count it, and the give-up loop fails every `wire` record. A record
nothing waits on is still deleted. A `cancel` clears every record, so nothing kept outlives its generation.

**The tests on the fix and their mutants, *measured*** (node 22, the suite's stand-in transport and decoders; worktree
of `0a2d2bd86`): the suite passes. Mutants, each on the whole suite:

| mutant | checks failing |
| --- | --- |
| kept but not owed (`continue` in place of the priority) | 4 (the new test, both decoder counts) |
| `6335e5a41`'s `downloader.js` exactly | 4, the same |
| nothing kept (`f4590fb47`'s `downloader.js`, and the edit) | 6 |
| `waitedOn` always true | 4 (m1's test and three of the replaced-want test) |
| `resume()` without `reaskOwed()` | 5 |
| `resume()`'s early return on `wanted` only | 6 |
| the give-up loop not failing `wire` records | 1 |
| `recycle()` without `reaskOwed()` | **0** |
| `watch()` on `wanted` only | **0** |

**Probes of my own** (`lab/decode-fail-ranked/probe.mjs`, the review's scenario: 0, 1, 3 of the run 0-15 land, a jump to
48-55): P1, a recycle after 48 lands, the new session asks 2 and all of 0-15 decode after a scroll back; P2, the session
lost and every re-dial refused, frame 2 is failed by name; P3, every ask served, only the kept 2 owed, the session silent:
the stall resumes and asks 2. All pass on the fix. P1 and P3 fail on `6335e5a41` and `f4590fb47`; P2 passes on
`6335e5a41` (the old ADR sentence held there) and fails on `f4590fb47`. P1 catches `recycle()` without `reaskOwed()`, P3
`watch()` on `wanted` only, P2 the give-up mutant.

**The relay intervention once more, *measured***: `lab/decode-fail-ranked/run.sh` unchanged but its output path, 15
rounds, 04:54-05:05 UTC, the two clients alternating first: without any fix (`f4590fb47`) **13 of 30** visits failed,
each "frame 2 of its group did not decode" (J3 10, J1 3); with this fix (`0a2d2bd86`) **0 of 30**, no other error; one
fixed visit flagged `void` by the relay's self-timing (it decoded). One-sided Fisher p 2.3e-5. Kept medians, read only
(the failing visits leave survivors, J3 only 5 without the fix): J1 jump 934 against 906 ms, J3 1435 against 1659 ms;
nothing is claimed of the fix's price from them.

**Fixtures and limits**: `dbts_b1` (HTJ2K exact) and `dbts_b1-q8-g8` (23,208,296 bytes, the row's size), ingested here by
`scripts/demo-series.sh`'s `ingest()` (`lab/decode-fail-ranked/build-rig.sh`); one form (LONG: 150 ms one way, 50
Mbit/s, 300 ms queue, 0.1 % loss), one arm (AB: `83d56fb8c` + `lab/ranked-deep-cause/log.patch`, `bbr`); the rig's
userspace relay on one 4-vCPU cloud container, headless Chromium via Playwright, software decode. No session was lost or
recycled in these visits, so the relay checks the fix's first half only; the resume and recycle cases rest on the probes.
No phone, no real link, not the lab host. The rate without a fix varies between containers (5, 3 and now 13 of 30).

**No blocker.**

**m1 (minor)**: the ADR says the stall watch counts the kept frame and a recycled session asks it again; no test in the
suite fails when either is broken (the two mutants above; `recycle()` has no test at all, before this fix too). P1 and P3
are ready to become tests.

**n1**: the mutant counts here differ from the fix's status file: kept but not owed 4, not 5; nothing kept 6, not 7.

**n2 (*theory*)**: while the kept frame is owed it also holds `isQuiet()` (so `quiet()`) and `serveKeep()` (the keep part
starts only once nothing is owed), not only the next run; the fix's stated price leaves these out. Bounded the same way,
by one written frame landing.

## Result

1. B1 closed, *measured*: the review's probe passes on the fix and fails on `6335e5a41`; my own probes of a recycle, a
   give-up and a silent stall pass on the fix.
2. The relay intervention re-run on the fixed client: 13 of 30 visits failed without any fix, 0 of 30 with it (p 2.3e-5).
3. No blocker; m1 (recycle and stall untested; probes P1, P3 offered as tests), n1, n2.
4. DECODE-FAIL-RANKED's line is clear for RANKED-ADOPT.

**For the owner, in plain words**: I checked the second fix from the outside. In the unit tests, a frame the viewer was
waiting for is now asked again when the connection is replaced, whether the connection broke, went silent, or was swapped
on purpose; and if no new connection can be made, the viewer is told which frame is missing. On the test link, the old
client failed to show a frame in 13 of 30 visits and the fixed one in none of 30. Two of those cases (the silent
connection and the planned swap) are checked only by small probes I wrote, not yet by the test suite; they should be
added there. Nothing here blocks putting ranked streams into the release.
