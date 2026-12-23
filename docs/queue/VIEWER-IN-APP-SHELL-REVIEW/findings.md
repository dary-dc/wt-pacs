# VIEWER-IN-APP-SHELL-REVIEW: findings (in progress)

Reviewed: `claude/viewer-in-app-shell` at `1451d22d2` (PR 716), base `claude/release-v0` `2e57ee97a`. Blind: this session wrote none of it.

## Checked and holding

* **Protocol before the counted runs.** `b2b0bf444` (00:56 UTC) precedes both counted commits (`3426e7a67` 04:12, `e2e6652ac` 06:00). `git diff b2b0bf444 e2e6652ac` on the page touches §The page (Android's origin, marked *Corrected*) and adds setup runs 4 and 5; §The visits and the passes, §Predictions and §Limits are unchanged.
* **The table recomputes.** `verdict.py` on the two counted folders prints the page's table cell for cell; an independent count over the rows agrees (read-backs worst 1 on every Android check, 0 on iOS; cache read 56 on iOS 26.2 and on Android's *again*, 0 on iOS 18.6; isolation false on iOS and stock, true on snapshot). The committed iOS rows are byte-equal to run 51244816959's artifact `viewer-shell-ios`.

## Blockers

**B1. A counted fill that stalled is reported as "no visit timed out" and "fill exact everywhere".** Row iOS 18.6, round 3, visit *again* (`run-51244816959-3426e7a67/ios-rows.jsonl`): `received 51`, `exact 51` of `n 56`, `fillMs null`, status line "received 52 … filling", third read-back `{"error": "never arrived", "i": 55}`: the fill stopped short until the check's deadline (`deadline=300`). The page's §Results says "Every visit wrote its row; no miss, … no visit timed out" and "Every frame of every visit passed its digest"; the line 162 "the page still fills exact" and the row's Result "Fill exact (56/56 by digest) everywhere" do not hold for this visit. The pass it sits under (*second visit from the cache*) is 0 of 3 anyway, so the table does not change, but a fill that stops is a failure the protocol says is "named with its cause", and none is. Beside it (measured, behaviour only, no time is a phone's): the same runtime's round 1 first fill took 48 410 ms where every other iOS fill of this run and of the two iOS setup runs took 2 to 18 s. The run's `relay.log` (artifact `viewer-shell-ios`) holds three `session ended: connection lost: timed out` (the relay's QUIC side) and five WebSocket resets, with no timestamps, so neither can be tied to a visit. Cause not found here.
