# EMULATOR-DATA-OFF-REVIEW: findings

Reviewed 2026-12-22, blind (this session wrote none of the work): `claude/emulator-data-off` at `5630adad8`, draft PR 626 into
`claude/emulator-pilot`, against the row's brief and §Reviews of `docs/queue-measure-2026-12-22.md`. Every count below was
recomputed from the committed rows with short scripts over `handover.jsonl`, `sockets.jsonl`, `watch.jsonl`, `clocks.txt`,
`summary.txt` (the scripts are in this session's transcript; each step is stated so it can be redone).

**Verdict: not ready to merge.** One blocker (B1), in the switch-event-order page's answer to question (2) and its plain-words
line. The data-off re-check and its verdict stand. Fix rows appended: EMULATOR-DATA-OFF-FIX and its review.

## What holds

* **Pre-registered, both pages** (GitHub's activity API for the branch). The data-off section `8a6ee9b45` was pushed at
  13:15:31 and `226ba3bda` at 13:15:39; the workflow commit `e81f54200` at 13:15:42; run 51066923732 created 13:15:45. The
  switch-order page `49a1aaa04` pushed 13:46:26; its workflow commit `e696a266c` 13:46:34; run 51073353299 created 13:46:36.
  Both pages are ancestors of their runs' commits. Run 51073121544 (at `0d33aaf0b`, before the page) is the data-off cell
  re-triggered by a `lab/` push, cancelled before any round, and reported on the page.
* **The rows are what the pages say.** Data-off: 10 rounds, 60 frames each, 0 failed, `died`/`died` in 10 of 10, one counted
  re-dial per switch; `mobile_data_always_on` `0` in all 399 `watch.jsonl` readings; found `1`, set `0`, `0` after; cellular
  `101` in round 0, then `106` to `122` even ids, one a round; 20 "`connection lost: timed out`" in `server.log`. Switch order:
  40 rounds, 20 per arm, 80 switches; the arms' order per round equals `handover.arm_orders([...], 20, 20261222)`;
  `emulator_networks.py order` rerun on the committed rows reproduces `order.jsonl` byte for byte as JSON.
* **(1) recomputes.** `built`: `change` before the open session's `closed` in 20 of 20 each way; Wi-Fi lost all closed by error;
  Wi-Fi back 19 by error, 1 closed by the page (round 2); no `online` in 80 switches. It also holds for a `change` naming the
  new state: at Wi-Fi lost a `change` naming `none` came before `closed` in 20 of 20 (the first `change` still named `wifi` in 18).
* **(2) as pre-registered recomputes:** 17 of 20 (old `CELLULAR` before, new `WIFI` after, ready before the old `closed`).
* **Workflow** as the file's rules ask: new file, push to its own branch only, `permissions: contents: read`, no secret,
  actions pinned by commit. **Code:** 32 lab tests pass; comment budget passes on every changed file. Nothing outside the brief
  changed (the event-order study ran on this branch by the brief's own clause; `design.md` gains one line for (1)).

## B1 (blocker): question (2)'s reading of the 3 misses, the "derived 20 of 20" and the owner line are not what the rows show

The page (results table, row 2 and 3; Answer (2); §For the owner) and the ledger Result say the 3 misses happened because the
first dial "came on a `change` still naming `cellular`", and that "the dial on the first `change` naming `wifi`" left over
Wi-Fi in 20 of 20, so a page should "wait for the notice that names Wi-Fi".

From `handover.jsonl` (recycle arm, the 20 returns): **every** dial after the return, 24 in all, came directly after a `change`
whose `link.type` was `cellular`, never after one naming `wifi`. `observe.js` registers its `change` listener before the
downloader's (`networkChanged` → `startRecycle`, which is `recycling ??= ...`, so a later `change` while a recycle is in flight
dials nothing), and the `dial` row follows that `cellular` `change` in the worker's order every time; the `wifi`-naming
`change` comes after the dial. So 17 of the 20 first dials that **did** leave over Wi-Fi were also dialled on a `cellular`
`change`, and no dial in the run was made on a `wifi` one. What separates the 3 misses is order within the run, not the
event's named type: the 4 earliest return dials (all four rounds with two recycles: 1, 5, 6, 15) were the only ones on a
first, earlier `change`; 3 of those 4 left on `CELLULAR`, 1 (round 5) on `WIFI`; all 20 later dials left on `WIFI`
(*measured*, order only; their runner times are not a phone's and are not quoted as such). The page's own source quote
(`CreateDatagramClientSocket(DatagramSocket::DEFAULT_BIND, target_network_, …)`) points to the same reading: the socket takes
the default network when it is created, which `navigator.connection.type` read at the event does not report.

So: (2) as pre-registered stands at **not shown, 17 of 20**. The derived "20 of 20 on the `change` naming `wifi`" is withdrawn,
and with it "only if the page waits for the notice that names Wi-Fi" in the page and in the owner line; what the rows support
is that a dial made too early after the return can still leave over cellular, and no trigger that avoids it is shown. Answer
(2) also quotes no Chromium source beside it, as the brief's *Checked by* asks.

## Minors (none blocks)

* **m1.** Data-off table, "the order at the return": the claim that the re-dial falls between the last cellular reading and the
  first absent one "in all 10 rounds" depends on how page and watch clocks are paired. Pairing them by `clocks.txt` alone
  (offset emulator − host = −271 ms) puts the re-dial after the first absent reading in rounds 5 and 6 (by 0.2 s and 0.1 s);
  the page's times sit about 0.3 s later for the watch's readings and not for the re-dial. Name the pairing used and say the
  order is inside its error in 2 of 10; the *derived* mechanism (the linger's end) is not changed.
* **m2.** Data-off "check 3, Wi-Fi to mobile ... one re-dial each, 0.3 to 1.3 s": in rounds 3, 4, 7 the first re-dial failed
  (`dial-failed` 3 ms after it) and a second one 1 s later carried the session; `summary.txt`'s `redials` counts resumptions
  only. Say so beside "one re-dial each"; and name the reference instant of "after the command" (the first `dial` row is 0.2 to
  1.0 s after the switch's `at`).
* **m3.** Test gaps, by mutation: using the first socket reading of the run instead of the last before the dial for `before`
  (`earlier[0]` for `earlier[-1]`) passes every test; so does `ready_before_closed` False when the old session never closed.
  A test for each. (`closed_by` read by "`code` not in" survives too, equivalent on these rows.)
* **m4.** The switch-order page says the data-off verdict "is not changed" by `built` round 2's `kept` return, but the data-off
  page, which carries that verdict, does not mention it: one line there, 29 of 30 `built` returns `died` across both runs.

## Plain words for the owner

The emulator re-check is sound: with "mobile data always active" off, the emulator drops the connection at each Wi-Fi switch
just as your phone did, and the page hears "network changed" before the break. One conclusion goes too far: the work says
reconnecting early on Wi-Fi's return works if the page waits for the notice that names Wi-Fi. The recorded data show every
reconnect was started on a notice that still said "cellular", and the three that went over mobile data were simply the
earliest ones. So "connect first, then let go" is not shown yet, and no rule for when to start it is shown either. A short
correction to the page fixes this; no rerun is needed for it.
