state: done
started: 2026-12-26 10:13 UTC
heartbeat: 2026-12-26 10:18 UTC
by: PCggQXbj
outputs: claude/work-ledger docs/queue/NATIVE-GAIN-ANDROID-FIX-REVIEW/ (findings, recompute); reviewed claude/native-gain-android 527deebdb, PR 890, not merged

## Plan
Decides: is B1 closed (the Wi-Fi cut the same act on one device clock in every arm) and do the fix's numbers stand.
1. Rows: pull the counted rerun's rows (51848643402) from `claude/native-gain-android` at 527deebdb; check its §7 protocol commit dd85ef535 precedes the run's start.
2. Code: read `lab/native-gain/cut.c`, each arm's driver and the reading; confirm one command stamps both clocks around `cmd wifi` in every arm, and each arm's stamps map to that clock.
3. Recompute every difference (per arm, per round) from the raw rows with my own script, independent of the reading; compare to §8's medians and counts.
4. Rerun the reading's tests; redo three mutants of my own on the placement, void rule and `longest_gap` start.
5. Diff 527deebdb against its parent tip (433f3b12b's base and the release merge) for anything outside the brief.
Ends: no blocker, or blockers with fix rows appended. Not merged.

## Resume

2026-12-26 10:18 UTC: findings pushed (no blocker, m1-m4). Next: ledger.py done.
2026-12-26 10:13 UTC: claimed. Next: the brief.

## Result

Done, no blocker. B1 is closed on `claude/native-gain-android` at `527deebdb` (draft PR 890): `docs/queue/NATIVE-GAIN-ANDROID-FIX-REVIEW/findings.md`.
The cut is one act on one clock in every arm. One device binary (`cut.c`) stamps both device clocks around `cmd wifi`. The client's stamps go on its `CLOCK_MONOTONIC` rows. The page's go on its clock by its `clock` pairs, which agree within 0.1–0.7 ms. The page's cutter sleeps on the device to its target, so adb's delay falls before the stamp.
*Measured*: 64 cuts, all exit 0. Loss placed 899–901 ms after frame 7's ask (page) and 909–911 ms (clients): the 10 ms works against the clients. §7 was pushed at `dd85ef535` (20:59 UTC), before run 51848643402 (21:11 UTC). The plan and the order run match seed 20261226.
Recomputed apart from `native_gain.py` (`recompute.py`, `recompute.out` there): every paired difference is within 1 ms of rounding, with the same medians (−52 / −75.5 / −123 ms), the same counts and the same §1 verdicts (native tie; reconnect, migrate not decided). `read.jsonl` and the first run's reading both reproduce byte for byte. 15 tests pass. 8 mutants of mine: 6 caught, 1 with no effect, and m1/m2 survive.
Minors, for the gathering row:
* m1: `longest_gap`'s `a < end` is untested, and dropping it moves the quoted medians.
* m2: no test that a void try stays unpaired.
* m3: PR 890 conflicts with `claude/release-v0` on `lab/session-survival/page.js` (`721de13b7`). To resolve: keep JUMP, drop RECYCLE.
* m4: wording ("plain reconnect" is the native arm; the failed dial at the close; §7's prediction outcome).
CI gate green on 527deebdb (51855143590). Gate not run here. The line doc is not touched (not this row's branch). Fixtures: one runner's Android 36 emulator, WebView 162, rtnetlink client; behaviour only.
ready to merge: claude/native-gain-android, 527deebdb (m3's conflict resolved at the merge).
In plain words: we checked again how the second test was run, now that Wi-Fi is cut the same way at the same moment for the page and for our Rust code. It was run fairly, and its numbers add up when worked out again from the raw records. Our Rust code is quicker after a Wi-Fi loss by about 0.05 to 0.12 s on this emulator, and it was quicker in all 24 pairings. That is small enough that a reader would hardly notice, and part of it comes from a signal a real app would not use.
