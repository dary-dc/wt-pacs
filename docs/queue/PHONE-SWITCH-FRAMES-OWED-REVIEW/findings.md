# PHONE-SWITCH-FRAMES-OWED-REVIEW: findings

Blind review (this session wrote none of the work), 2026-12-24, of `claude/phone-switch-frames-owed` `eff81710d` (draft PR
827 into `claude/release-v0`, whose tip is in it) against its brief and the brief's two amendments (20:55 and 21:30 in
`docs/queue-measure-2026-12-22.md`). Read: `lab/phone/viewer_cells.py` (`void`, `across_loss`, `AT_*`, `FASTEST_FILL`,
`LOSS_AFTER_RETURN_S`), `client/transport/downloader.js` (`arrivals.owed`), the page
`docs/client/evidence/frames-owed-at-a-network-loss.md` §3, the row's status file. Labels: *stated*, *measured* (rerun
here), *derived*, *theory*. Nothing run on a phone or an emulator.

## Answer to the attack

**Can a round the rule calls valid still have had every wanted frame on the phone at the loss: yes (B1).** The 21:30
amendment says so of the same rule at `dd95330fa` and asks its replacement; `eff81710d` keeps it: `void()` rule 5 still
uses `rate = max(bytes ÷ at, FASTEST_FILL)` with `FASTEST_FILL` 44.2 Mbit/s and the loss at the command's return +
`LOSS_AFTER_RETURN_S` 0.31 s (*stated*, l. 54, 716–717; page §3 rule 5). The amendment: "If this row ends before reading
this, its review holds it as a blocker." The row ended 21:48, after it.

## Blockers

**B1. Rule 5 is an estimate, not a bound, and errs toward valid.** As PHONE-PLAN-NATIVE-FIX-2-REVIEW B1 shows from cell
S's rows: the link's own per-frame rate averaged above 44.2 Mbit/s in four of nine opens (up to 48.0, *derived* there);
0.31 s is one switch under battery saver, not this cell's loss; owed bytes are `linkOwed` × the mean frame arrived, which
counts a partly arrived frame as whole and includes the group's larger first frame (*theory*: overstated, toward valid).
At 48 Mbit/s and a 0.5 s lag, 3.0 MB can land in the gap (*derived*); a round owing less is counted with its frames in.
*Fix:* the 21:30 amendment as written: the round's own loss from Wi-Fi's address removal in the phone's events (the
clock join and its error named), a rate that bounds the link from above (twice the fastest per-frame rate, or the
phone's reported link speed); `LOSS_AFTER_RETURN_S` goes. A simpler form to weigh first (*theory*): with the view polled
(B2), `linkOwed` at the first poll after the loss whose `bytes` has not risen since the last poll before it is what was
owed at the loss, less only bytes already in the phone's socket buffers; then no rate is needed beyond that buffer's
size. *Consequence to state in the page* (*derived*): at 96 Mbit/s over 0.31 s, 3.7 MB lands, about on demand's whole
group, so with a rate bound and a lag that long on demand may give no valid round; the loss's own time decides.

**B2. The 20:55 amendment is not followed.** It replaces the timing and the check "before this row's build": *nearby*'s
disable at the first picture, the view polled about every 100 ms into the row, the void read at Wi-Fi's address
removal, the browser's recovery (first rise of `view.bytes` after the loss) and the margin at the loss in each row.
`eff81710d` reads the view once after the command returns (`readFrom`/`readTo`), fires *nearby* at slice ≥ 1, and
`across_loss` gives no recovery and no margin (*stated*). The page's *pays* outcome therefore has no number
(PHONE-PLAN-NATIVE-FIX-2-REVIEW M1, unchanged). *Fix:* the amendment as written.

## Minor

* **m1.** Mutant `/ rate <= off` → `< off` survives the 60 tests (*measured*); a test at the boundary kills it.
* **m2.** The status file says ten mutants fail a test; re-run here: five of six tried fail (no max, rule 5 off, owed
  0, window, no lag); m1 is the sixth.

## Rerun and holding

`lab/phone/viewer_cells_test.py` 60 passed; `client/viewer/telemetry.test.mjs` and `client/transport/downloader.test.mjs`
17 passed (*measured*, node, this container). `view.linkOwed` (frames in state `wire`) is right as a count of frames asked
whose last byte has not come; frames wanted but not yet asked are not in it, an undercount toward void, which is safe.
The page was pushed (`4a952a94b`) before any run; the two emulator runs are behaviour runs and quote no time; nothing
outside the brief changed in the diff (client field, cell, tests, page, workflow, rows, line doc). `scripts/gate.sh`
not run here (no wasm-pack; not installed by rule).

## Verdict

Not ready to merge: B1 and B2. Fix row PHONE-SWITCH-FRAMES-OWED-FIX and its review appended.
