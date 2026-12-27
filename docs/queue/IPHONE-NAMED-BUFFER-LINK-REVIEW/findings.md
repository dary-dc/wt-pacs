# IPHONE-NAMED-BUFFER-LINK-REVIEW: findings

Reviewed: `claude/iphone-named-buffer-link` at `107474ddc` (PR 1080, into `claude/app-docs-gather`). Blind: this session
wrote none of it. Rerun: workflow `iphone-named-buffer-link-review.yml` on `claude/iphone-named-buffer-link-review`,
run 52178820880 at `253512cf8`. It is the row's own workflow and script, with one round, iOS 27.2 only, and the slow page
and its mutant also on buffer-slots. Rows at `2fe7aa44a`: `docs/app/evidence/iphone-named-buffer-link/runs/review-52178820880-253512cf8-ios27/`.
Fixtures: the iOS 27.2 simulator (WebKit 8625.2.8.10.7) on GitHub's `xcode-27` runner, an iPhone 16, series `dbts_a1`
(56 frames). One round only, so it shows behaviour. Its times are ratios between arms of this one job and are not an iPhone's.

## What holds (checked)

* **Protocol first.** The page with Q1 to Q6 was pushed at `49839e3b8` (19:58 UTC). The amendment came at `2e610df49`,
  the commit that started counted run 52171714477 (created 21:08:05 UTC). The predictions were not changed.
* **Recomputed.** This row's own script (not `named_link_table.py`) recomputes every figure of the page's check table
  from `rows.jsonl`: bytes, ms a MiB, the bridge's string and pass, string a notice, waits, and the ratios 0.92, 0.89,
  1.63, 1.92. The ws figures 22.8, 19.5 and 24.7 come out when they are divided by the median bytes of every exact check
  visit, the slow one included (*derived*, as labelled).
* **What carried the bytes**, every row of both runs. In the buffer arms the ring bytes equal the page's bytes, and the
  scheme carried 0. In the scheme arm the ring is null. In the ws arm the ring is null and the scheme carried 0. Exactness
  under the buffer, with every write made after `addBuffer`, shows the page read the live memory and not a copy.
* **Full ring, rerun.** buffer-slots on 4 slots, 20 ms slow: 56 of 56 exact, 1173 waits, 4 owed at most, 0 overwrites.
* **Mutant, rerun, both forms.** One buffer: 22 overwrites, no frame received. buffer-slots: 12 overwrites in 20 writes,
  no frame received. The check fails in both forms.
* Comment budget ok. `check_links.py` shows 3 unresolved links, the same 3 as on `claude/app-docs-gather`. `docs/lines/app.md`
  is 12 273 bytes on a scratch merge, under the 12 288 limit. Nothing outside the brief changed. The scene delegate
  applies only to a build with a scene manifest.

## Blockers

* **B1. `--link auto` takes the form the verdict rejects.** `Shell.swift` `offerLink` sets `PER_SLOT` only when
  `asked == "buffer-slots"`, so on iOS 27 `auto` reads the whole ring as one string. That form cost 1.6 to 1.9 × the
  scheme, and 2.7 × in the rerun. The page says "`--link auto` is the buffer" (§The link), and the verdict names
  each slot as its own buffer. The pick the page describes as the app's therefore ships the slower form.
* **B2. Q4 is not reproduced.** In the rerun, buffer-slots costs 32.7 ms a MiB on the main thread and the scheme 24.8:
  **1.32 ×**, against the counted run's 0.92 and 0.89 (*measured*, one round). Across the runs, buffer-slots ÷ scheme now
  spans 0.89 to 1.32. The decision's first row asks that the main thread pay "no more than under the scheme". These
  rounds cannot tell that row apart from the second, "pays more". The verdict's sentence "the page's main thread paid
  about what it pays under the scheme ... not more" is not shown.

## Minors (none blocks alone)

* **m1.** By the page's own Counted-run rule, setup run 52167115713 at `2c704ca95` was the first run after the page
  whose visits all answered. The page should say that the amendment came after reading that run.
* **m2.** The ws arm's carrier is shown only by absence (the shell's counters at 0, the transport file) and by no
  counter of its own. The relay's log could give one.
* **m3.** The one-buffer slow page **stalled in the rerun**: 18 of 56 received, none inexact, 0 overwrites. The page
  closed and redialled sessions 17 to 24 every 6 to 15 s (`relay.log`, not committed: it is in the run's artifact). It
  is the same kind of miss as the scheme's round 2. In the counted run that visit was exact. The cause has not been read.
* **m4.** Q3 fails by a broken stream ("no result in 300 s"), not by a digest, in both forms. The page says this.

## Fix rows

IPHONE-NAMED-BUFFER-LINK-FIX and its review, appended to `docs/queue-measure-2026-12-22.md`.
