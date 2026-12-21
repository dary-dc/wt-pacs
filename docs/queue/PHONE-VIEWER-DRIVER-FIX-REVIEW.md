state: done
started: 2026-12-21 20:44 UTC
heartbeat: 2026-12-21 20:58 UTC
by: aMUCosLM
outputs: docs/queue/PHONE-VIEWER-DRIVER-FIX-REVIEW/findings.md (claude/work-ledger b75092079); PR 591 reviewed at a684cfa5a, not merged

## Plan

Decided (the brief has none): a blind review of `claude/phone-viewer-driver` from `bd9fcda2c` to the FIX's tip (`a684cfa5a`, PR 591), against `docs/queue/PHONE-VIEWER-DRIVER-REVIEW/findings.md` and the FIX's plan.
1. Diff read whole; each of B1, M1, M2, m1-m4, n1-n3 checked closed or not, and that nothing else changed (no `server/`, `deploy/`, `client/` path).
2. Tests run; mutants of my own on the new code (`docs/queue/PHONE-VIEWER-DRIVER-FIX-REVIEW/mutants.txt`), each against the tests.
3. The dry run re-run with reports offered, both shapes (`viewer_cells_dry.sh`), plus a control that sends, so the check is seen to catch a send.
4. The gate (`--brief`); a step this container cannot run is named.
Findings in `docs/queue/PHONE-VIEWER-DRIVER-FIX-REVIEW/findings.md`; a blocker appends FIX-2 and its review to the queue file. Not merged (the brief).
Rules out: changing PR 591's code; running on a phone.

## Resume

2026-12-21 20:53 UTC: 2026-12-21 20:53 UTC: dry run re-run with reports offered (seed review2, pairs 2): 14+14 opens 0 failed, refusal without --series, no report; 17 own mutants run (8 survive, test gaps); next: send control and nonce-wait control dry runs, gate, findings
2026-12-21 20:46 UTC: 2026-12-21 20:46 UTC: plan pushed; diff bd9fcda2c..a684cfa5a read whole, 23 tests pass; next: build the dry run's prerequisites (ingest/tools.sh, client/transport/ts/build.sh), dry run with reports offered + a send control, own mutants, gate
2026-12-21 20:44 UTC: claimed. Next: the brief.

## Result

Blind review of PR 591's fix (`claude/phone-viewer-driver` `bd9fcda2c..a684cfa5a`), not merged: **no blocker**; every finding of the first review (B1, M1, M2, m1-m4, n1-n3) closed; new m1-m3, n1-n2 in `docs/queue/PHONE-VIEWER-DRIVER-FIX-REVIEW/findings.md`. No fix row appended (no blocker).
Held: no change under server/, deploy/ or client/; no report sent. Measured: the dry run with both hosts offering reports, `--seed review2 --pairs 2`: 14 + 14 opens, 0 failed, no report; a several-series host without `--series` refused on its first open, naming the list page; a control set to send POSTed 16 reports and the dry run failed, so the check catches a send.
Mutants: the fix's 30 re-run, all killed; 17 of my own on the new code, 8 survive (test gaps, m3).
m1: the goodput's bytes are read after an async worker round trip past the fill, so it is biased up (theory: lag × link rate); `fillView.at` and `report.fillMs` are on different clocks, so the README's "at says when" cannot measure the lag. m2: the dry run exits 0 with failed opens (a control: 1 of 2 failed, exit 0). n1: the cyclic rotation fixes each arm's predecessor in D.
Fixtures and limits: loopback, headless desktop Chromium on a 4-core cloud container, a 20-frame 90×70 synthetic pair whose whole series is the window; times nothing; no phone, `am start`, radio or deploy image. The gate stops at its WASM prerequisite (no wasm-pack here); the PR's tests (23) and the comment budget pass; no CI run on `a684cfa5a`. The line doc is on PR 591's branch, not this row's, so left unchanged.
For the owner: the driver now keeps, for every open, how many bytes had arrived when the first screenful was ready, refuses to start on a wrongly set-up host or phone, and its dry run proves no usage report leaves the page — I checked that by making the page send on purpose and watching the dry run fail. Nothing blocks the phone run. Two small things worth fixing first if cheap: the bytes are read a few milliseconds after the fill, so link speed reads slightly high, and the dry run should fail when any open fails.
