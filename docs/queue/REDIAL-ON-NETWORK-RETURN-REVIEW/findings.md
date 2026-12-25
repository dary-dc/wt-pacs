# REDIAL-ON-NETWORK-RETURN-REVIEW: findings (2026-12-25)

Blind review of `claude/redial-on-network-return` `b93e4618e` (draft PR #869 into `claude/release-v0` `2b7610d05`, its base
and still the target's tip) and of the rerun on `claude/redial-on-network-return-webview` `48921a6f4`. The reviewer wrote none of it.

## Code: plan (1), nothing else

`client/transport/downloader.js`: the two bare `sleep`s after a refused first dial and re-dial become `sleepUnlessNetwork`,
which a `networkChanged()` `moved` event resolves, whatever `cfg.networkChange`. Tries counted as before, no flag, `offline`
wakes nothing (its listener does not call `networkChanged()`). With `change=redial` the wake comes first and `lost()` then
returns at once (no session during `resume()`), so no second dial. A woken wait leaves its timer to resolve a settled promise:
harmless. No simpler form found: the change is one resolver and one call. Comment budget ok.

## Test: fails without the fix, mutants redone (*measured*, this container, Node)

* `downloader.test.mjs` passes on the branch; `cache.test.mjs`, `consumer.test.mjs` too.
* The branch's test on `2b7610d05`'s `downloader.js`: 3 failed (first: next dial 1900 ms after `cellular`; re-dial: not served).
* Mutants, each fails it: the wake dropped (3 failed), `none` counted as a network (2), the re-dial's bare sleep (2), the first
  dial's bare sleep (1).

## The rerun (*measured*, behaviour, the emulator's)

* Prediction pushed at `2fcd8b7b5` 05:47:24 UTC (GitHub's activity log); run 51734662226 created 05:49:14 UTC on
  `48921a6f4`, success. That branch is `claude/webview-fetch-fill-cell` `87936ec45` plus the wake alone (`f08a070a6`, the same
  hunks) and the workflow copied with only its name, branch and concurrency group changed.
* The committed rows equal the run's artifact byte for byte; `handover.py trial`, `summary` and `lab-get-summary` from that
  branch, rerun on the committed rows, reproduce `trial.txt`, `summary.txt`, `summary-fetch.txt` exactly. §5's table recomputed:
  drop `built` 208–290, `redial` 0–249, `recycle` 188–253, fill 0–5 ms; dry run 5's columns recomputed from its rows too.
* All 22 refused dials in the rows failed 0.9–6.8 ms after they started, none saw a network arrive meanwhile, and the next dial
  came 0–2 ms after the page's `cellular`.
* Fixtures: one GitHub Linux runner's Android 36 emulator, WebView 162.0.8232.0, the app shell probe, 8 rounds × 4 arms; the
  run's `resume()` waits a flat `redialMs` (the cell's branch), not `release-v0`'s `redialMs` less the dial's age: the wake ends
  either alike. No time here is a phone's.

## Minors (none blocks; wording ones gathered by the file's last row)

* **m1, the 407 ms "at the return".** It is not the return: round 3's `change=redial` re-dial at the return is ready 24 ms after
  `wifi` and frame 24 lands 126 ms after it, as in round 5. The gap is frames 39→40, 20.5 s after the return switch (frame 40
  asked on time, 418 ms in flight), counted because `trial`'s return window runs to the try's end. §5's "not explained" should
  say so. Nothing to fix in the product; the window is the lab's, and no verdict reads the return column.
* **m2, a network that arrives while a dial is in flight** (*theory*): if that dial then fails, its wait is not woken. Not seen
  (0 of 22; refused dials last under 7 ms here). Nothing done: the simplest guard is one more piece of state for a case not
  observed; a phone run that shows it is the trigger.
* **m3, wording.** `docs/transport/design.md`'s line says "0.2–0.3 s"; `change=redial` measured 0–249 ms.
* **m4, line doc.** `docs/lines/transport.md`'s #869 row says "draft, review next": now reviewed, no blocker.

ready to merge: claude/redial-on-network-return, b93e4618e
