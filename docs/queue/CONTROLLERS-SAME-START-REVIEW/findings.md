# CONTROLLERS-SAME-START-REVIEW: findings (2026-12-27, blind)

Reviewed: `claude/controllers-same-start` `b030766a5b` (draft PR 1081 into `claude/release-v0`), the protocol
`docs/queue/CONTROLLERS-SAME-START/protocol.md` (ledger `3fb5686a6`) and the page `docs/queue/CONTROLLERS-SAME-START/page.md`.
This session wrote none of the work. Tools written here, apart from `run.mjs` and `summary.py`: `order.mjs` (the order) and
`recompute.py` (banners, voids, medians, pairs, losses), both beside this file. Every figure below is **measured** from the
row files at `b030766a5b` unless labelled.

## What was checked, and what held

1. **Protocol before the first counted visit: held.** Ledger `3fb5686a6` committed 2026-12-27 20:04:11 UTC, its only commit; the
   first counted row (`ord`) at 20:04:38Z. The smoke round (seed `smoke`, 19:58Z) is apart in `smoke-not-counted.jsonl`.
2. **The order redrawn from the seed: held.** Fisher–Yates on SHA-256 of `controllers-same-start-2026-12-27/<link>/<round>`,
   rewritten here: each of the 48 rounds' 20 visits, sorted by their `at`, is that order exactly; no visit doubled; links ran
   in the protocol's order (`ord` 20:04 to `l1` 23:10); `run-all.sh` passes `--rounds 6`.
3. **The arms from the banners: held.** 240 rows each: B `transport=initial_window=240000,congestion=bbr`, BB
   `…=bbr-bound`, C `…=cubic-restart`, C12 `transport=congestion=cubic-restart`. C12's banner names no start; at `edf816bd5`
   an unset start is quinn's 12 000 B (`server/src/transport/tuning.rs`, test
   `the_initial_window_is_each_controller_s_unless_the_flag_sets_it`), and `751595282`'s `server/`, `client/`, `Cargo.*`
   are identical to `edf816bd5` (`git diff --quiet`).
4. **Voids, errors, exactness: held.** 25 void, each exactly a relay self-timing p99 over 1 ms (or none read); 0 errors, 0 page
   errors, 0 frames inexact, every first picture shown, one dial a visit, 0 kernel drops; 16 frames received on every non-pause
   visit, 2 on every pause visit.
5. **Every median and count: held.** `recompute.py` gives the same winners and the same four medians in all 64 (link, read)
   cells as `summary-2026-12-27.md`, and the same losses: BB 8, B 11, C 24, C12 28; `summary.py` reproduces the committed
   summary byte for byte, and the page's table is the summary's grid line for line. The page's prose figures (the two arms'
   losses, Cubic's, the bytes, queues and processor time) were each read against the medians: all as written.
6. **The two arms for the phone follow from the rule as written: held.** Fewest reads lost: BB (8), then B (11); no tie, so
   neither tie-break is reached. *Sensitivity* (not the rule, a check of it): counting the 25 void visits too gives B 12,
   BB 8, C 25, C12 28, the same two.
7. **PHONE-SITTING-C restated** (ledger `526894292e`) for `bbr-bound` against `bbr`, both at 240 000 B: present, in place.

## Blocker

**B1. CI's gate is red on the PR.** `gate (product)` on `b030766a5b` (run 52186614758) fails at `scripts/check_links.py` with
one unresolved path, the branch's own: `PATH lab/controllers-same-start/README.md:3: `docs/queue/CONTROLLERS-SAME-START/``
(a ledger path, not on this branch). The row's result says the gate stopped at its prerequisites and CI was not read.
Fix: name the ledger beside it as `docs/client/evidence/congestion-controller.md` §3 already does
(`claude/work-ledger:docs/queue/CONTROLLERS-SAME-START/`), then CI green.

## Minors (wording only; none moves the verdict)

* **m1. "Winners" that had no verdict.** Where voids leave fewer than 5 pairs, the rule gives no verdict, and the table lists the
  arm as a winner. `w4d` fast scroll's stop: B has 4 rows (1 896, 3 609, 1 672, 3 611 ms; median 2 752 against BB 1 570 and
  C 1 536) and appears among the winners; `w4d` opening: C has 4 rows (median 1 178, the best) and no pair with it is judged;
  `wifi` fast scroll: four pairs below 5. Mark these cells "no verdict for X" in the table and the summary's grid. With the
  voids counted, B does lose `w4d`'s fast-scroll stop (median 3 294).
* **m2. Voids fall on one arm more than the others.** B holds 10 of the 25 (6 of its 30 on `w4d`, 3 on `wifi`). The page names
  `w4d`'s count; it should say they lean to B and give item 6's sensitivity line.
* **m3. The start time.** The page and the Resume say the counted run started "20:2x UTC"; the rows say 20:04:38Z, 27 s after the
  protocol's commit. Still before it; correct the time.
* **m4. Prediction 1's "C ahead of BB" on `w4d` and `wifi`.** By median only: no C-over-BB loss is judged there (`w4d`: C has 4
  pairs; `wifi`: C beats BB in fewer than 5 rounds). The losses the rule does give are BB and B to C12 (`wifi`), BB to B and
  C12 (`w4d`). Say which.
* **m5. Old choices left.** `docs/client/design.html`'s server box still says "`cubic-restart` is the default congestion
  controller" (stale since 12-11, and this row's figures bear on it); `docs/lines/transport.md` §Owed runs still has "T1 on
  the phone: `bbr` against `cubic-restart` and `bbr-bound`", which the restated sitting replaced. The line doc is at 12 273 of
  12 288 bytes, so its fix trims as it corrects.

## Not checked

The run itself was not repeated (no rerun owed: the order, arms and counts reproduce). The relay's and the tool's internals
beyond the order, the banner read and the void rule were read, not mutated. No phone; the fixtures and limits are the row's:
one 4-core cloud container, a userspace relay at or under 35 Mbit/s, headless Chromium, one 16-frame synthetic series.

## Verdict

The verdict holds as written: `bbr-bound` (8 of 64 reads lost), then `bbr` (11), go to the phone. Not ready to merge: B1 first.
Fix row CONTROLLERS-SAME-START-FIX (B1 and m1–m5, on `claude/controllers-same-start`) and its review are appended.

## For the owner, in plain words

The comparison was redone from its raw rows by a session that did not run it. The visiting order matches the seed, each server
ran the controller it was meant to, and every count and median comes out the same: `bbr-bound` loses least (8 of 64), plain
`bbr` next (11), Cubic far behind (24 and 28). Counting the 25 visits thrown out for a slow relay changes no ranking. Two things
need fixing before the branch can merge: one file names a path the link checker cannot find, which turns the automatic check red,
and the table calls a few arms winners where too few visits were left to judge them. Neither changes which two controllers go
to the phone. These are a cloud machine's times, not a phone's.
