# PHONE-SWITCH-FRAMES-OWED-FIX-3-REVIEW: findings

Blind review (this session wrote none of the work), 2026-12-25, of `claude/phone-switch-frames-owed` `670823ab1` (draft PR
827 into `claude/release-v0`) against PHONE-SWITCH-FRAMES-OWED-FIX-3's brief and PHONE-SWITCH-FRAMES-OWED-FIX-2-REVIEW's
B1, M1, m1 to m3. Read: `lab/phone/viewer_cells.py` (`losing`, `run_open`, `keep_loss`, `void`, `failed_after_loss`,
`counted`, `owed_rule`, `owed_enough`, the run's loop and its stops), the tests, `client/viewer/viewer.js` (the report
button), `client/viewer/telemetry.js` (`reportOf`), `client/view/view.js` (`#call`, `#end`), `client/view/view-worker.js`
(`CALLS`), `client/view/controller.js` (`telemetry`), `client/view/clock.js`, `client/transport/consumer.js` and
`downloader.js` (the `telemetry` answer), the page `docs/client/evidence/frames-owed-at-a-network-loss.md` §2–4 and §7,
the emulator's run-4 and run-5 rows. Labels: *stated*, *measured* (rerun here, this container), *derived*, *theory*.
Nothing run on a phone or an emulator.

## Answer to the attack

**Can an open that saw the loss still leave the verdict without counting: each one is now counted, but the run's own
stop and the rule's "fewer than 10" turn the worst outcome into no verdict** (B1). *Derived* from `run_open`: every
failure is stamped when it is seen (`failedMs`, the `except` or, for a failure read from the page at the end, the
`setdefault` after the join), on the same clock as the disable's `issuedMs` (`phone_net.host_ms`), so a failure that
happens after the disable is always counted; a failure counted though caused before it is the safe side (page §3). The
open-level paths left: `switch_wifi("disable")` raising leaves no `disable` in `switches`, a miss though Wi-Fi may be
off (the driver's, not the outcome's; m2); an exception outside the caught tuple, or `browser.state()` raising in the
`finally`, writes no row and ends the run (it is not dropped quietly). **But the run is the problem:** the loop stops
after `FAILED_IN_A_ROW = 4` failed opens, counted across both arms, and `owed_rule` then reads "fewer than 10 counted:
no verdict". An outcome that breaks the page in both arms (as a session that cannot be re-dialled would,
*derived*) ends the run after two pairs and reads no verdict, though two counted opens that did
not ride out already put 9 of 10 out of reach (*measured* here on hand-made rows: 3 valid + 2 failed after the loss
reads "3 of 5: fewer than 10 counted: no verdict").

**Can the freshness check void a round by its outcome: no, from the client's code** (*derived*). `view.at` is stamped by
`controller.telemetry()` after the transport's answer, inside the poll (the poll's click comes after its `hostMs[0]`),
and `openMs` when the report is made, before the poll returns; both are `performance.timeOrigin + performance.now()`
(`clock.js`), so a fresh read has `openMs − view.at` under the span whatever the page's load. A stale view needs
`view.telemetry()` to reject: `#call` rejects only on a dead view (`#end`, which emits `failed` and the viewer shows
`error: worker: …`, so the open fails and is counted) or on a throw in `controller.telemetry()` (none found on the loss's
path: `session.link()` catches `getStats`, the consumer's answer never rejects). A hung answer times the poll out at
10 s: a failure, counted. *Measured* from the rows: `openMs − view.at` is at most 8 ms (run 5) and 4 ms (run 4), at
least 20.3 ms inside each of the 1 556 polls' spans; *theory*: the two contexts' `timeOrigin` agree to well under that
on a phone within one open (not measured on one).

## Blocker

**B1. The worst outcome ends the run with no verdict.** `FAILED_IN_A_ROW` (4, either arm) stops the run when the loss
breaks the page in both arms, and `owed_rule` gives a verdict only from 10 counted, though 2 counted opens that did not
ride out already decide *pays the loss* at the page's 10. The rule also reads `rode >= 9 * n / 10` over every counted
open, up to 14 when *on demand* lags on voids (run 5: 4 of 4 *on demand* rounds void), where the page says "at least 9
of 10 counted". *Fix, simplest:* the verdict on the arm's first 10 counted opens in run order; fewer than 10 counted:
*pays the loss* once 2 of them did not ride out, else no verdict; the page's §4 amended in place, dated, before any
counted run; runs 4 and 5 read again. The stop stays (it guards a broken setup). *What it removes:* the threshold that
moves with `n`, and the path by which the worst outcome reads as no verdict.

## Minor

* **m1.** The failure stamped at the end of an open (`row.setdefault("failedMs", …)`, a failure read from the page's
  status, errors or hidden state with no exception) has no test: deleting it survives the suite, and in a run it makes
  `failed_after_loss` raise `KeyError` on the first such cell O row. One test, mutated.
* **m2.** Page §3: a failure of the driver's own after the disable (the `enable` command raising, the phone's events
  unread in `keep_loss`) counts against its arm as the loss's outcome, and a `disable` that raised is a miss; listed by
  failure, safe for *rides out*, but the page should say so.

## Rerun and holding

`lab/phone/viewer_cells_test.py` 73 passed (*measured*, this container). Mutants of the new code redone here, 22, 21
killed: `failed_after_loss`'s `<=` as `<` and as `>=`, its `ok` check dropped; `counted` without the failed; `n` as the
valid only; the unpainted without the failed; the missed with the failed; the old join in the `finally` and in the
`try`; the loss's failure overwriting the open's and not carried; no stamp at the catch; rule 5 as `>=`, without its
`None` check, off, its sign flipped, its span doubled; `owed_enough` by the old rule and at 9; the verdict over the
valid only; the loss not read in `keep_loss`. Survived: the end-of-open stamp deleted (m1). Run 5's `--read`
reproduces `emulator-5/read-failed-opens-counted.txt` byte for byte; run 4's, by §7's script, reproduces
`emulator-4/read-failed-opens-counted.txt` (*measured*). The FIX-2-REVIEW's B1, M1, m1–m3 are each closed as briefed.
Nothing outside the brief changed (cell, tests, page, raw rows, line doc). Gate `--quick --no-browser --parts lab` green on `670823ab1` (165 s; the fetch's rate test and the link profile's
namespace test skipped; log beside this file); CI did not run here. The simpler form:
none found for the code; B1's fix is a line of the rule.

Not merged (the row says so). Fix rows appended: PHONE-SWITCH-FRAMES-OWED-FIX-4 and its review.
