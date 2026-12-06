state: done
started: 2026-12-06 04:36 UTC
heartbeat: 2026-12-06 06:39 UTC
by: Xirr4wAC
outputs: claude/gate-flakes ffd7ba314 (from claude/release-2026-12-07 972b5fe3b; fixes e3384e5f4, 0e433c8bc, a47b2f626, line doc ffd7ba314); no PR (the brief names none), not merged; rows, probes and logs in docs/queue/GATE-FLAKES/
## Result (2026-12-06 06:39 UTC)

Fixtures and limits: one 4-core cloud container, Node 22.23.5, Playwright's headless Chromium (SwiftShader), loopback; the gate's
3-frame grey 16-bit HTJ2K series (and a 200-frame copy for --strip); "loaded" = three busy shell loops beside, more threads than
cores. No phone, no product file changed: every fix is in a check. All counts *measured*; causes traced from code and probes.

1. **Clock test** (client/view/clock.test.mjs): parent 3 of 100 failing beside a build, **71 of 200** loaded (clock.txt). Cause:
   the timeout and channel tests read the wall clock twice and assert on the gap. Fix e3384e5f4: performance.now set by hand, exact
   expected values. **0 of 200** loaded. Mutants: 3 killed, 1 equivalent (named in clock.txt).
2. **Worker-exit check** (client/contract/drive_page.cjs): parent **9 of 20** loaded, always the ts dispatch rig. Cause (probes):
   the three clauses that wedge the downloader in a busy loop and close it; terminated mid-script on a busy host, Chromium can keep
   the worker listed 26 s+ while it runs nothing (no ping, no evaluate). Fix 0e433c8bc: only a listed worker that answers counts;
   the wedged clause now pings after its block (its downloader half was vacuous). **0 of 30** loaded (one run exited 2 at 0 s
   before any check, output not kept; one more run added, ok). Mutants M1, M2 killed (worker-exit.txt). Gives up: a leaked worker
   busy forever no longer fails drive_page; the in-rig pings still catch a client that does not end its workers.
3. **check.mjs --strip** (WINDOW-STRIP-FIX-REVIEW M1): **not reproduced**, 0 of 120 loaded (the gate's three arms x 30, and 30 on
   200 frames). That failure was the line moving with the bar; since the phone screen's build the line sits fixed at the bottom
   edge (index.html `body.tap #strip`), *derived*. No change.
4. **--phones' full-screen tap** (FULL-SCREEN-CHECK-FIX-REVIEW M1, theory): 0 of 30 loaded on the parent; **forced** (a 4.7 s
   wait before the tap, phones-forced.mjs): parent times out, fix passes. Fix a47b2f626: touch the panel (restarts its 5 s) before
   reading it, at both places. **0 of 30** loaded on the fix.
5. **finger-check FAIL 50**: interleaved 30 pairs loaded, parent **0 of 30**, fix 0 of 30 (finger-pairs.log): not reproduced
   here. **Forced** (finger-forced.mjs: the second tap held 500 ms, over the page's 400 ms tap limit, then 5 s): parent gives the
   gate's exact message, FAIL 50 and FAIL 280; fix ok. Cause, *derived*: a tap the page does not count leaves the panel over the
   still picture, and it hides by itself 5 s later. Fix a47b2f626: wait for the panel gone before the still picture.
   Not shown: that the natural failure (RELEASE-1204: 3 of 10 loaded) was this mechanism; it is the one found that gives its message.
6. Gate `--quick` **OK in 576 s** on ffd7ba314 (gate-quick-ffd7ba314.txt; skips by name: ingest build, nginx, Firefox, lavapipe).
   None of the five is left non-deterministic by design but item 5, whose cause is shown only forced.

**For the owner, in plain words.** Five checks in the gate sometimes failed with no bug behind them. Two failed often on a busy
machine and are now fixed for certain: a timing test that read the clock twice and expected the machine not to pause in between
(now the test sets the clock itself), and a browser check that counted a background worker the browser had already stopped but
not yet tidied away (now it only counts a worker that still answers). Two are fixed against a cause I could only provoke on
purpose: the phone check pressing full screen just as the controls hid themselves, and the finger check photographing the
picture while the controls were still drawn over it. The fifth no longer happens because the strip's layout changed. The
product's code is untouched; nothing here changes what a reader sees.

## Resume
Done. Next: GATE-FLAKES-REVIEW (another session). Probe scripts here: loop.sh, pairs.sh, clause-probe.sh, drive_probe.cjs,
alive_probe.cjs (copy into client/contract/ to run), phones-forced.mjs and finger-forced.mjs (into client/viewer/).
Claimed. Next: branch claude/gate-flakes from origin/claude/release-2026-12-07; reproduce each named flake with its repeat count
stated first (check.mjs --strip; the full-screen tap; finger-check FAIL 50; the clock test; the worker-exit check), trace, fix, 30 runs each.
2026-12-06 04:41 UTC: clock test done (e3384e5f4, docs/queue/GATE-FLAKES/clock.txt: parent 71/200 loaded, fix 0/200). Prerequisites
building in the session (wasm-pack, vendors, transport wasm, release server). Next: worker-exit check (which rig: find the
793-check runner), then check.mjs --strip, --phones' full-screen tap (M1), finger-check FAIL 50; 30 runs each on the fix.
2026-12-06 04:58 UTC: worker-exit check reproduced: client/contract/run_browser.sh, 20 runs stated first, three busy loops beside: 6 failed of
the first 17 ("1 workers outlived their closed clients: .../downloader.js"). Next: a probe drive page naming which rig's worker
and when it closes; finger-check 0 of 10 so far (loaded); strip and full-screen not yet run.
2026-12-06 05:30 UTC: worker-exit traced and fixed (0e433c8bc, GATE-FLAKES/worker-exit.txt). Running: 30 loaded runs of run_browser.sh on the fix
(scratch loop.sh, copied here). Next: check.mjs --strip, the --phones full-screen tap (M1), finger-check, 30 runs each.
2026-12-06 05:59 UTC: worker-exit fix 0 of 30 loaded (+1 run that exited 2 at 0 s before any check, output not kept; one more run added, ok).
--strip not reproduced (120 runs, strip-parent.log). --phones full-screen M1 not seen in 30 (phones-parent.log), forced by a
4.7 s wait before the tap (phones-forced.mjs): parent times out, fix passes. finger-check FAIL 50 forced (finger-forced.mjs: a
second tap held 500 ms, over TAP_MS, then 5 s): parent FAIL 50 and 280 with the gate's message, fix ok. a47b2f626 pushed.
Running: finger parent/fix interleaved 30 pairs loaded (finger-pairs.log), --phones on the fix 30. Next: result, line doc, gate.
2026-12-06 06:07 UTC: finger pairs 10 of 30 done, no failure in either arm yet; --phones fix 17 of 30, none failed.
2026-12-06 06:24 UTC: finger pairs done: parent 0 of 30, fix 0 of 30 (loaded, interleaved); --phones fix 0 of 30; line doc ffd7ba314. Running scripts/gate.sh --quick on ffd7ba314. Next: the result.
