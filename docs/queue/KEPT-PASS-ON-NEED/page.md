# The kept pass on need: protocol (pushed before the first counted run)

Row KEPT-PASS-ON-NEED, `docs/queue-measure-2026-12-22.md`. Written 2026-12-22 17:15 UTC by the row's session.
Change: `claude/kept-pass-on-need` at `3b981d989` (parent `claude/release-v0` `55da266aa`). Harness:
`lab/waste-client/` of `claude/waste-client` at `8a5abc31b`, copied unchanged into both arms' work trees; timing:
`time.mjs` and the driver `run.sh` beside this page.

## The decision

Adopt option (a) as built (a pass over the want only after a want change, while a frame of the want is kept and unread,
or while a frame read for a want is owed; the queues kept in the want's order as frames land), or not.

* Cold counts fall as predicted and no slowdown: adopt; the PR goes to its review.
* A slowdown (below): not adopted; the row ends with the cause.
* Reopen's `serveKept` still at 5 % or more of the downloader's busy samples: option (b) is owed, a fix row appended.

## Predictions (theory, from the code)

* Cold `owed` callbacks: at most 20 % of the parent's (parent 810 776 median, page R9): a full pass now runs once a want
  change (≈ 33) and while the jump's kept frames are read, not on each of ≈ 1 800 events.
* Cold `serveKept` inclusive busy samples: at most half the parent's.
* Reopen: `serveKept` passes and `owed` callbacks within ±20 % of the parent's (every frame of the want is kept until
  read, so the pass still runs on each event). Refuted if they fall by more than that (the analysis is wrong) or rise.
* Frames on the wire, decodes, reads: equal to the parent's within the rounds' spread.
* First picture and fill (`time.mjs`, no probe): a tie. **A slowdown blocks**: the change's median first picture or fill,
  cold or reopen, above the parent's by more than 10 % with the change slower in at least 5 of 7 pairs.

## Method

`run.sh`: 5 rounds of `count.mjs --rounds 1` per arm (a fresh profile each, cold then reopen), then 7 rounds of
`time.mjs` per arm, each round's arm order from `random.Random(seed)` (seeds in `run.sh`). Misses are reported.

Fixture and limits: as WASTE-CLIENT's page (600 frames 512 × 512 12-bit lossless HTJ2K CT-like, `make_series.sh`, the
default preset, the loopback, a 4-core cloud container, headless Chromium); counts and shares between arms on one
machine, never a phone's time.
