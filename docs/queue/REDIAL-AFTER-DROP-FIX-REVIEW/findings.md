# REDIAL-AFTER-DROP-FIX-REVIEW: findings (2026-12-23)

Blind (this session wrote none of the work). Read: `claude/redial-after-drop-fix` at `cae9bbf35` (PR 725, draft, into
`claude/viewer-across-drops` at its tip), against the brief and its addendum. Not merged (the row says so).

## What holds

* **Pre-registration before the count.** §4's protocol and predictions were committed at `92a670547` (08:06:17 UTC) and
  are in the tree of the counted run 51282772359 (`cb9df960c`, created 08:06:29 UTC, success). The two earlier runs
  (51279694064 at `a20adafe1`, 51282136975 at `ec39a0f00`) are labelled setup and not counted.
* **The rows are what the page says.** `summary.py rows/counted-fix` and `netlog.py rows/counted-fix`, rerun here,
  reproduce the committed `summary.txt` and `dials.txt` byte for byte. Recomputed from them: fix `removed-3s` painted
  R+1.04/1.10/1.14 s, current R+1.96/2.14/2.15 s; `removed-20s` fix 0.94–1.18, current 0.58–1.00; `none` 0.01–0.02 both;
  no error shown in any of 18 rounds. Gap from a dial Chrome ended for silence to the next dial: fix 0.02–0.11 s (3 s)
  and 0.07–0.33 s (20 s), current 1.05–1.30 s. Re-dials on `removed-20s`: fix 6, current 5, 3 of 3 each. All as the page.
* **The arms.** The `current` page is this tree with `downloader.js` from `e8a4fba8e`, which is the downloader at the
  parent's tip (no `client/` change between them): the arm is the code before the fix, not a weakened one. Arms
  interleaved in one seeded order (1225), a fresh browser a round, one runner.
* **The claim stays in its fixtures**: one macOS runner, loopback alias, Chrome 159, 3 rounds a cell, behaviour and
  times only between the arms; Safari not read (waits on SAFARI-STEPPING-STALL, as the brief says).
* **Code.** `resume()` sleeps `redialMs` minus the failed dial's own time (a negative `setTimeout` is 0); `tries` 5 → 6.
  The four client node tests pass on the branch and on the merge into its target; the new test passed 5 of 5 runs.
  Mutants redone, each caught: the full wait after every failure; no wait; `tries` back to 5 (two budget tests); a
  60 ms floor after a held dial. Comment budget ok. Nothing outside the brief's scope changed in `client/` or `server/`.
* **The simpler form.** One subtraction in the one loop; options (1) and (2) are ruled out on the rows and a sourced
  throttle. Nothing simpler meets the bar.
* **Same-day action.** What stays (the crossing dial's own 4 s timer) has its row, REDIAL-CROSSING-DIAL.

## Blockers

None.

## Minors (no fix row for them alone; for the gathering row)

* **m1** `firstDial()` still sleeps a full `redialMs` after a dial its own `dialMs` ended, against the new rule "tries
  start `redialMs` apart", and it inherits `tries` 6: a first dial that never settles now fails after six tries, one
  `dialMs` (and more, as it lengthens) later than before. Neither is said in `client/README.md` or `ARCHITECTURE.md`.
  A failure path only, not measured; align it or say it.
* **m2** §4 does not reconcile the prior review's B1 (a handshake "reached the server" at R+0.16–0.95 s). The counted
  `server.log` has 9 `handshake: aborted by peer … 25:No recent network activity after 4…` lines, one per cut round
  bar three `removed-20s` current rounds, at R+0.69–1.06 s, each at that round's Chrome timeout close: the server sees
  only the crossing dial's closing packet. One sentence in §4 settles B1's reading.
* **m3** `docs/lines/transport.md` was trimmed to fit (12 286 of 12 288 bytes on the merged tree): the #610 line lost
  "not the real path", a stand-in's limit (§Rules, *The real thing*). Wording only.
* **m4** The new test's `held < 50` ms margin is a wall-clock bound; 5 of 5 here, a loaded runner could flake it.
* **m5** REDIAL-CROSSING-DIAL has no review row of its own appended.

## Not run

`scripts/gate.sh`: stops at its prerequisites here (no `client/transport/wasm/pkg`, no wasm-pack; nothing installed to
change that). On the merge into `claude/viewer-across-drops` (scratch, not pushed): 39 of the gate's 44 node steps pass;
the 5 that fail fail identically on the parent (their builds are missing here). The line-doc size step passes. CI runs
no gate on this branch.

Ready to merge: `claude/redial-after-drop-fix`, `cae9bbf35` (into `claude/viewer-across-drops`).
