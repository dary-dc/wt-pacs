state: done
started: 2026-12-22 00:12 UTC
heartbeat: 2026-12-22 03:18 UTC
by: FcUsSZFG
outputs: claude/test-gaps 1a0b0fecf, draft PR 619; docs/queue/TEST-GAPS/page.md

## Resume

2026-12-22 02:57 UTC: page results pushed (ledger 0eb62fc7e); draft PR 619 into claude/release-v0, claude/test-gaps at 1a0b0fecf; full gate running (log docs/queue/TEST-GAPS/gate.log); next: gate result, ledger.py done
2026-12-22 02:51 UTC: stage 1+2 done: 9/70 survive the gate (rows.tsv, rows-stage2.tsv); tests on claude/test-gaps: decoder (C01-C04), dial-link identity (C11, C12), server goodbye (S22), each failing on its mutant; next: maybe C19/C18, then page, line doc, gate, PR
2026-12-22 02:29 UTC: stage 2 running (rows-stage2.tsv): C01 C02 C04 C26 killed by the browser contract; C35 C12 C16 C19 survive; tests on claude/test-gaps: decoder (93580dc00, may be dropped as the contract holds it), dial-link identity (uncommitted); next: rest of stage 2, tests, page, PR
2026-12-22 02:09 UTC: stage 1 done: 17/70 survive (rows.tsv); stage 2 running on them (mutate.py --stage2 /home/user/mut <ids>, rows-stage2.tsv; needs pkg touched after copy); next: tests for the worst, page, PR
2026-12-22 01:54 UTC: stage 1 at 65/70 rows; next: stage 2 on survivors (contract run.mjs, run_browser.sh, run_check.sh, run_wire.sh; native-client, telemetry), tests on claude/test-gaps
2026-12-22 01:08 UTC: stage 1 re-run from S09 (ledger 344070b44: hung binaries now killed with their suite); test for C01-C04 on claude/test-gaps 93580dc00 (decoder.test.mjs), each shown failing; next: finish stage 1, stage 2 on survivors, more tests, page, PR
2026-12-22 00:29 UTC: stage 1 running since 01:00: mutate.py in /home/user/mut, rows appended to /tmp/wt-ledger/docs/queue/TEST-GAPS/rows.tsv (push them); 7/70 done; next: stage 2 (contract run.mjs, run_browser.sh, run_check.sh, run_wire.sh; native-client, telemetry) on survivors
2026-12-22 00:23 UTC: page+mutants pushed at ledger 519fac662 before the run; next: python3 /tmp/wt-ledger/docs/queue/TEST-GAPS/mutate.py /home/user/mut (work tree of release-v0 aa8e4958e), rows to docs/queue/TEST-GAPS/rows.tsv; then stage 2 on survivors, tests on claude/test-gaps
2026-12-22 00:12 UTC: claimed 00:15; branch claude/test-gaps from release-v0 aa8e4958e; next: survey frame identity/order/cancel/re-dial/cache keys/ingest verification, write lab/mutants harness + ~60 mutants, run each against its suite
2026-12-22 00:12 UTC: claimed. Next: the brief.

## Result

70 hand-planted mutants (22 server and wire, 35 client, 13 ingest) at release-v0 aa8e4958e, each against its own suites, the 17 stage-1 survivors again against the browser contract, native-client and the telemetry feature: 9 survive the gate. Page pushed before the run (ledger 519fac662): docs/queue/TEST-GAPS/page.md, raw rows beside it.
Survivors, worst first: C11, C12 (a re-ingested or re-coded lossy series painted from stale kept frames: the cache identity untested), S22 (a client's goodbye right after its asks loses unacknowledged frames), C18, C19 (stale-record guards, reach not shown), C07 (double cache write), C16 (lab only), C35 and S21 (equivalent, said why). No ingest mutant survived; of 19 integrity mutants one, equivalent.
Tests on claude/test-gaps (draft PR 619 into claude/release-v0), each failing on its mutant and passing on the product: dial-link identity (C11, C12), server goodbye (S22, 3/3 fail, 10/10 pass), decoder digest and index (C01-C04, which only the browser contract killed; held now under --no-browser).
Two runner faults found and rerun, faulty rows kept apart (hung test binaries starving the host; a restored file's mtime making the WASM build stale).
Gate on the branch: green through the browser steps; stops at merge_test.py for want of xxhash here; server tests run apart, 168 pass.
For the owner: we broke the product 70 times on purpose where a wrong answer would reach a reader silently; 61 breaks were caught. The ones that matter were the viewer's cache keeping an old lossy series after re-ingest or re-coding, and the server cutting a hanging-up client's last frames; each now has a test. No product code changed.
