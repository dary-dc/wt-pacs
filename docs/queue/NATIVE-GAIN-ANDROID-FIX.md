state: done
started: 2026-12-25 20:53 UTC
heartbeat: 2026-12-25 22:26 UTC
by: axoaWNuD
outputs: claude/native-gain-android, 527deebdb, PR 890

## Resume

2026-12-25 22:00 UTC: f30e29eaf: link-check fix after gate 51853407950 failed on it; gate 51854204368 running. Next: ledger.py done.
2026-12-25 21:53 UTC: f757e515e: rerun 51848643402 read in (§8), Verdict/Results/plain words corrected, release merged in, line doc 12285 B, PR 890 body updated; the extra native-gain run 51853404498 from the merge push cancelled. Waiting on CI gate 51853407950, then ledger.py done.
2026-12-25 21:42 UTC: 433f3b12b; counted read rerun 51848643402 still running at 30 min; waiting again. Next as before.
2026-12-25 21:12 UTC: 433f3b12b: dry run 51847198336 good (page cut at ask+900, clients +910). Counted read rerun 51848643402 running (8 rounds x 4 arms, seed 20261226). Next: when done, artifact into docs/app/evidence/native-gain-android/counted-rerun-51848643402/, read, results+verdict+plain words corrected in place, line doc, PR 890 body.
2026-12-25 21:00 UTC: dd85ef535; dry run 51847198336 in progress. Gate here stops at the prerequisite step (client/transport/wasm/pkg missing; build.sh needs a download): not run; native_gain_test 15 OK, comment budget ok. Next: read dry run, ROUNDS 8.
2026-12-25 20:59 UTC: dd85ef535 pushed: cutter, reading, tests (15, 9 mutants), §7 pre-registered, dry run ROUNDS 1 on push. Next: read the dry run (gh api actions/runs?branch=claude/native-gain-android), then ROUNDS 8 commit for the counted run, then results into the page.
2026-12-25 20:56 UTC: Taken 20:55. Plan: device-side cutter lab/native-gain/cut.c (both clocks before/after cmd wifi, optional realtime target), used by every arm; page cut at its frame-7 ask+900 via __wtpacsAsks; reader puts stamps on each arm's clock; tests; protocol section; dry run (1 round) then counted (8 rounds, read only) on claude/native-gain-android.
2026-12-25 20:53 UTC: claimed. Next: the brief.

## Result

Done. B1 is closed on `claude/native-gain-android` at `527deebdb` (draft PR 890). Every arm's cut is now one device-side command, `lab/native-gain/cut.c`, which stamps both device clocks just before and after `cmd wifi`. Each arm's stamps go on its own clock: the page's by its `clock` pairs, the client's by its `monotonic_ns`. The page's cut is aimed at its own frame 7's ask + 900 ms. A new void rule drops a read whose cut is more than 50 ms off that place. The reading has 15 tests, including the `longest_gap` start (m1) and the 100 ms band's edge. 9 mutants, all caught. The first run's reading is unchanged byte for byte.
The protocol (§7) was pushed at `dd85ef535`. Then came the dry run 51847198336 and the counted read rerun 51848643402: 8 rounds x 4 arms, seed 20261226, 32 tries, none void. The page's cut landed 899–901 ms after its ask, the clients' 909–911 ms. The fill's rows of 51806019245 stand.
*Measured* (one runner's Android 36 emulator, WebView 162, the switch client as the shell user on rtnetlink, behaviour only, no time is a phone's): at the read's loss, native ties with the page (6 of 8 within 100 ms, median 52 ms shorter). Reconnect and migrate are not decided (medians 76 and 122 ms shorter, 4 of 8 at 100 ms or more). The network was seen 15–31 ms sooner through rtnetlink (medians), which an app would not hear (*theory*). No dead session was kept this time. The Verdict, Results and plain words are corrected in place, with a Retracted/What is true table (§8).
PAGE-DIALS-AT-CHANGE was not done, so there was no fifth arm. `scripts/gate.sh` could not run in this container (it stops at the WASM prerequisite); CI's gate is green on 527deebdb, after two fixes: a link and the runner home in the logs. `claude/release-v0` is merged in and the line doc is trimmed to 12 285 bytes. One extra native-gain run, started by the merge push, was cancelled.
In plain words: once Wi-Fi was cut the same way at the same moment under both, our Rust code's lead over the page at a Wi-Fi loss shrank to about 0.05 s for the plain reconnect, which counts as a tie, and 0.08–0.12 s for the other two, too close to call in eight tries. Part of that lead comes from a signal a real app would not use.
