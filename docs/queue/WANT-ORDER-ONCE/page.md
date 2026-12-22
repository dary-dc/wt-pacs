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

## Results (measured, 2026-12-22 16:51–16:58 UTC)

Run as written: the page pushed at `be7122044` before the first counted round; P F F P P F F P, one round each
(`run.sh`, `run.log`); every visit shown and filled. Raw rows: `rows-parent.jsonl`, `rows-change.jsonl` here; the
tables by `lab/waste-client/table.py` (at `8a5abc31b`) on each file, the per-round figures by `pairs.py`.

| per visit, median of 4 (range) | parent `55da266aa` | change `38b09a1ba` | WASTE-CLIENT's floor |
| --- | --- | --- | --- |
| `wantOrder` calls, cold | 1 838 (1 792–1 884) | **32** (32–32) | 33 (shows + 2) |
| `wantOrder` calls, reopen | 1 798 (1 796–1 798) | **32** (32–32) | 33 |
| view worker busy samples, cold | 4 004.5 (3 846–5 173) | **1 483.5** (1 292–1 639) | – |
| of them `wantOrder` inclusive, cold | 2 330 (2 212–2 735) | **44.5** (31–50) | – |
| view worker busy samples, reopen | 4 197 (3 774–4 987) | **1 536.5** (1 321–1 648) | – |
| of them `wantOrder` inclusive, reopen | 2 441.5 (2 153–2 917) | **55** (48–64) | – |

Every change round's view worker busy samples (most 1 648) are below every parent round's (least 3 774). Unchanged
between the arms, both visits: frames on the wire (600 cold, 0 reopen), decodes and puts (600), wants sent (1, the
dial's; the session's steps are inside the window), messages a frame, memory held (264 MiB). Want indices carried,
cold: parent 89 (88–212), change 88: one parent round carried 212, the dial's want racing the first frames (timing,
not the order: the unit test pins the order).

**Verdict (scope: this fixture, one scripted session on the loopback, a 4-vCPU container, counts and sample shares
only).** Adopt. The order is computed once a want (32, one under WASTE-CLIENT's shows + 2; not traced), `wantOrder`
falls from 58 % of the view worker's busy samples to 3 %, and the view worker's busy samples fall by 63 % cold and
63 % reopen, past the predicted half (theory, not measured apart: the per-frame `want()` also built the held-group set
and the want's array). Option (b), a held count, is not built: what is left of the order's cost is 3 %. Groups of
g > 1 and the level series: the unit tests only. Prediction held; nothing refuted.

**In plain words.** Every time a frame arrived, the viewer re-worked out, from scratch and two or three times over,
the order in which it wants the whole series, though that order only changes when the reader moves. It now works it
out once each time the reader moves and reuses it. On this test series the viewer's background thread does about a
third of the work it did, with the same frames fetched, decoded and shown.
