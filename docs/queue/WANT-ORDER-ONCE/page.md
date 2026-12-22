# The want order once a want: does computing it only when the want changes halve the view worker's work?

Row WANT-ORDER-ONCE, `docs/queue-measure-2026-12-22.md`. Written 2026-12-22 by the row's session, **pushed before the
first counted run**. The change: `claude/want-order-once` `38b09a1ba` (parent `claude/release-v0` `55da266aa`).
Harness and fixture: WASTE-CLIENT's, `lab/waste-client/` on `claude/waste-client` at `8a5abc31b`, run unchanged.

## The decision

Adopt the change (draft PR into `claude/release-v0`, its blind review next) or not.

* **Adopt** if, against its parent: `wantOrder` calls fall to about the shows + 2 (WASTE-CLIENT's floor), the view
  worker's busy samples fall, and the store's wants and the progress events are unchanged (the unit test over a scripted
  session, `client/view/controller.test.mjs`, which passes on the parent and on the change).
* **Not adopt** if `wantOrder` calls do not fall (the order is still computed per frame somewhere), or the view
  worker's busy samples do not fall (the sort was not the cost): the row says which, and the change goes no further.

## Predictions (theory, from WASTE-CLIENT's rows and the code)

* `wantOrder` calls a visit: parent ≈ 1 792 (WASTE-CLIENT: 1 786–1 884); change ≈ 33 (the shows + 2), at most 2 ×
  the shows (a show with an exact ask computes it twice; none here).
* View worker busy samples a cold visit: parent ≈ 3 655 with `wantOrder` inclusive ≈ 2 091 (57 %); change ≈ half the
  parent's, `wantOrder` inclusive under 5 % of the view worker's busy samples.
* Refuted if the change's `wantOrder` calls exceed 3 × the shows, or its view worker busy samples are not below the
  parent's in every interleaved pair.

## The run

WASTE-CLIENT's session as its page (`docs/queue/WASTE-CLIENT/page.md`) states it: headless Chromium, `?telemetry=1`,
the TS client, preset *nearby*; open, 30 steps 40 ms apart, jump to the end, fill, 5 s still; then a warm reopen on the
same profile. One `count.mjs --rounds 1` invocation a round, each arm from its own work tree at its commit, the same
`series-server` build and the same fixture. **Arms interleaved in the fixed order P F F P P F F P** (P parent, F change;
four rounds each). Counted from the rows by `lab/waste-client/table.py`, each arm's rows on their own. Counts and
shares of samples only: no time is quoted, and samples are compared only between arms run on this one machine.

## Fixture and its limits

600 frames, 512 × 512, 12 bits in 16, MONOCHROME2, lossless HTJ2K, synthetic CT-like content
(`lab/waste-client/make_series.sh DIR 600`). One series, one size, one preset, one scripted session; a cloud container
(4 vCPU) running both the browser and the servers on the loopback: no link, no phone. Groups of g > 1 (AV1 view series)
and the level series are covered by the unit tests only, not by this run.

## Results

(after the run)
