# Large series

Last verified 2027-01-02 against `claude/release-v0` `c03da8432a`; the real-data answer corrected 2027-01-02.

## Goal

Series of several GB coded, the product's target, taken into account and then optimized for; synthetic series stand in until real ones are found.

## In flight

* **Fixtures** (2027-01-02, branch `claude/large-series-fixtures`, draft PR 1120 into `claude/release-v0`): `lab/scripts/gen_large_series.py`, sizes-only
  and decodable forms, seeded; [`../FIXTURES.md`](../FIXTURES.md) §Large series. Reviewed: the generator holds; the real-data survey corrected (LARGE-SERIES-FIXTURES-FIX),
  its review owed.
* The map, the run through the whole product and the plan: rows of `claude/work-ledger:docs/queue-large-series-2027-01-02.md`.

## Owed runs

* The whole product on 1, 4 and 10 GB, both `claude/release-v0` and `claude/ordered-list-only`: the run row. Its rig needs a whole-series check
  that holds no more than a window in memory: the viewer check reads back only its 256 MiB memory window, and `cold_fill` holds the whole fill
  (about twice the series) in memory. Its first size runs on a real series as well: `nlm_visible_human_project`'s whole-body CT, 0.71 GB coded,
  which the ingest takes whole ([`../FIXTURES.md`](../FIXTURES.md) §Large series).

## Waits for the owner

* The largest public series the ingest takes is 0.71 GB coded (the whole-body CT, measured); a larger one (liver ultrasound, CC BY 4.0, about
  1.4 GB coded, derived) is refused: several multi-frame objects in one series, and YBR_FULL. Whether the ingest takes such series is a structural
  question for the plan.

## Pointers

* Evidence: `claude/work-ledger:docs/queue/LARGE-SERIES-FIXTURES/page.md`.
