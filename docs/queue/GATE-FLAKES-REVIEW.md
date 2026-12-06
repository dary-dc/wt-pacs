state: done
started: 2026-12-06 07:10 UTC
heartbeat: 2026-12-06 07:52 UTC
by: qWxdzafz
outputs: findings in this file, logs in docs/queue/GATE-FLAKES-REVIEW/; nothing pushed to claude/gate-flakes; not merged; no blocker, so no fix rows
## Result (2026-12-06 07:52 UTC)

Read: `claude/gate-flakes` `972b5fe3b..ffd7ba314` (4 commits, 6 files: four checks and the line doc), by a session that wrote none of it.
Fixtures and limits: one 4-core cloud container, Node 22.23.5, Chromium 1243 headless (SwiftShader), loopback; the gate's 3-frame
grey 16-bit HTJ2K series; "loaded" = three busy shell loops beside. No phone. Every count below *measured* here unless labelled.

**No blocker.**

**Checked and holding.**
1. Clock test: 60 interleaved pairs loaded, parent **20 failed**, fix **0** (`clock-pairs.txt`). Mutants of `client/view/clock.js`
   (`clock-mutants.txt`): tick rounded not floored, the channel ticking 1 ms early, the first timeout timed from t0, the log's tick
   taken from the clock: all killed.
2. Worker-exit check: `run_browser.sh dispatch` on the fix, 15 runs loaded, **0 failed** (`rb-loaded.log`; the parent's 9 of 20 is
   GATE-FLAKES's, not re-run). The wedged clause alone (`only.sh`): `#end` never terminating (M1) fails both the clause
   (`{"downloader":1,"decoder":2}`) and drive_page (3 running); terminating 12 s late (M3, new here) fails the clause. Killed.
   The reasoning holds at the source: `alive()` waits 250 ms for pongs, which a worker in `block()` cannot send, so the old
   4 s poll passed whether or not the worker was ended.
3. Finger check, forced independently (the second tap held 500 ms through CDP, over `TAP_MS` 400): parent **FAIL 50 and FAIL 280**
   ("a finger's scroll changed the picture"), fix **ok** (`finger-forced-review.txt`). The wait does not hide a tap that fails to
   hide the panel: `check.mjs --phones` still asserts "a second tap did not hide the panel" (check.mjs line 311).
4. `--phones` full-screen tap, forced independently (4.7 s wait just before `tap("#full")`): parent **TimeoutError**, fix **ok**
   (`phones-forced-review.txt`). `touchPanel` uses the page's own rule: `panelOn`'s pointerdown restarts the 5 s only when shown.
5. `scripts/gate.sh --quick` on `ffd7ba314`: **GATE OK in 580 s** (`gate-quick-ffd7ba314.txt`; skipped by name: the ingest build,
   lavapipe, Xvfb, nginx, Firefox and the cross-codec arm, the decoders' rebuild). Comment budget ok. No product file touched.

**Minors.**
* m1 (*theory*, not reproduced): the last panel read in `--phones`, "turned with the panel shown", comes after `touchPanel`, a
  viewport turn, `picture()` and `measure()`; if those take over 5 s on a loaded host, the panel hides first, the shape of the
  race fixed at the full-screen tap. A `touchPanel()` after `picture()` would close it. GATE-FLAKES saw 0 of 30 loaded on the fix.
* m2 (before this branch): a mutant setting `#last` to `#last + 1` instead of the frame painted survives both the parent's tests and
  the fix's; a late tick followed by a second tick in the same period would paint that frame twice. Outside this brief.
* m3: `docs/lines/release.md`'s entry says the finger check passed "0 of 40 loaded runs here"; the status file's log has 30 pairs
  (parent and fix, 0 each) and 10 earlier runs, so 40 is the parent's alone. Saying so would keep it exact. The entry also carries
  counts, which `CLAUDE.md` keeps out of a line doc; its pointer to the status file is enough.
* The gate failed twice here first on this container's setup, not the branch: a global playwright 1.56.1 installed by this
  session wants browser build 1194 (fixed with links under `PLAYWRIGHT_BROWSERS_PATH`), and `merge_test.py` needs the venv's xxhash.

**For the owner, in plain words.** GATE-FLAKES fixed five tests that sometimes failed with no bug behind them, and I checked its work
without trusting its numbers. The timing test failed in 20 of 60 runs on a busy machine before the fix and in none after it. The
browser test that hunts for leftover background workers passed 15 of 15 busy runs, and when I broke the product on purpose so it
never stops a stuck worker, the new test still caught it, so the fix did not make the test blind. For the two phone-screen tests
I made the rare timing happen on purpose: the old tests fail, the new ones pass, and the test that a second tap hides the controls
is still there. The whole quick gate passes. Nothing blocks it; three small notes for whoever touches these files next, the most useful
being one more spot in the phone check where the controls could, in theory, hide themselves before the test looks.

## Resume
Done 2026-12-06 07:52 UTC, no blocker; nothing appended. Next for these checks: RELEASE-V0-GATHER carries `claude/gate-flakes`.

Claimed. Next: read claude/gate-flakes (972b5fe3b..ffd7ba314) and docs/queue/GATE-FLAKES/, re-run each fix's check and its mutants
on a busy host, look for blockers; findings here.
2026-12-06 07:12 UTC: read the diff (972b5fe3b..ffd7ba314). Clock test re-run: 60 interleaved pairs loaded (3 busy loops), parent 20 failed, fix 0;
five mutants of clock.js, four killed (R4 survives in parent and fix alike). Building wasm-pack, vendors, transport wasm for the browser rigs.
2026-12-06 07:23 UTC: forced runs re-made here: finger-check's second tap held 500 ms, parent FAIL 50 and 280, fix ok; check.mjs --phones with 4.7 s
before the full-screen tap, parent TimeoutError, fix ok. Running: 15 loaded runs of run_browser.sh dispatch on ffd7ba314 (6 ok so far). Next: mutant M1, gate --quick, findings.
2026-12-06 07:42 UTC: run_browser.sh dispatch on ffd7ba314, 15 loaded runs: 0 failed. Mutants on the wedged clause (only.sh): M1 never terminate and
M3 terminate 12 s late, both killed. Logs in GATE-FLAKES-REVIEW/. Running gate --quick on ffd7ba314 (third try: the first two stopped on
this container's setup, a global playwright without its browser and no xxhash; fixed by PLAYWRIGHT_BROWSERS_PATH links and the venv). Next: findings.
