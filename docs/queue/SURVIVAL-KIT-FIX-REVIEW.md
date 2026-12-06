state: done
started: 2026-12-06 16:11 UTC
heartbeat: 2026-12-06 16:17 UTC
by: i9d5jkV9
outputs: findings here; SURVIVAL-KIT-FIX-REVIEW/ (mutants.py, mutants.txt, dry-run/run.sh, run.log, rows.jsonl.gz); claude/device-round-mobile d4a2bc21d (docs/lines/client.md); nothing merged, no PR
## Resume
Done 2026-12-06 16:17 UTC. Nothing to resume. SURVIVAL-DEVICE-RUN (local) has this review's need met; S1 below is cheap and best fixed before it.
## Result
1. **No blocker.** B1 of SURVIVAL-KIT-REVIEW is closed: `Run.done` counts a run only when its row is `ok` and, in a cell whose
   trigger is a frame count, `owedAtT0` is true; the fill-end cells (O-press, L-doze, I) are owed nothing.
2. **The rule against the protocol**: matches `survival-device.md` lines 59-60 ("A run counts only if frames were owed at t0 ...
   the run is void and is run again"). The fix's reading beyond the brief, L as a frame-count cell, is right: the protocol's L is
   "screen lock during the fill", "screen off at the 5th frame", and the code's `trigger != 0` follows the cells' table, not a list.
3. **The test** passes (15 OK) and fails on the parent `6e3df3bbb` (1 failure, the new test), *run here*. **Mutants: 5 of 8 killed**
   (`mutants.txt`); survivors in m1, m2.
4. **The dry run takes a void run again** (*run here*): `OUT/rows.jsonl` seeded with a void O run 0 (ok, nothing owed) and a counted
   O run 1; `survival.py phone OUT --series g1024.sbnd --cells O --runs 2` with `ADB=lab/devices/fake_adb.sh` printed "1 runs to go",
   ran O run 0 again (owed True, fill completed, 0 withheld: the fake phone's radios do nothing), and a second call printed "0 runs to
   go". The void row stays in the file beside the new one.
5. **S1 and S2 of SURVIVAL-KIT-REVIEW hold** against `SURVIVAL-KIT-REVIEW/dial-probe.txt` and the code: the dial ended by Chromium at
   4 005-4 033 ms ("Opening handshake failed", `WebTransportError`), 2-27 ms to a port nothing listens on; `resume` sleeps
   `redialMs` after every failure, the fifth included, and `dialMs` doubles only on `DialTimeoutError` (`downloader.js` lines 639-647,
   819 at `972b5fe3b`), so 3 + 5 x (4 + 1) = 28 s is the right derivation. Both corrected in place with the old words struck; O's
   `noticed` labelled the give-up in the README and `read.txt`.

## Should-fix

* **S1, a call ends without saying a void run waits.** A void run is taken again only by the next call of the same command (`main`
  builds `todo` once); the call's line for it reads "owed False" with no "void", and the protocol's commands (`survival-device.md`
  §Run it) say the command "goes on where it stopped", not that it must be run again until "0 runs to go". On the phone the owner
  can stop after one call with void runs uncounted, the cost B1 named. Cheapest: print "void" on the run's line and, at the end,
  "N void: the same command runs them again" (or take the voids again in the same call, capped); one line in §Run it.

## Minor

* m1, the L reading is untested: the mutant that exempts L from the owed rule survives (no L row in the test). One L void row pins it.
* m2, two survivors are equivalent today: dropping the `kind == "run"` check (the driver writes no other kind) and `owedAtT0` None
  as owed (an `ok` row has `t0Page` and samples, so `derived` always sets it).
* m3, `lab/devices/README.md` says "a reader keeps the last ok row of each run"; a void row can be `ok` (O run 0 above), so a run
  voided twice would be read from a void row. "The last counted row" (ok and owed where the cell's trigger is a frame count) is right.
* n1, the README's "an outage withholds frames only when it outlasts about 25 s after detection" (28 s after the cut) overstates the
  bound: the fifth dial starts about 23 s after the cut and ends at 27 s, so the line lies between about 23 and 27 s after the cut,
  where a dial in flight when the link returns may still succeed, as O-10's second did (*derived*). The 0.2 s of 28.2 over 28.0 is
  left unexplained; the silence's measured 3 016 ms and Chromium's throttle holds (quoted in `survival-device.md` item 5) are of
  that order (*derived*, not measured).

## Scope

Blind review: this session wrote none of SURVIVAL-KIT, its fix or its review. Read `claude/device-round-mobile` `6e3df3bbb..782d5dd1f`
whole against `docs/phone-rows/survival-device.md` and `client/transport/downloader.js` at `claude/release-2026-12-07` `972b5fe3b`.
Run here: the driver's suite on the fix and the parent, 8 mutants, `scripts/comment_budget.sh` (ok), the dry run. Rig of the dry
run: one cloud container; a worktree of `claude/release-2026-12-07` `972b5fe3b` with `lab/devices/` and `lab/viewer/levers.js` from
`782d5dd1f` (as SURVIVAL-KIT-REVIEW's The rerun); the release's server built here; `g1024` generated at `FRAMES=50` and packed
(82 006 775 B, the kit's 82 006 814 B less 39 B of metadata formatting); Playwright's Chromium headless as the fake phone's browser;
the relay at 8 Mbit/s; one run. **Limits**: the seeded void row is made up (a real void needs a phone whose fill outruns the
trigger); the fake phone's radios do nothing, so the run tests the driver's planning only, not a cell; no phone; the gate whole not
run (lab Python only changed; its survival step and the comment budget run).

## For the owner, in plain words

I checked the fix that makes the phone survival tool repeat runs that do not count. A run does not count if it failed to start
cleanly, or if the network was cut when nothing was left to load. The fix is right and follows the plan's rule. Its test fails
on the old code and passes on the new. I broke the rule eight ways on purpose and the tests caught five. Two of the three misses
change nothing today. The third is a missing test for the screen-lock case, which the fix handles correctly. I also ran the tool
against the stand-in phone, with one run marked as not counting. The tool took that run again, and a second call found nothing
left to do. The earlier corrections to the cloud notes (the 4-second connection attempts, the 28-second give-up) match the
measurement and the code. One thing to fix before your phone session, and it is cheap. The tool repeats an uncounted run only
the next time you start the same command, and it never tells you to start it again. So you could finish a session believing every
run counted. Limits: a stand-in phone whose radio commands do nothing, one made-up uncounted run, one run, no real phone.
