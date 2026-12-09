# Session survival, the kit on the V0 client, loopback, 2026-12-09

The survival kit's check on `claude/release-v0`'s client before the cellular sitting. **Measured**, on the rig below only;
nothing here is a phone's answer.

* Code: `claude/phone-host-cells` `7443966cc`: `claude/release-v0` `4c07d34da` with `claude/device-round-mobile` `d4a2bc21d`
  merged (its `lab/devices/` and `lab/viewer/levers.js`; no file of `client/` or `server/` changed by the merge).
* Browser: Chrome for Testing 158.0.8127.88 (Playwright's), headless, SwiftShader; one 4-core cloud container.
* Series: synthetic, `lab/scripts/gen_htj2k_fixtures.sh g1024` at `FRAMES=50` (1024 x 1024, 16 bits), packed by `pack-series`,
  82 MB, opened whole as the exact delivery: the rig of `../survival-loopback-2026-12-06/README.md`, so the two compare.
* Link: `survival.py loopback`'s own relay, 10 ms each way, 8 Mbit/s each way; the radios off are its blackout.

```bash
CHROME="$CHROMIUM --headless=new --no-sandbox --enable-unsafe-swiftshader" CHROME_FLAGS=--remote-debugging-port=9222 PROFILE=/tmp/p \
  python3 lab/devices/survival.py loopback OUT --series g1024.sbnd --cells O,H1 --runs 1
```

| cell | 2026-12-06, the 12-07 client (`972b5fe3b`) | here, the V0 client |
| --- | --- | --- |
| O, 60 s | give-up at 28.2 s, 40 withheld, the fill never completed | noticed 28 211 ms, back 65 604 ms, **0 withheld, the fill completed** (147.7 s) |
| H1 | noticed ~3.0 s | noticed 3 055 ms, back 4 755 ms, 0 withheld, the fill completed (86.7 s) |

One run a cell. What it shows: the kit runs end to end on the V0 client, and O's 60 s outage no longer withholds frames,
as `c4737b49c` (a view frame lost with the connection is wanted again, never withheld) predicts. `rows.jsonl.gz` holds both
runs whole; `run.txt` the driver's lines. The fixture `fixtures/us_cine_smoke` cannot stand in: its frames are 19-byte stubs.
