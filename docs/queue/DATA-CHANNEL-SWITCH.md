state: done
started: 2026-12-23 05:04 UTC
heartbeat: 2026-12-23 05:55 UTC
by: 6SHMt19V
outputs: claude/data-channel-switch 92de2c1c5, PR 713

## Resume

2026-12-23 05:53 UTC: rows pushed 6ba07cc81: datachannel kept 20/20, built died 20/20; next: results and verdict on the page, design.md line, line doc, draft PR, done
2026-12-23 05:42 UTC: workflow run 51254030398 at 486fd6cf3 still in the cell (rounds running); next: its artifact into docs/transport/evidence/data-channel-switch/2026-12-23/
2026-12-23 05:23 UTC: workflow run 51254030398 at 486fd6cf3 in the cell; next: its artifact into docs/transport/evidence/data-channel-switch/2026-12-23/, summary, the page's results
2026-12-23 05:12 UTC: rig pushed 486fd6cf3 (lab/data-channel, handover.py datachannel arm, workflow android-emulator-data-channel); gate --quick cannot run here (no WASM toolchain: prerequisite missing pkg), lab tests and links pass; next: read the workflow run on the branch, its artifact into docs/transport/evidence/data-channel-switch/<date>/
2026-12-23 05:08 UTC: page pushed a6ba864bc on claude/data-channel-switch; next: lab/data-channel (page, peer, signal.py), handover.py --seed and the datachannel arm, the rig files from http3-switch-emulated, the workflow; then the run
2026-12-23 05:04 UTC: claimed. Next: the brief.

## Result

Done. Draft PR 713 (`claude/data-channel-switch` at `92de2c1c5`, into `claude/release-v0`); page pre-registered at `a6ba864bc`, counted run 51254030398 at `486fd6cf3` (the workflow's first, no setup run), rows in `docs/transport/evidence/data-channel-switch/2026-12-23/`.
Fixture: GitHub `ubuntu-24.04`, `android-36` emulator, Chromium 162 page, Google Chrome 158 peer on the runner, data-off (cellular down at every drop), 10 rounds, arms `built` and `datachannel` interleaved by seed 20261223. Behaviour only; no phone's time.
*Measured:* the data channel was `kept` at 10 of 10 drops and 10 of 10 returns, 0 bytes lost, 60 of 60 frames whole each round; WebTransport `died`, one re-dial each, at all 20. ICE never left `connected` (prediction 3's first half refuted); the pair's network type is `unknown` in Chromium's stats.
*Measured, between interleaved arms on one runner only:* the longest wait for a frame across a drop, middle of 10, 1 313 ms on the channel against 14 ms on the re-dial (*theory*: SCTP's resend on the new pair).
Verdict: kept, on this fixture; by the pre-registered decision H earns a cell in the phone's one sitting and a line in `docs/transport/design.md` (added). Limits: signalling over `adb reverse`, not the switched network (favours the channel); one image and build; Safari, iOS, a server's ICE agent not shown.
No fix row: nothing in the product is at fault; the phone cell is the action, for the coordinator to place in the sitting's plan.
Not run here: `scripts/gate.sh --quick` stops at its prerequisites in this container (no WASM client build; `docs/queue/DATA-CHANNEL-SWITCH/gate.log`); the lab tests, comment budget and link check pass; the line doc is 12 266 bytes on the release tip.
For the owner, in plain words: the browser's video-call connection survived every emulated Wi-Fi switch without being rebuilt, where the product's connection was rebuilt each time; it is worth one test on a phone (it matters most for iPhones), though here a frame asked during the switch waited about a second longer on it.
