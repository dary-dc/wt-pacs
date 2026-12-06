state: started
started: 2026-12-06 13:37 UTC
heartbeat: 2026-12-06 13:57 UTC
by: 3DH8jdjd
outputs: claude/device-round-mobile b3cc55907 (driver, test in the gate, docs); rows pending
## Resume
Pushed: claude/device-round-mobile 960cf17af, lab/devices/survival.py + survival-page.js + survival-view.js, `?survival=` in
lab/viewer/levers.js, release_round.evaluate split into devtools(). Smoke on loopback: H1 1 run, L-10 1 run, both rows sane.
Restarted 2026-12-06 13:57 UTC (the first set was void from run 3: the profile kept the downloader cache between opens; now wipe.html before each open, b3cc55907; first set kept in scratch only) (about an hour): the loopback set O (6), H1 (5), H3 (3), L (6), from a scratch worktree of
claude/release-2026-12-07 972b5fe3b with lab/devices and lab/viewer/levers.js copied from 960cf17af over it; fixture
lab/scripts/gen_htj2k_fixtures.sh g1024 FRAMES=50 packed by pack-series (82 MB), relay 8 Mbit/s each way, 10 ms one way.
Command (CHROME = Playwright's chromium-1243 --headless=new --no-sandbox; CHROME_FLAGS=--remote-debugging-port=9222):
  python3 lab/devices/survival.py loopback OUT --series g1024.sbnd --cells O,H1,H3,L   (rerun on OUT takes the runs not in it)
Done since: survival_test.py in the gate (14 tests, 12 mutants killed), README §The survival driver, §Run it. Next: fake_adb dry run of `phone --series`; rows to
docs/phone-rows/raw/survival-2026-12-06/ with a read; README and survival-device.md §Run it; the result.
## Result
