state: started
started: 2027-01-02 12:57 UTC
heartbeat: 2027-01-02 12:57 UTC
by: 9YrVN7NW
outputs: (none yet)

## Plan

*Decided:* the trial's rig, arms (T, L6, L2), rule and pilot unchanged; only the fixture and the press cells are new; nothing merged.
1. **The pair.** `scripts/demo-series.sh` on the public `dbts_b1` (its exact HTJ2K series and its AV1 view at Q 8), the
   repository's ingest at its pins; if the fetch or the coders' build cannot run here, the same ingest on a generated
   series (`ingest_coded.py` from a written volume), its limits named. Checked by `scripts/pair-check.mjs` and the page
   opening the pair in headless Chromium with the press landing the exact frame (byte-compared with the exact bundle).
2. **The cells.** PRESS (at rest: fill done, the press on the frame in view) and PRESS-FILL (the press during the
   opening fill), added to the rig's `CELLS`; judged: press to the exact frame shown. Each new check mutated.
3. **Theory first:** predictions from the list's theory page, pushed before any counted row.
4. **Run** on r40, c55, c725 only: pilot 2 rounds, the trial's n rule, counted rounds interleaved, rows pushed as they
   land; the host's lateness rule as the trial's. Then the page, the verdict with its scope, plain prose, draft PR.
*Simplest first:* the real ingest on public data; a generated series only if it cannot run (and said so).

## Resume

2027-01-02 12:57 UTC: claimed. Next: the brief.

## Result
