# Review of SHORT-QUEUE-FILL-CAUSE: protocol

Row SHORT-QUEUE-FILL-CAUSE-REVIEW (`docs/queue-measure-2026-12-22.md`), blind: this session wrote none of the work.
Pushed before the first counted visit.

## Decision

Does the row's cause hold: is the 10-packet queue's loss quinn's pacing burst? | outcome | leads to |
| --- | --- |
| reproduced and the burst floor lowered fills behind 10 packets | the cause stands; the verdict's "no fix" rests on its sources, its "out of reach" is reread |
| reproduced, the lowered floor still does not fill | the cause is incomplete: a fix row for the reading |
| not reproduced | the row's read is a blocker |

## Fixtures

`claude/first-flight-pause-short-queue` `751595282` (docs-only past the row's `b6a80f592`), `series-server` release
built in this container; `fixture.py` series (64 frames, 61 858 122 B); `link_impair.py` cellular (103/19 Mbit/s,
23 ms each way). The row's own `diag/relay-arrivals.diff` and `diag/run-relay-extra.diff` applied in scratch.
Variant `b5`: the same tree, quinn-proto's `MIN_BURST_SIZE` 10 → 5 by a `sed` after the patches in
`scripts/patch_crate.sh` (scratch, a probe of the cause, not a proposed fix). One 4-core cloud container, headless
Chromium, one flow; container times only between arms interleaved here.

## Step R, reproduce (one visit, not counted)

`--congestion cubic-restart`, `--queue-pkts 10`, `open`, base build, arrival and drop logs; read with the row's
`diag/bursts.py`. P-R: every overflow falls in a burst of 11 or more packets; none in a burst of 10 or fewer.

## Step C, counted

Arms `base` and `b5`, both `--congestion cubic-restart`; `open`; `--queue-pkts 10`, 3 rounds; then the link's own
100 ms queue, 2 rounds; `run.mjs`'s seeded order, seed `short-queue-fill-cause-review-2026-12-27/<cell>`.

* P-C1 (theory: a 5-MTU burst plus a refill's one or two stays within 10): `b5` fills behind 10 packets in 2 of 3
  rounds and `base` in none. Refuted by `b5` filling in fewer than 2.
* P-C2: behind the 100 ms queue the two fill within 25 % of each other (information on what the floor costs, not
  a fix's timing).
