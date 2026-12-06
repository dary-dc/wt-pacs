state: started
started: 2026-12-06 13:37 UTC
heartbeat: 2026-12-06 13:39 UTC
by: 3DH8jdjd
outputs: (pending) claude/device-round-mobile
## Resume
Building. Plan: lab/devices/survival.py (driver, beside release_round.py, importing its Phone/Desktop/evaluate/stripped plumbing),
survival-page.js (page half: samples every 250 ms, posts them each second, takes `press`/`stop` from the POST's answer),
survival-view.js (view-worker half: arrivals, refusals, withheld, both clients' stats), a `?survival=` line in lab/viewer/levers.js,
survival_test.py (derived readings) in the gate; dry run against fake_adb.sh. Loopback cells run in a scratch worktree of
claude/release-2026-12-07 972b5fe3b with the kit's lab/ files laid over (the kit branch is behind the release). dbts_b1 is not
in the container: the fixture is a synthetic HTJ2K series (lab/scripts/gen_htj2k_fixtures.sh g1024, 50 frames) behind a
rate-limited link_impair.py relay so the fill outlasts the cut. Nothing pushed on claude/device-round-mobile yet.
## Result
