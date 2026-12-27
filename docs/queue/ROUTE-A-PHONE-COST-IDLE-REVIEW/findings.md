# ROUTE-A-PHONE-COST-IDLE-REVIEW: findings (2026-12-27)

Blind: this session wrote none of the work. Read: the record's correction at `b3c8f71240` (claude/work-ledger), PR 1070
(`claude/route-a-phone-cost-idle` at `5b33cfccf4`, stacked on `602b2245ec`, PR 1069), against the brief and its plan.

**Recomputed** from `docs/phone-rows/raw/2026-12-27/route-a-cost/visits.tar.gz` (`route-a/`) with a script of this
review's own, written before reading `idle.py`: [`tools/bysample.py`](tools/bysample.py) (cumulative ticks by pid,
only the processes in the row's `names`, 100 ticks a second) and [`tools/table.py`](tools/table.py); output
[`recomputed.txt`](recomputed.txt). *Measured*, one S23, seven rounds, the record's fixtures.

* The last sample's sum equals `cpu_ticks` in all 28 counted visits (it does only when the web view's pre-existing
  `webview_service` is left out, as the row's `names` do).
* Every figure of the by-process table, at both moments and for the four arms, reproduces to the hundredth: (a) 7.70
  (7.57–7.94) and Chrome 7.31 (7.12–7.89) at the second non-empty sample; (a) ÷ (c) 1.05 (0.98–1.09), by round 1.01,
  1.06, 1.08, 0.98, 1.02, 1.09, 1.05; 0.93 (0.88–0.99) at the last; (a) ÷ (d) 1.82 (1.71–1.90), (a) ÷ (b) 1.01
  (0.94–1.05). Added in between: (a) 0.09 (0.04–0.24), Chrome 0.97 (0.81–1.14), of it browser 0.76, privileged and
  zygote 0.19, renderer 0.01.
* The sample read is 1.15–3.27 s after `t1` in every visit, as the record says. Robustness, *measured*: at the sample
  before it (−1.18 to +0.81 s around `t1`) (a) ÷ (c) is 1.07 (0.99–1.11). The corrected reading does not rest on
  which sample is called the fill's end.
* Nothing outside the brief changed: the record's commit touches the record, `idle.py` and its output; PR 1070
  touches `docs/app/README.md` (§Results' row, gap 1, §In plain words, old words quoted) and `docs/lines/app.md`.
  No other page in `docs/app`, `docs/native`, `docs/client` repeats the S23 (a) ÷ (c) (grep for `0.93`, "less
  processor"); `decision.md`'s "less processor" is the complete native app's, not this ratio.
* Scratch merge onto `claude/app-docs-gather` (`90916d34fe`): no conflict; line docs within 12 288 bytes (`app.md`
  12 278); `check_links.py` the base's same 3 unresolved, none from this change. The full gate was not run here; CI
  did not run.

**Minor** (no fix row, §Rules of this file):
* m1. The record and the row's Result put the sample "4.3–4.4 s from" the launch. That is from the visit's first,
  empty sample (`idle.py` takes `V[k][0][0]`), itself 1.7–2.2 s after `t0`; from `t0`, which `events.txt` puts at the
  launch (`am_proc_start` 0.05 s before it, Chrome round 1), the sample is 6.1–6.6 s after the launch. Compose's
  round 7 is 4.15 from the first sample, outside "4.3–4.4". The offset that matters, after the fill's end, is right.

No blocker. **ready to merge: claude/route-a-phone-cost-idle, 5b33cfccf4** (into `claude/app-docs-gather`; it
carries PR 1069's `602b2245ec`, so merge 1069 first or with it).
