state: done
started: 2026-12-22 00:27 UTC
heartbeat: 2026-12-22 01:02 UTC
by: 5hkhNbn9
outputs: claude/fill-cut-cost, df3eadc59, PR 612

## Resume

2026-12-22 01:00 UTC: Result pushed on claude/fill-cut-cost; rows at ledger abbecd89a. Next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/FILL-CUT-COST/gate.log, then draft PR into claude/release-v0, ledger.py done.
2026-12-22 00:55 UTC: Counted rerun at try 146/180 (/tmp/fill-cut/rows.jsonl). Next: rows gz to ledger docs/queue/FILL-CUT-COST/, summary.py, result in the page, design.md line, draft PR.
2026-12-22 00:43 UTC: Collection race fixed at aaf86b43e, first run (53 tries) voided and kept on the ledger. Counted rerun from try 0: lab/fill-cut/cells.sh /tmp/fill-cut/rows.jsonl 15 20261222 (resumable). Next: rows to the ledger, summary.py, result, design.md line, draft PR.
2026-12-22 00:39 UTC: Page pre-registered at 90cc3f746 (claude/fill-cut-cost). Counted run started 00:5x: lab/fill-cut/cells.sh /tmp/fill-cut/rows.jsonl 15 20261222 (resumable: same command skips done tries); rows gzipped to docs/queue/FILL-CUT-COST/ on the ledger as they land. Next: summary.py, the result section, design.md line, draft PR.
2026-12-22 00:30 UTC: Branch claude/fill-cut-cost pushed at release-v0 tip aa8e4958e. Next: lab/fill-cut/ tool (worker counts media-stream reads per dial; page asks a warm 1 MB frame then a 30k/262k/1M frame, cuts the relay at a seeded byte fraction; relay link_impair.py, netem absent in this kernel), then docs/transport/evidence/fill-cut-cost.md pushed before counted runs.
2026-12-22 00:27 UTC: claimed. Next: the brief.

## Result

Done. `claude/fill-cut-cost` at `df3eadc59`, draft PR 612 into `claude/release-v0`; page pre-registered at `90cc3f746` before the counted run.
Tool `lab/fill-cut/` (product unchanged): per-read timing per dial in the worker, the relay cut at a seeded byte fraction of the frame in flight.
Fixtures: one 4-core container, headless Chromium, `link_impair.py` relay (this kernel has no netem, so no namespaces), 10/50 Mbit/s x 40/80 ms, random-byte frames of 30 000, 262 144, 1 000 000 B, one ask at a time, 15 seeded rounds, 170 of 180 tries kept (6 whole before the cut, 3 relay-timing voids).
Measured, median saving of an offset resume after the re-dial (derived counterfactual from each try's reads): 30 kB 4-11 ms everywhere; 262 kB 106 / 216 / 34 / 100.5 ms and 1 MB 249 / 551 / 60 / 129 ms at 10M-40 / 10M-80 / 50M-40 / 50M-80.
Verdict by the rule: over 100 ms on served sizes (262 kB, 1 MB) at 10 Mbit/s or 80 ms, so the candidate goes to Open for a design (design.md line added); two arms sit at the line.
The section 4 slow-start arithmetic under-predicted the 80 ms cells (theory, untested: the server's default BBR ramps faster than the doubling it assumed).
A first run was stopped and voided for a read-collection race (fixed at `aaf86b43e`); its rows kept as void.
Rows, log, gate log: `claude/work-ledger:docs/queue/FILL-CUT-COST/`. Local gate stopped at prerequisites (no WASM pkg); CI's gate on `claude/release-fill-cut-cost` was running at `df3eadc59` at the end of the row.
Owner: whether to design resume-by-offset; the saving is 0.1-0.55 s against the ~3 s stall that precedes it.
