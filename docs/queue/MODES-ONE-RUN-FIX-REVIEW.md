state: done
started: 2026-12-06 08:36 UTC
heartbeat: 2026-12-06 08:38 UTC
by: BJMCWuQE
outputs: findings here; claude/modes-one 6d444fa14 read, nothing pushed to it, not merged
## Resume

Done 2026-12-06 08:38 UTC. Nothing to resume. Next: HEAD-FIRST-AGAINST-P and GROUP-HOLD-LOSS-REVIEW as the table orders them. For the next
writer on `claude/modes-one`: `docs/lines/client.md`'s "owed: its re-review" is now done (this file); n1 below is one line of
`one-mode.md`, to fold in with any later edit of the page.

## Result

Blind re-review of `claude/modes-one` `0cc0ff82f..6d444fa14` (`one-mode.md`, `modes.md`, `lines/client.md`; page text only)
against `docs/queue/MODES-ONE-RUN-REVIEW.md`, §6.4 as pre-registered (`f9d5f9be6`) and `lab/modes/summary-1206.txt`,
`summary-1206-h.txt` at `6d444fa14`. Read only: no visit re-run, no gate run (no code, test or lab file changed: the diff
touches three docs). Fixtures as the run's (`dbts_b1-q8-g1`, `-g8`, `usb_cine_long-q8-g8`, `uscine_crc1-q8-g8`; one 4-vCPU
cloud host, software decode, a userspace relay). **No blocker. B1 closed; m1-m5 closed; no row, call or verdict changed.**

* **B1 closed.** Every cell of both tables (F and V against P, LTE, LOSS, CLEAN) checked against the summary's call and ratio
  (*derived*): all 60 entries match the summary; every miss the review listed is in the tables, and none it did not list
  is hidden. The packet ranges (F ×0.50 / ×0.63-0.85 / ×0.96-1.02; V ×0.98-1.25, X ×1.09-3.14) match the medians. The LOSS
  mechanism is labelled as written after its miss, in the verdict and in §What the misses say.
* **m1** `run.mjs:104,125` confirmed: `t0 = start + 37·STEP_MS` plus the hold's `shift`, so T's first step is one 106 ms period
  after R's last slice is shown or capped, every arm alike. **m2** stated (515 frames at 25/s; c2 = frames 250-499; the wrap on
  the short clip only). **m3** HEAD-FIRST-AGAINST-P is in the table (`queue-2026-11-30.md`) with the reason; H's 1 920 ms
  [-2 203, -1 051] matches `summary-1206-h.txt`. **m4** `g8` R CLEAN marked provisional in the page, `modes.md` line 10 and
  §7; H's `g1` RT CLEAN listed (R -371 [-528, -210], 11 fewer passed; T 3 more passed), matching. **m5** `summary.mjs:53` is
  the filter that drops void and failed visits; stated with why no call moves (F ties P on `g8` RT LOSS).
* **n1** (minor, no call moves: predictions decide nothing). The page's V prediction paraphrases §6.4 as "a tie on LTE and on
  LOSS, slower ×1.1-1.2 on CLEAN". §6.4 reads verbatim: "V a tie on R, T and B on LTE and CLEAN's first pass, slower ×1.1-1.2
  on CLEAN (CPU)". Read with R as CLEAN's first pass (§3 line 119: "R3 no help on a first pass from the open"), V's `g1` R
  CLEAN (worse ×1.08) is missed rather than "met in direction", and `g8` R CLEAN (tie) met rather than missed. Fix: quote
  the line and say which reading the table takes, or mark those two cells under both readings.
* **n2** (nit). "Met in direction" (V `g1` R and B on CLEAN, X on CLEAN) is a third grade the legend does not define; one
  clause in the legend would do.

No owner decision is asked.

**For the owner, in plain words.** Before the one-mode run, the plan wrote down what each setting was expected to do; the
first review asked the write-up to say, cell by cell, where those guesses were right and where they were wrong. I checked
every one of those sixty entries against the run's own summary and they are faithful: the lossy-link guesses for on demand
and most of the predicted byte savings and costs were wrong, and the page now says so plainly, and says the explanation for
the lossy link was written after the fact. The other five small corrections are in and match the code. One sentence of the
original guess for the download-ahead option was shortened in a way that hides an ambiguity, which flips how two cells are
graded; it changes no decision, so it is a small note, not a blocker. Nothing was merged.
