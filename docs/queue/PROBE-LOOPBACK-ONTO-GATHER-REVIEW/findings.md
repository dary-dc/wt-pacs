# PROBE-LOOPBACK-ONTO-GATHER-REVIEW: findings

Reviewed 2026-12-23, blind (the reviewed row was written by session `Bqh1rKbC`; this one wrote none of it).
Subject: `claude/release-probe-loopback` `e51f8915c`, draft PR 752 into `claude/release-gather-2` (`9b067f95b`, a fast-forward).
Merge `03bbdaa1e`, parents `9b067f95b` (the release, PR 618's fix) and `9f616db92` (PR 717).

## Each conflict against both parents (`git show --remerge-diff 03bbdaa1e`)

| File | Resolution | Against the release | Against 717 | Holds |
| --- | --- | --- | --- | --- |
| `EchoServer.kt` | 717's `getByName(HOST)` | same address `127.0.0.1`; the release's line comment lives on as `HOST`'s doc | 717's | yes |
| `emulator_run.py` (add/add) | 717's: `tap_middle`, a tap at each button's place, `LINKS_BUTTON`, both builds' timed links | the release's `press` by focus dropped, as the merge message says (it hides the title-bar fault) | 717's | yes; mode 100755 lost (m1) |
| `smoke.mjs` | 717's echo and no-echo links loads, the release's `LINKS.pace` in both | keeps the release's pace (20 either way, now one constant) | 717's | yes |
| `README.md` §Run | both sentences composed: the release's stamp count and half-pace rule, then 717's no-echo load | release's text kept | 717's text kept | yes; "Five loads" right (coop, dip, dip corrupt, links, links no echo) |
| `docs/lines/native.md` | the release's file, the probe entry and the PR row moved to the fix | release's | 717's entry folded | yes; 10 632 bytes |

Not conflicted but changed by the merge: `app-shell-emulator.md` line 122, the "not fixed in the app" claim corrected in place and dated (CLAUDE.md §Docs). Nothing else changed:
`git diff 9b067f95b 03bbdaa1e` touches only `lab/devices/app-shell-probe/`, 717's workflow, the evidence page and the line doc;
`03bbdaa1e..e51f8915c` adds and removes the one-run workflow and adds rows, the evidence section and the line doc only (no code).

## Claims rerun

* Desktop smoke on `e51f8915c`: exit 0, the no-echo load says on the page why the WebSocket did not open (this container, Playwright's Chromium).
* Mutant redone locally: `links.js` `checkWebSocket` keeping the WebSocket in the order when it failed: smoke exit 1 (no-echo load). Restored.
* The `::1` and title-bar mutants: not runnable here (no Android SDK); read from CI run 51365349956 (`e1a5651de`, code identical to the tip):
  `mutant.txt` holds `listensWhereThePageDials` with `<failure ... Connection refused`; title-bar mutant `loads.json`: coop, dip, dip-cleartext-default `timeout`,
  dip-empty-allowlist and url `row`, its taps at `[0,0]` and `[0,126]` (under the bar) against the fixed build's `[0,199]`, `[0,325]`; fixed build 7 of 7 `row`.
  The mutant step removes exactly what the release lacked (the `NoActionBar` theme, `fitsSystemWindows`, the label), so it is the release's layout.
* CI gate: run 51365087495 on `03bbdaa1e` all five jobs green; run 51374700578 on `e51f8915c` parts, deploy, product green. Local `gate.sh --quick --parts lab` on `e51f8915c`: green (`gate.log`; its skips named there: pydicom/FFmpeg rate test, netem namespace test).
* Line-doc size on the branch over `claude/release-gather-2` (a fast-forward): every line doc within 12 288 bytes.

## Blockers

None.

## Minors (no fix row, per the file's rules; for the gathering row)

* m1. `lab/devices/app-shell-probe/emulator_run.py` is 100644 at the merge; the release had 100755 and the file has a shebang. Every caller runs it with `python3`, so nothing breaks.
* m2. `.github/workflows/android-probe-loopback-fix.yml` (717's) rides into the release, triggered only by a push to `claude/probe-loopback-fix`: inert there, while the release's own emulator workflow was "not carried into the release" (`app-shell-emulator.md` line 51). Simpler: drop it and point the README at its commit, as the evidence page does for `4818f8abb`.
* m3. `links.js`'s warning names `127.0.0.1` literally rather than the host of `app.echoUrl` (717's, already reviewed; one constant on each side).

## Simpler form

Looked for: the composition keeps one listener address, one driver and one pace constant; nothing of the release's survives beside 717's equivalent. None simpler found.
