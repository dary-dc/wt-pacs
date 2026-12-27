# IPHONE-NAMED-BUFFER-LINK-FIX-REVIEW: findings

Reviewed: `claude/iphone-named-buffer-link` at `3081a97d0` (PR 1080, draft, into `claude/app-docs-gather`), the four
commits after `107474ddc`. The run branch is `claude/iphone-named-buffer-link-fix-run` at `44e2554f6`. Blind: this
session wrote none of it. Nothing was rerun on a simulator. The checks below read the run's own artifact and the
committed rows.
Fixtures: the iOS 27.2 simulator (WebKit 8625.2.8.10.7) on GitHub's `xcode-27` runner, an iPhone 16, series `dbts_a1`
(56 frames), one job. That shows behaviour. Its times are ratios between arms of this one job and are not an iPhone's.

## What holds (checked)

* **B1 closed.** `offerLink` now holds `let link = asked == "buffer" ? "buffer" : "buffer-slots"`. That makes `PER_SLOT`
  true, and the reported link `buffer-slots`, for `auto` as for `buffer-slots`. Nothing else in `lab/` or
  `.github/` changed on the PR. The one-buffer arm is still reachable by `--link buffer`. In the rows, `auto` took
  `link: buffer-slots` in 8 of 8 visits, all exact, with the bridge's string at 0.063 to 0.223 ms a notice
  (`stringMs` ÷ `frames`, recomputed).
* **The mutant was rerun in the same job.** The workflow's `sed` turns the line into `asked == "buffer-slots" ? …
  : "buffer"`, and its `grep` fails the step if the edit missed. Its visit reports `link: buffer`, exact, with
  1483 ms over 1069 notices, which is **1.39 ms a notice**. That is above the protocol's 0.5 ms line, so the check
  tells the two forms apart.
* **The protocol was pushed before its run.** `0bb9e9ffd` (22:59:30) is an ancestor of `988135f58`, whose run
  52184825008 was created at 22:59:43Z. The counted run 52184899878 was created at 23:00:20Z on `44e2554f6`.
* **The rows are the run's.** `rounds/rows.jsonl` and `mutant/rows.jsonl` are byte-identical to artifact
  18007728490 of run 52184899878. Each round's arm order equals `random.Random(20261227 + round).shuffle` over
  `buffer-slots scheme ws auto`, the shuffle `named-link.sh` uses.
* **The ratios were recomputed by round from the rows**, by a script of this row's own. It takes `busyMs` ÷ (bytes ÷
  2^20), with ws divided by the median bytes of the exact visits, 76.64 MB. Every cell of the page's table matches:
  1.20, 1.39, 1.92, 1.40, **0.81**, 1.25. Buffer-slots is at or below the scheme in 1 of 6 rounds, with a geometric
  mean of 1.289. All 32 visits were exact, so rounds 1 to 6 are the counted ones, as the protocol says.
* **The derived bounds were recomputed.** The log spread of 0.92, 0.89 and 1.32 is 0.219. The standard error over six
  rounds is ×/÷ 1.094. By the 5-of-6 rule, the chance of passing is 0.109 at a tie, 0.388 at 0.90 and 0.798 at 0.79,
  as the page says.
* **m1 and m3.** m1 is named in place. m3 was read again from the committed `relay.log` and matches the page.
  Sessions 18 to 23 lasted 6.1 to 15.0 s. The server's first answer came 3.0 to 11.5 s after the first ask, and none
  came in 18 or 20.
* **The verdict and the plain words.** Each old sentence is quoted verbatim from `107474ddc`. The decision's second
  row is applied. The new figure reaches every place the PR had put the old one: `page-kept-whole.md` §1,
  `docs/app/README.md` and `docs/lines/app.md`. No other file in `docs/app`, `docs/native` or `docs/client` carries
  0.89 or 0.92 for this arm.
* **Gate steps run here.** The comment budget is ok. `check_links.py` shows 3 unresolved links, the same 3 as on
  `claude/app-docs-gather`. On a scratch `--no-ff` merge onto `claude/app-docs-gather`, which had no conflict,
  `docs/lines/app.md` is 12 286 bytes, within 12 288.
* **Not run here.** The whole gate was not run, because this container has no `wasm-pack`. CI's gate does not run on
  a PR into `claude/app-docs-gather`. The Swift was built and run only by the two CI workflows named above.

## Blockers

None.

## Minors (none blocks; for the gathering row)

* **m1.** The Results say ws was below buffer-slots "in 6 of 6". It was 5 of 6: in round 5, ws read 18.7 and
  buffer-slots 15.7. The conclusion drawn from it, that the meter sees the main thread, is unchanged.
* **m2.** `offerLink`'s guard is `asked.hasPrefix("buffer")`. A misspelt `--link buffer…` now becomes buffer-slots,
  where before it was passed through to the transport's `"none:"` address. This is a lab argument only, with no
  effect on any run.

ready to merge: claude/iphone-named-buffer-link, 3081a97d0
