state: done
started: 2026-12-06 15:49 UTC
heartbeat: 2026-12-06 15:51 UTC
by: ASMRFTyc
outputs: claude/device-round-mobile 8c36c1eb3 (the void rule, its test), 24ac42f9c (S1, S2, the rerun documented), 782d5dd1f (docs/lines/client.md); nothing merged, no PR
## Resume
Done 2026-12-06 15:51 UTC. Nothing to resume. SURVIVAL-KIT-FIX-REVIEW is due (blind; its brief asks for the dry run this row did not do).
## Result
1. **B1 closed.** `Run.done` (`lab/devices/survival.py`) counts a run only when its row is `ok` and, in a cell whose trigger is a
   frame count, `owedAtT0` is true; a void run is taken again by the next invocation. Its row stays in `rows.jsonl`, so a reader keeps
   the last ok row of each run (`lab/devices/README.md`, the driver's line).
2. **One reading beyond the brief's list**: the brief names O, H1, H2, H3, S as frame-count cells; L is one too (trigger: the 5th
   frame) and the protocol's owed rule (`survival-device.md` line 59) is written for every cell, so the code takes `trigger != 0`
   rather than a list, which voids an L run with nothing owed. O-press, L-doze and I (trigger 0, the fill's end) are owed nothing.
   The reviewer checks this reading.
3. **Test**: `test_a_void_run_is_run_again_but_a_run_at_the_fills_end_owes_nothing`, six rows (O not owed, O not ok, H1 trigger never
   came, H3 not owed, O-press and I ok and not owed). It fails on the parent (1 failure). **Mutants, 5 of 5 killed**: the owed
   clause dropped; `ok` dropped; the fill-end exemption dropped; the owed rule extended to I; the owed rule narrowed to O and S.
   The suite: 15 tests OK; `scripts/comment_budget.sh` OK.
4. **S1** (`docs/phone-rows/raw/survival-loopback-2026-12-06/README.md`, corrected in place, the old words struck): the dial does
   not hang, Chromium ends it at 4.0 s (*measured* by the review, `SURVIVAL-KIT-REVIEW/dial-probe.txt`); the 28.2 s give-up is
   3 + 5 x (4 + 1) = 28 s (*derived* from that dial and `downloader.js` `tries: 5`, `redialMs: 1000`); O-10 recovers because its
   second dial, sent at about 8 s, is in flight when the link returns at 10 s (*derived*); the fails-at-once branch's ~8 s give-up
   is *derived*, not run.
5. **S2**: O's `noticed` is labelled the give-up, not the detection, in the README and in a line of `read.txt`; the downloader's
   `lost` is not recorded (that would change the page's half, not asked for a label).
6. **Removes**: the counting of a void row as done, and the README's wrong reason; adds nothing to the product.

## Scope

Python test and mutants only, on one cloud container. **Not run here**: the gate whole (lab Python only changed; its survival test
and the comment budget run), and the dry run with `fake_adb.sh`, which needs the release's server built: the review's brief runs it.

## For the owner, in plain words

The phone survival tool now repeats a test run that does not count. A run does not count when it failed to start cleanly, or
when the network was cut after the slices had already finished loading, so there was nothing left to lose. Before this fix the
tool skipped such runs, and you could spend phone time and come away with fewer usable results than planned. I added a test
for it, then broke the rule five different ways on purpose. The test caught every one. I also corrected the cloud results'
notes. The earlier note said connection attempts "hang" during an outage. In fact the browser gives up on each attempt after
4 seconds. That explains the viewer's 28-second give-up: 3 seconds to notice the silence, then five tries of 4 seconds each
with a 1-second pause after each. I also labelled the "noticed" column for the outage test, which records the give-up rather
than the moment the problem was first detected. Nothing in the viewer itself changed. Limits: tests on made-up rows only; the
tool was not run against a phone or the fake phone here; its review does that.
