state: done
started: 2026-12-25 05:05 UTC
heartbeat: 2026-12-25 05:52 UTC
by: hYoM2g2e
outputs: claude/one-downloader, 79e9cdbc3, PR 861

## Resume

2026-12-25 05:47 UTC: result pushed 79e9cdbc3; gate run 4 in progress (server tests); next: gate log to the ledger, PR 861 body, ledger done
2026-12-25 05:31 UTC: result pushed 79e9cdbc3; gate running (prereqs installed, clone unshallowed for check_links); next: gate log to the ledger, PR 861 body, ledger done
2026-12-25 05:18 UTC: result pushed 79e9cdbc3 (evidence §The step alone: the result, design.md line, line doc; scratch merge on release-v0: line docs within size); installing gate prerequisites (wasm-pack, cargo-audit, wasm target) then scripts/gate.sh --brief; next: PR 861 body, ledger done
2026-12-25 05:17 UTC: run done 05:13-05:17, rows pushed 45d7fd71d: tie or better on both (LTE -3 [-13,+7] m17, LOSS -14 [-44,+7] m19); next: result on the evidence page, line doc, gate, PR 861 body, done
2026-12-25 05:13 UTC: fixtures and servers built; smoke (1 LTE round, uncounted) passed; counted run started 05:13 after f70aa6d61 into lab/one-downloader-check/rows/step-1225.jsonl; next: rule.py on it, result on the evidence page
2026-12-25 05:07 UTC: protocol pushed f70aa6d61 (claude/one-downloader; plan 1 read in it: no cause predicts OD slower); building fixtures and both servers (/home/user/{rel,od}); next: one uncounted smoke visit, then REL=/home/user/rel OD=/home/user/od DIR=/home/user/demo-series CELLS=S RUNS=12 OUT=lab/one-downloader-check/rows/step-1225.jsonl
2026-12-25 05:06 UTC: 05:15 claimed; building fixtures (scripts/demo-series.sh dbts_b1 into /home/user/demo-series, fresh container); next: read the first step's difference (plan 1), then pre-register the step-alone protocol on claude/one-downloader
2026-12-25 05:05 UTC: claimed. Next: the brief.

## Result

**Fine: one downloader does not slow a step.** Pre-registered at `f70aa6d61` (05:07:49) before the first counted visit, run
05:13 to 05:17 UTC: cell S (five steps a visit, slices 1 to 5, the visit's median), 12 rounds on LTE and LOSS, REL `2b7610d05`
against OD `0b60460c0`, interleaved by `lab/order.mjs`; 48 visits, none void, no error. By `rule.py`: LTE OD − REL −3 ms
[−13, +7] (margin 17), LOSS −14 [−44, +7] (margin 19): tie or better on both, so every reading of the final check now is.
Plan (1), read: OD does a subset of REL's work at the first step (one decoder worker spawned, no second downloader, no second
session); no cause predicting OD slower, so none measured alone. Not ruled, derived: the first step alone ties (+1, −8 ms);
LOSS's second step +97 ms [−66, +175], its interval spanning 0, no cause shown, so no fix row (why: in the evidence).
Fixtures: `dbts_b1` and `dbts_b1-q8-g8` coded afresh here, `nearby`, headless Chromium, software decode, one 4-vCPU container
(times between interleaved arms only, never a reader's wait). Outputs: `claude/one-downloader` `79e9cdbc3` (the protocol, rows
`lab/one-downloader-check/rows/step-1225*`, evidence §The step alone and its result, the design line, the line doc), PR 861's
body updated, still a draft. Gate passed at `79e9cdbc3` here (8 steps skipped by name), CI did not run; prerequisites
installed for it (wasm-pack, cargo-audit, meson, the ingest venv) and the clone unshallowed for the link check.
For the owner: moving to the next slice takes the same time with one downloader as with the release's two, on both links;
nothing in the run argues against the merge. DOWNLOADER-STEP-TIE-REVIEW (blind) is next.
