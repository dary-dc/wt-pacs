# link-recordings

Open recordings of real links, as traces for `lab/scripts/link_impair.py --trace`: which, why, and whether the relay
delivers each one's rate are in
[`docs/transport/evidence/links-from-recordings.md`](../../docs/transport/evidence/links-from-recordings.md).

```bash
lab/link-recordings/fetch.sh                      # into lab/.traces/links/, pinned by SHA-256, never committed
python3 -I lab/link-recordings/segments.py lab/.traces/links/*.trace
python3 -I lab/link-recordings/rate_log_steps.py lab/.traces/links/5g-lte-driving-2020.csv --events
python3 -I lab/link-recordings/falls_by_change.py <the 16 Download/Driving/*.csv of the 5G archive>
python3 lab/link-recordings/check_rounds.py --out rows.jsonl   # the relay check, three rounds, seeded order
```

| trace | behaviours it holds |
| --- | --- |
| `5g-mid-stationary-2024.trace` | steady |
| `5g-mid-driving-2024.trace` | sudden falls and rises, gaps of 0.1–0.6 s (cause not logged) |
| `lte-driving-2013.trace` | falls to 3.6× and rises to 5.3× between 2 s means, outages near 1 s |
| `5g-lte-driving-2020.trace` | 5G ↔ LTE changes and cell changes, logged; one-second steps of an app's rate |
| `--idle-promote 11.5:260` (no trace) | `synthetic-idle-promote-lte`: idle to active |
