# BBR-START-FOR-RELEASE-REVIEW: findings (2026-12-24)

Blind review of PR 785 (`claude/bbr-start-for-release` 3fb8b6850 into `claude/release-v0` f893d7743) and its run branch
(`claude/bbr-start-for-release-run` a7951c421), by §Reviews of `docs/queue-measure-2026-12-22.md`. The reviewer wrote none of it.

## Measurement

1. **Page before the first counted run** (checked): §1-§4 at 672cece23 (2026-12-24 00:11 UTC) is an ancestor of the
   counted run's commit bda926f58 (00:23); run 51472440463's head is bda926f58, success. After 672cece23 §1-§4 change in one
   pointer only (the reading script's path); §5 is new.
2. **The rows are what the page says** (checked): 40 visits a cell, 10 a kind and arm, every row stamped page 672cece23 and
   Chrome 158.0.8127.88; the order alternates arms by round as §4 says; no failure, every frame exact; busiest core 0.48 at most.
   The workflow builds REL at f893d7743 and FIX at 672cece23, whose server, patch and test files equal PR 785's tip.
3. **Recomputed** (derived, the reviewer's own script over the rows and traces, not `read.py`): late 7/1 and 9/0 of 10;
   F0 medians 468/271 and 517/291 ms; plain fill 816/636 and 1479/1184 ms; sent ÷ needed, all 20 visits, 1.275/1.387× and
   1.369/1.398×; ProbeRtt 20/0 of 20 in both cells; held 0. F0 difference −197 ms, 95 % bootstrap interval −239 to +48
   (the page: the same) and −226 ms, −268 to −188 (the page: −265; resampling order, the verdict unchanged). Drops match the
   page once netem's and tbf's equal counts are taken once. Every number in §5's tables reproduces.
4. **Inside the fixtures** (checked): the verdict, the design's line and the upstream text each name one runner, two cells
   at 40 ms, the first 2 s; the upstream text says the patch is not free in bytes on those cells.
5. **Arm below its best**: none found. Both arms the same features and trace; FIX is the PR's code. The bytes test fails on
   a cost both builds already pay (5 600-7 000 lost packets a visit on a clean shallow queue); BBR-START-UNDER-BOUND, already
   queued by the row, tests the patch under the release's own loss bound, which is the re-check the losing arm is owed.

## Code

6. **Claims rerun** (measured, this container, merge tree 48b786e10): both tests pass; server tests pass with default and
   telemetry features (`gate.log`).
7. **Mutants redone**: quinn-proto without `bbr-clock-at-start` (dropped from `patch_crate.sh`'s list) fails the Startup test
   (`ProbeRtt` at 5 ms); the patch without its `min_rtt.is_zero()` clause fails the window test (`min_rtt` not 40 ms).
8. **Nothing outside the brief**: ten files, the patch, its registration, two tests, the page, the upstream text, one design
   line, the line doc. No lab code on the patch branch.
9. **Simpler form**: looked for. Reading the unset stamp as not expired instead would never enter ProbeRtt (quinn sets the
   stamp only on entering it); the two-line patch is the least that gives the behaviour.

## Blocker

* **B1.** CI's gate on the merge tree (run 51476328867 at 48b786e10) is red in `gate (lab)` alone (parts, deploy, product,
  native green): `cargo test -p cc-classify -p server-telemetry` fails
  `server/telemetry/src/cc_trace.rs:268` `a_batch_writes_the_inner_window_and_mode`, `left: String("Startup")`,
  `right: "ProbeRtt"`. The test asserts the unpatched pause at the first batch (its doc: "quinn's BBR enters ProbeRtt at its
  first batch, before it has an estimate"); with the patch the mode is Startup, which is the patch working. The row's gate ran
  the touched steps only, and this crate's tests are not among the steps it named. Fix row: BBR-START-FOR-RELEASE-FIX, then
  its review.

## Minors (no fix row, §Rules of this file: gathered at the end)

* m1. `docs/transport/design.md`'s new Open line keeps "Theory: … changes nothing after it" beside the measured extra bytes,
  which §5 itself explains as the overshoot starting sooner; the theory clause wants "after the pause, except Startup's
  overshoot starting with more in flight".
* m2. `docs/lines/transport.md` replaces the transport studies' five links with a pointer to the design's T8 to stay under
  12 288 bytes (12 157 on the merge tree): allowed by the size rule, said here so the trim is seen.

## Gate

`gate.sh --quick --no-browser` stops at its prerequisites here (the WASM client is not built; no tool installed); the
steps it would run for these paths were run by hand (comment budget ok; line docs within 12 288; links: 3 unresolved,
all in files this PR does not touch; server tests both features). CI's gate on the merge tree:
`claude/release-bbr-start-for-release` 48b786e10, run 51476328867: red, B1.
