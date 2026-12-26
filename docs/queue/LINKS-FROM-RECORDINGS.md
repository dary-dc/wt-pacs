state: done
started: 2026-12-26 03:48 UTC
heartbeat: 2026-12-26 04:23 UTC
by: jhZSqyQd
outputs: claude/links-from-recordings 09bd9a1b3, PR 962

## Plan

Decided by the brief: open recordings only, fetched by a pinned-hash script, never committed; at most six; no controller judged.
1. Survey (web, sources quoted verbatim): candidate open datasets of 5G, LTE/5G driving with cell changes, busy Wi-Fi; for each
   source, year, licence, what was recorded (saturated downlink or an app's traffic), granularity, what it cannot say.
   Eliminate only on a sourced hard constraint (no licence, not fetchable, no time series).
2. Map each survivor's segments to LINKS-AND-NEEDS' behaviours (steady, sudden fall, sudden rise, handover gap, idle to active)
   by a script over the fetched bytes (M); pick the least set covering all five, at most six.
3. A behaviour with no open recording: a synthetic mahimahi trace from cited figures, `synthetic-` in its name.
4. `lab/link-recordings/`: fetch script (sha256 pinned), converter to mahimahi format where a dataset is a rate log, the
   segment finder, a relay check (link_impair.py --trace, open-loop sender above the mean, 100 ms bins vs the trace's own
   counts) run in this container; protocol pushed before the counted runs.
5. Evidence: `docs/transport/evidence/links-from-recordings.md`; one line in `docs/transport/link-conditions.md` and
   `design.md` if it moves one; line doc; draft PR into `claude/release-v0`; gate run, CI not.

## Resume

2026-12-26 04:16 UTC: 04:16 results, docs, line doc pushed at 6cb65cad4. Running: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/LINKS-FROM-RECORDINGS/gate.log. Next: draft PR into claude/release-v0, PR number into docs/lines/transport.md, ledger.py done.
2026-12-26 04:08 UTC: 04:08 counted runs at round 2 of 3 (rows land in lab/link-recordings/rows-2026-12-26.jsonl): W3, W4, C50 pass; W1, W2, C100+ VOID. Next: results + docs + PR.
2026-12-26 04:00 UTC: 04:00 protocol pushed at 74157dd66 before counted runs. Running: python3 lab/link-recordings/check_rounds.py --out lab/link-recordings/rows-2026-12-26.jsonl (after lab/link-recordings/fetch.sh). Next: results into the evidence page, link-conditions.md line, design.md, line doc, draft PR.
2026-12-26 03:57 UTC: 03:57 segments.py + rate_log_steps.py pushed (0b8b7a17d). Next: fetch.sh, relay_check.py, the evidence page's protocol pushed before the relay check.
2026-12-26 03:55 UTC: 04:25 survey read (mahimahi LTE 2013, CellReplay 5G 2023-24 GPL-3, UCC 5G 2019-20 GPL-3, Hassan SIGCOMM'22 no licence, Lumos5G CC BY 1-s, NemFi Wi-Fi: Inria GitLab refuses this container). Next: lab/link-recordings/ fetch+segments+relay check on claude/links-from-recordings, then the evidence page.
2026-12-26 03:48 UTC: claimed. Next: the brief.

## Result

done 2026-12-26: `docs/transport/evidence/links-from-recordings.md` and `lab/link-recordings/` on `claude/links-from-recordings` 09bd9a1b3, draft PR 962 into `claude/release-v0`; protocol pushed at 74157dd66 before the counted runs.
Read (sources quoted): mahimahi's 2012 LTE drive (GPL-3.0, saturator, 1 ms); CellReplay's 2024 5G mid-band stationary and driving (NSDI 2025, GPL-3.0, saturator, 1 ms; cells not logged); Raca et al.'s 2019–2020 5G/LTE drive (MMSys 2020, GPL-3.0, an app's rate once a second, mode and cell logged). Not chosen: Hassan et al. (no licence), Lumos5G (no licence on its page, 1 s, multi-Gbit). NemFi's Wi-Fi traces: its host refused this container, and they are lab Wi-Fi with no other station. No open recording of busy Wi-Fi found; no synthetic written (its rate's change speed is not known from a source).
The set, five: `lte-driving-2013`, `5g-lte-driving-2020`, `5g-mid-stationary-2024`, `5g-mid-driving-2024`, `synthetic-idle-promote-lte` (`--idle-promote 11.5:260`, Huang 2013). Steady, fall, rise and gaps are in the recordings; which gap is a handover is not logged in any open trace under a second.
Measured (M, the dataset's 16 driving logs): a 5G → LTE change leaves the 2 s rate at p50 0.84× before; a fall of 2× or more in 36 % of 125.
Relay check, 3 rounds interleaved, this container (4 cores): exact to the packet per 100 ms up to 50 Mbit/s; 100 Mbit/s 2 of 3; 150 and 250 none (p99 lateness 1–137 ms). LTE windows 3 of 3; 5G windows (~230–250 Mbit/s) 0 of 3 (p99 lateness 0.1–0.3 s). Ceiling added to `rig-limits.md`'s `--trace` row.
Gate: stops at prerequisites here (wasm pkg missing, wasm-pack absent); comment budget, line-doc size, links (3 unresolved, as on the base), personal paths pass by hand. CI did not run.
In plain words: the controller tests can now replay real LTE drives exactly; the 5G recordings run too fast for our link imitator on this machine, which delivers their data but up to a third of a second late, so their drops and silences are lost.
Owner decision: how to replay 5G at its rate — a stronger host for the relay, a faster (batching) relay, or slowed copies labelled as such (evidence page §Open).
