# JUMP-WAIT-SCROLL-COST-REVIEW: findings

Reviewed 2026-12-22 by a session that wrote none of the work: PR 654, `claude/jump-wait-scroll-cost` at `b93481620`, against
`claude/jump-wait`; page `docs/transport/evidence/a-jump-during-a-fill.md` §7 and its rows
`lab/htj2k-transports/rows/jump-wait/scroll-cost/`. Recomputation: [`after_held.py`](after_held.py) over `streams.tsv`, and
`fill_hits` from the server logs.

## Checked and holding

* **Page first.** §7's protocol `296b14d65` is an ancestor of `603bf1af0`, the commit run 51127097771 ran (created
  17:46:07 UTC); every row cites `page: 296b14d65`.
* **Rows are what the page says.** 18 visits, `c40`, `WT0`/`WT1`/`WT`, kind `scroll`, no `VOID`, no `TIMEOUT`; the
  server's fill reads (`fill_hits`) are 5 for `WT0` and 6 for `WT1`/`WT` with a stop (7 in `WT1` round 3), 15 in the
  visits where frame 0 lands before the move: as the table has them.
* **No stop on a wanted frame**: every stop is of frame 0, of frame 2, or of a copy of a frame held. Outcome R is ruled
  out by these logs.
* **`WT1`'s ask copy of frame 1** (stream 31) crosses whole after the fill's copy (stream 11) landed, in 4 of 4 stopped
  visits (2.12 MB each); `WT` stops that copy, 0.35–1.50 MB crossing. §6's numbers quoted (0.28 s, ×1.019, `WT` ×1.00)
  match §6's table. The workflow keeps §Rules of this file's CI rules (push to its branch only, `contents: read`, no
  secret, actions pinned). Comment budget ok. No product code changed, so no mutant is owed.

## Blocker

**B1. The trace names as `WT1`'s cost a mechanism the logs show in `WT` too, and the owner is told `WT` removes it.**
§7's table gives `WT`'s frame-1 head stop and says nothing else is sent twice; the verdict says "`WT` removes most of
it". From the same `streams.tsv`:
* In `WT`'s four stopped visits (rounds 2–5) the fill also moves on to a sixth frame (`fill_hits` 6, stream 27 at its
  head), and frame 2 is sent whole twice: in rounds 2–4 the ask's copy (stream 35, first byte 3.20–3.41 s) ends at
  4.61–4.82 s, after the fill's copy (stream 15) landed at 4.02–4.16 s. That is the page's own mechanism, "the
  asked frame crosses twice", on frame 2.
* `WT1` does the same on frame 2 (rounds 0, 2, 5) on top of frame 1.
* Bytes of an ask's copy received after its frame was held (*derived*, uniform rate within a stream): `WT1` 2.1–4.2 MB a
  stopped visit; `WT` about 2.4–2.5 MB (rounds 2–4: frame 1's 1.50 MB plus frame 2's 0.89–0.99 MB) and 0.35 MB (round 5);
  `WT0` 0–0.67 MB. The arms differ by degree, not by kind, and the slowed visits cannot say whether that difference is
  the 0.28 s.
* Consequence: "the cause traced" and outcome I's "`WT` removes most of it" are not shown by the logs cited; the owner's
  words (page §6 plain words, PR 632's owner line, design T3, the line doc: "one image comes down twice … the second
  commit removes that cost") give `WT` a mechanism its own visits contradict. The scroll tie for `WT` (§6, measured)
  stands; the reason given for it does not.
* Fix: §7's table gains frame 2's copies for every arm; the verdict says what the logs separate (frame 1's ask copy whole
  in `WT1`, 0.35–1.5 MB in `WT`; frame 2's in both) and what they do not; the outcome restated with its scope (I for the
  cost being the stop's, with `WT`'s tie left unexplained by mechanism, or X for the difference); the owner's words in all
  four places keep the measured tie and drop "removes that" as a mechanism.

## Minor

* **m1.** The table says frame 0 was stopped "after its last byte". In all 9 stopped visits the client's stop
  (0.874–0.890 s) precedes frame 0's last byte at the client (0.880–1.026 s). What holds is that the server had already
  written it all (the reset's final size is the whole frame). Word it so.
* **m2.** §7's protocol says "four rounds"; the run made six (`jump-wait-scroll-cost.json`, `--rounds 6`) and §7's
  results say six without naming the change from the protocol. Name it.
* **m3.** §7's refutation clause ("… or if `WT0` receives the same bytes") is not evaluated in the results: `WT0` receives
  a second copy of frame 1 (whole, 5 of 5 visits outside the slow mode) and of frame 2 (4 of 5). The page answers with rank
  (*theory*); it should say the clause was met in part and why the rank reading is kept.

## Gate

`scripts/gate.sh --quick` in this container: see the status file; this branch changes docs, rows, one lab script and a
lab workflow, no product code.

Not ready to merge. Fix rows appended: JUMP-WAIT-SCROLL-COST-FIX, JUMP-WAIT-SCROLL-COST-FIX-REVIEW.
